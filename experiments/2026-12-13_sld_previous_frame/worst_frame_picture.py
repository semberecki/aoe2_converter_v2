import sys, struct, numpy as np
sys.path.insert(0, r"C:\Users\Piotr\workspace\aoe2-mods-ai\smx-converter")
from smxconv import sld as S
from PIL import Image
buf = open(sys.argv[1], "rb").read(); out = sys.argv[2]
version, n, _z, unknown, opacity = struct.unpack_from("<HHHHI", buf, 4)
pos = 14 if unknown == 14 else 16
prevA = keyB = None; best = (-1,); counts = []
for i in range(n):
    w, h, ax, ay, ftype, fflags, idx = struct.unpack_from("<HHhhBBH", buf, pos); pos += 12
    for bit in (1, 2, 4, 8, 16):
        if not ftype & bit: continue
        data, pos = S._read_chunk(buf, pos)
        if bit != 1: continue
        layer = S._Layer(data, True)
        rgb, opaque = S.decode_bc1(layer.blocks); rgb[~opaque] = 0
        vals = np.concatenate([rgb, (opaque * 255).astype(np.uint8)[..., None]], axis=-1)
        a = np.zeros((h, w, 4), np.uint8); b = np.zeros((h, w, 4), np.uint8)
        S._place(a, layer, vals, prevA); S._place(b, layer, vals, keyB)
        if not layer.flags & 0x80: keyB = b
        prevA = a
        d = int((a != b).any(-1).sum()); counts.append(d)
        if d > best[0]: best = (d, i, a, b)
c = np.array(counts)
print("frames", n, "differing", int((c > 0).sum()), "median px in those", int(np.median(c[c > 0])), "90th percentile", int(np.percentile(c[c > 0], 90)), "worst", best[0], "at frame", best[1],
      "| opaque px in a typical frame", int((best[3][..., 3] > 0).sum()))
d, i, a, b = best
ys, xs = np.nonzero((a[..., 3] > 0) | (b[..., 3] > 0)); y0, y1, x0, x1 = ys.min() - 4, ys.max() + 5, xs.min() - 4, xs.max() + 5
def flat(x):
    im = np.empty(x.shape[:2] + (3,), np.uint8); im[:] = (90, 140, 70); v = x[..., 3] > 0; im[v] = x[v][:, :3]; return im[y0:y1, x0:x1]
m = flat(b).copy(); m[(a != b).any(-1)[y0:y1, x0:x1]] = (255, 0, 0)
im = Image.fromarray(np.hstack([flat(a), flat(b), m]))
im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(out)
