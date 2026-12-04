"""Batch C: walk the frame and layer headers of SLD files without decoding.

    C_sld_headers.py FILE.sld [FILE.sld ...] [--fix OUT.sld]

For each file: header fields, frame count, canvas sizes used, and every layer
whose box does not fit its frame's canvas (what our reader refuses with
"invalid layer bounds").  --fix writes a copy of the (single) file with every
frame's canvas widened/heightened to a multiple of 4 that holds all its boxes,
so the reader can decode it; nothing else changes.
"""
import struct
import sys
from collections import Counter

MAIN, SHADOW, MASK, DAMAGE, PLAYER = 1, 2, 4, 8, 16


def walk(path, fix=None):
    buf = bytearray(open(path, "rb").read())
    sig = bytes(buf[:4])
    version, n, zero, unknown, opacity = struct.unpack_from("<HHHHI", buf, 4)
    pos = 14 if unknown == 14 else 16
    print(f"{path}\n  sig {sig} version {version} frames {n} zero {zero} unknown {unknown} opacity {opacity} size {len(buf)}")
    sizes, types, bad = Counter(), Counter(), []
    for i in range(n):
        hdr = pos
        w, h, ax, ay, ftype, fflags, idx = struct.unpack_from("<HHhhBBH", buf, pos)
        pos += 12
        sizes[(w, h)] += 1
        types[ftype] += 1
        need_w, need_h = w, h
        for bit, name, boxed in ((MAIN, "main", 1), (SHADOW, "shadow", 1), (MASK, "mask", 0),
                                 (DAMAGE, "damage", 0), (PLAYER, "player", 0)):
            if ftype & bit:
                (size,) = struct.unpack_from("<I", buf, pos)
                if boxed:
                    box = struct.unpack_from("<4H", buf, pos + 4)
                    x0, y0, x1, y1 = box
                    if not (x1 <= w and y1 <= h) or (x1 - x0) % 4 or (y1 - y0) % 4:
                        bad.append((i, name, (w, h), box, (ax, ay)))
                    need_w, need_h = max(need_w, x1), max(need_h, y1)
                pos += (size + 3) & ~3
        if fix and (need_w, need_h) != (w, h):
            nw, nh = -(-need_w // 4) * 4, -(-need_h // 4) * 4
            struct.pack_into("<HH", buf, hdr, nw, nh)
    print(f"  ends at {pos} of {len(buf)}; canvas sizes {dict(sizes.most_common(5))}; frame types {dict(types)}")
    print(f"  {len(bad)} layers outside their canvas" + (":" if bad else ""))
    for b in bad[:20]:
        print("    frame %d %s canvas %s box %s anchor %s" % b)
    if len(bad) > 20:
        print(f"    ... frames {sorted(set(b[0] for b in bad))}")
    if fix:
        open(fix, "wb").write(buf)
        print(f"  wrote {fix}")


args = sys.argv[1:]
fix = None
if "--fix" in args:
    k = args.index("--fix")
    fix = args[k + 1]
    del args[k:k + 2]
for p in args:
    walk(p, fix)
