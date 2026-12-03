"""disasm_at.py VA[:before_lines:after_lines] ... -> the function holding VA (from .pdata), lines around VA."""
import sys, struct, bisect, pefile, capstone
pe = pefile.PE("AoE2DE_s.exe", fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
data = open("AoE2DE_s.exe", "rb").read()
secs = {s.Name.rstrip(b"\0").decode(): s for s in pe.sections}
def rva2off(r):
    for s in pe.sections:
        if s.VirtualAddress <= r < s.VirtualAddress + s.SizeOfRawData:
            return s.PointerToRawData + r - s.VirtualAddress
p = secs[".pdata"]
raw = data[p.PointerToRawData:p.PointerToRawData + p.Misc_VirtualSize]
funcs = sorted(struct.iter_unpack("<III", raw[:len(raw) // 12 * 12]))
begins = [f[0] for f in funcs]
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = False
def function_of(rva):
    i = bisect.bisect_right(begins, rva) - 1
    return funcs[i]
for a in sys.argv[1:]:
    parts = a.split(":")
    va = int(parts[0], 16); before = int(parts[1]) if len(parts) > 1 else 40; after = int(parts[2]) if len(parts) > 2 else 60
    b, e, _u = function_of(va - base)
    print(f"===== {hex(va)} in function {hex(base + b)}-{hex(base + e)} ({e - b} bytes)")
    lines = list(md.disasm(data[rva2off(b):rva2off(b) + (e - b)], base + b))
    idx = next(i for i, ins in enumerate(lines) if ins.address >= va)
    for ins in lines[max(0, idx - before): idx + after]:
        print(("-> " if ins.address == va else "   ") + hex(ins.address), ins.mnemonic, ins.op_str)
