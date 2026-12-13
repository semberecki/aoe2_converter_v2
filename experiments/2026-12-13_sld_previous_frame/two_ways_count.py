"""Main and shadow layer read two ways (skipped blocks from the frame before / from the last
frame that stands on its own): in how many frames do the results differ?"""
import sys, struct, glob, os, numpy as np
sys.path.insert(0, r"C:\Users\Piotr\workspace\aoe2-mods-ai\smx-converter")
from smxconv import sld as S
for pattern in sys.argv[1:]:
  for path in sorted(glob.glob(pattern)):
    buf = open(path, "rb").read()
    version, n, _z, unknown, opacity = struct.unpack_from("<HHHHI", buf, 4)
    pos = 14 if unknown == 14 else 16
    prevA = {}; keyB = {}; diff = {1: 0, 2: 0}; px = {1: 0, 2: 0}; flagged = 0; more = fewer = 0
    for i in range(n):
        w, h, ax, ay, ftype, fflags, idx = struct.unpack_from("<HHhhBBH", buf, pos); pos += 12
        for bit in (1, 2, 4, 8, 16):
            if not ftype & bit: continue
            data, pos = S._read_chunk(buf, pos)
            if bit not in (1, 2): continue
            layer = S._Layer(data, True)
            if bit == 1:
                rgb, opaque = S.decode_bc1(layer.blocks)
                vals = np.concatenate([rgb, (opaque * 255).astype(np.uint8)[..., None]], axis=-1)
                rgb[~opaque] = 0; vals[..., :3] = rgb
                a = np.zeros((h, w, 4), np.uint8); b = np.zeros((h, w, 4), np.uint8)
                flagged += bool(layer.flags & 0x80)
            else:
                vals = S.decode_bc4(layer.blocks)
                a = np.zeros((h, w), np.uint8); b = np.zeros((h, w), np.uint8)
            S._place(a, layer, vals, prevA.get(bit)); S._place(b, layer, vals, keyB.get(bit))
            if not layer.flags & 0x80: keyB[bit] = b
            prevA[bit] = a
            d = (a != b); d = d.any(-1) if d.ndim == 3 else d
            if d.any():
                diff[bit] += 1; px[bit] += int(d.sum())
                if bit == 1: more += int((a[..., 3] > b[..., 3]).sum()); fewer += int((a[..., 3] < b[..., 3]).sum())
    print(f"{os.path.basename(path):44s} frames {n:4d}, building on another {flagged:4d} | picture differs in {diff[1]:4d} frames ({px[1]} px; converter has {more} px more, {fewer} fewer) | shadow in {diff[2]:4d} ({px[2]} px)", flush=True)
