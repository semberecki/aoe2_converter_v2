"""Every instruction with [reg + 0xbb8] (any kind), grouped by function."""
import re, struct, bisect, pefile, capstone
pe = pefile.PE("AoE2DE_s.exe", fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
data = open("AoE2DE_s.exe", "rb").read()
secs = {s.Name.rstrip(b"\0").decode(): s for s in pe.sections}
t, p = secs[".text"], secs[".pdata"]
raw = data[p.PointerToRawData:p.PointerToRawData + p.Misc_VirtualSize]
funcs = sorted(struct.iter_unpack("<III", raw[:len(raw) // 12 * 12]))
begins = [f[0] for f in funcs]
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
tstart, tend = t.PointerToRawData, t.PointerToRawData + t.SizeOfRawData
def off2rva(o): return t.VirtualAddress + o - t.PointerToRawData
found = {}
for m in re.finditer(re.escape(struct.pack("<I", 0xbb8)), data[tstart:tend]):
    o = tstart + m.start()
    best = None
    for back in (6, 5, 4, 3, 2):
        for extra in (0, 1, 4):         # an immediate may follow the displacement
            ins = list(md.disasm(data[o - back:o + 4 + extra], base + off2rva(o - back), count=1))
            if ins and ins[0].size == back + 4 + extra and "0xbb8]" in ins[0].op_str:
                best = ins[0]
                break
        if best:
            break
    if best:
        rva = best.address - base
        fb, fe, _ = funcs[bisect.bisect_right(begins, rva) - 1]
        found.setdefault((fb, fe), []).append(f"{hex(best.address)} {best.mnemonic} {best.op_str}")
print(len(found), "functions")
for (fb, fe), lst in sorted(found.items()):
    reads = [l for l in lst if "qword" in l or l.split()[1] in ("cmp", "test")]
    print(hex(base + fb), fe - fb, lst[:3])
