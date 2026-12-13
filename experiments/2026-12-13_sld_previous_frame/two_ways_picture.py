"""Decode the main layer two ways: skipped blocks from the frame before (the converter),
or from the last frame that stands on its own (flag 0x80 not set)."""
import sys, struct, numpy as np
sys.path.insert(0, r"C:\Users\Piotr\workspace\aoe2-mods-ai\smx-converter")
from smxconv import sld as S
from PIL import Image
buf = open(sys.argv[1], "rb").read(); out = sys.argv[2]; show = [int(v) for v in sys.argv[3:]]
version, n, _z, unknown, opacity = struct.unpack_from("<HHHHI", buf, 4)
pos = 14 if unknown == 14 else 16
prevA = keyB = None; A = []; B = []; keys = []
for i in range(n):
    w, h, ax, ay, ftype, fflags, idx = struct.unpack_from("<HHhhBBH", buf, pos); pos += 12
    for bit in (1, 2, 4, 8, 16):
        if not ftype & bit: continue
        data, pos = S._read_chunk(buf, pos)
        if bit != 1: continue
        layer = S._Layer(data, True)
        rgb, opaque = S.decode_bc1(layer.blocks)
        a = np.zeros((h, w, 4), np.uint8); b = np.zeros((h, w, 4), np.uint8)
        vals = np.concatenate([rgb, (opaque * 255).astype(np.uint8)[..., None]], axis=-1)
        S._place(a, layer, vals, prevA)
        S._place(b, layer, vals, keyB)
        if not layer.flags & 0x80: keyB = b; keys.append(i)
        prevA = a; A.append(a); B.append(b)
print("frames", n, "frames standing on their own:", keys)
def px(x): return int((x[..., 3] > 0).sum())
print("opaque pixels  frame: converter / from key frame")
for i in sorted(set([0, 1, 2] + show + [n - 1])):
    print(f"  {i:3d}: {px(A[i])} / {px(B[i])}   last==first? converter {np.array_equal(A[i], A[0])}, key {np.array_equal(B[i], B[0])}, differing px vs frame 0: {int((A[i] != A[0]).any(-1).sum())} / {int((B[i] != B[0]).any(-1).sum())}")
bg = np.array([90, 140, 70], np.uint8)
def flat(x):
    im = np.empty(x.shape[:2] + (3,), np.uint8); im[:] = bg; v = x[..., 3] > 0; im[v] = x[v][:, :3]; return im
ys, xs = np.nonzero(np.any([f[..., 3] > 0 for f in A], axis=0))
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
rows = [np.hstack([flat(A[i])[y0:y1, x0:x1] for i in show]), np.hstack([flat(B[i])[y0:y1, x0:x1] for i in show])]
Image.fromarray(np.vstack(rows)).save(out)
