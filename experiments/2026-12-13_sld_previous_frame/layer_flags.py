import sys, struct
sys.path.insert(0, r"C:\Users\Piotr\workspace\aoe2-mods-ai\smx-converter")
from smxconv import sld as S
buf = open(sys.argv[1], "rb").read()
version, n, _z, unknown, opacity = struct.unpack_from("<HHHHI", buf, 4)
pos = 14 if unknown == 14 else 16
print("version", version, "frames", n)
for i in range(n):
    w, h, ax, ay, ftype, fflags, idx = struct.unpack_from("<HHhhBBH", buf, pos); pos += 12
    line = f"{i:3d} {w}x{h} type {ftype:#04x} fflags {fflags:#04x} idx {idx}"
    for bit, name, box in ((1, "main", True), (2, "shadow", True), (4, "mask", None), (8, "damage", False), (16, "player", False)):
        if ftype & bit:
            data, pos = S._read_chunk(buf, pos)
            if box is None:
                line += f" | mask {len(data)}b"; continue
            if box:
                b = struct.unpack_from("<4H", data, 0); fl, unk, nc = struct.unpack_from("<BBH", data, 8)
                if name == "main": mb = b
            else:
                b = mb; fl, unk, nc = struct.unpack_from("<BBH", data, 0)
            L = S._Layer(data, box, None if box else mb)
            line += f" | {name} box {b if box else ''} fl {fl:#04x} u {unk} blocks {len(L.block_idx)}"
    if i < 8 or i % 15 == 0 or i > n - 3: print(line)
