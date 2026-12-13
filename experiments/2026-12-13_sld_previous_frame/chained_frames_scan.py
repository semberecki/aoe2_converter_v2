"""Which SLD files have a frame that builds on another frame that itself builds on one
(layer flag 0x80 twice in a row): there the two ways of reading can differ."""
import sys, struct, os
from collections import defaultdict
root = sys.argv[1]
res = defaultdict(lambda: [0, 0, []])
for d, _, files in os.walk(root):
    for f in files:
        if not f.lower().endswith(".sld"): continue
        p = os.path.join(d, f)
        try:
            buf = open(p, "rb").read()
            if buf[:4] != b"SLDX": continue
            version, n, _z, unknown, opacity = struct.unpack_from("<HHHHI", buf, 4)
            pos = 14 if unknown == 14 else 16
            chain = 0; worst = 0
            for i in range(n):
                w, h, ax, ay, ftype, fflags, idx = struct.unpack_from("<HHhhBBH", buf, pos); pos += 12
                fl = 0
                for bit in (1, 2, 4, 8, 16):
                    if not ftype & bit: continue
                    (size,) = struct.unpack_from("<I", buf, pos)
                    if bit != 4:
                        fl |= buf[pos + 4 + (8 if bit in (1, 2) else 0)]
                    pos += (size + 3) & ~3
                chain = chain + 1 if fl & 0x80 else 0
                worst = max(worst, chain)
        except Exception as e:
            print("cannot read", p, e); continue
        key = os.path.relpath(d, root).split(os.sep)[0]
        r = res[key]; r[0] += 1
        if worst >= 2: r[1] += 1; r[2].append(f)
for k in sorted(res):
    n, bad, names = res[k]
    print(f"{k:28s} {n:5d} files, {bad:5d} with chained frames   {', '.join(names[:4])}")
