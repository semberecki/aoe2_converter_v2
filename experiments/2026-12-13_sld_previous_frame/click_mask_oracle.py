"""Which reading of flag 0x80 is right? Every frame stores a click mask: the outline of its
true picture. The main layer is read both ways (skipped blocks from the frame before / from
the last frame stored whole), a click mask is made of each and compared with the stored one."""
import sys, struct, glob, os, numpy as np
sys.path.insert(0, r"C:\Users\Piotr\workspace\aoe2-mods-ai\smx-converter")
sys.path.insert(0, os.path.expanduser("~/intel/aoe2-mods-ai/smx-converter"))
from smxconv import sld as S
for pattern in sys.argv[1:]:
  for path in sorted(glob.glob(pattern)):
    buf = open(path, "rb").read()
    version, n, _z, unknown, opacity = struct.unpack_from("<HHHHI", buf, 4)
    pos = 14 if unknown == 14 else 16
    prevA = keyB = None; okA = okB = whole = whole_ok = flagged = differ = 0
    for i in range(n):
        w, h, ax, ay, ftype, fflags, idx = struct.unpack_from("<HHhhBBH", buf, pos); pos += 12
        a = b = layer = None
        for bit in (1, 2, 4, 8, 16):
            if not ftype & bit: continue
            data, pos = S._read_chunk(buf, pos)
            if bit == 1:
                layer = S._Layer(data, True)
                _rgb, opaque = S.decode_bc1(layer.blocks)
                a = np.zeros((h, w), bool); b = np.zeros((h, w), bool)
                S._place(a, layer, opaque, prevA); S._place(b, layer, opaque, keyB)
                if not layer.flags & 0x80: keyB = b
                prevA = a
            elif bit == 4 and layer is not None:
                ma, mb = S.click_mask(a, layer.box) == data, S.click_mask(b, layer.box) == data
                if layer.flags & 0x80:
                    flagged += 1; okA += ma; okB += mb; differ += not np.array_equal(a, b)
                else:
                    whole += 1; whole_ok += mb
    print(f"{os.path.basename(path):40s} frames {n:4d} | whole {whole:3d}, mask reproduced in {whole_ok:3d} | "
          f"building on another {flagged:4d} (outline differs between readings in {differ:4d}): mask fits frame-before reading {okA:4d}, last-whole reading {okB:4d}", flush=True)
