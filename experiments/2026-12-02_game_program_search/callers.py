"""callers.py TARGET_VA [lines_before] -> every direct call to TARGET, with the instructions before it."""
import sys, struct, bisect, numpy as np, pefile, capstone
pe = pefile.PE("AoE2DE_s.exe", fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
data = open("AoE2DE_s.exe", "rb").read()
secs = {s.Name.rstrip(b"\0").decode(): s for s in pe.sections}
t, p = secs[".text"], secs[".pdata"]
raw = data[p.PointerToRawData:p.PointerToRawData + p.Misc_VirtualSize]
funcs = sorted(struct.iter_unpack("<III", raw[:len(raw) // 12 * 12]))
begins = [f[0] for f in funcs]
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
target = int(sys.argv[1], 16) - base
before = int(sys.argv[2]) if len(sys.argv) > 2 else 6
code = np.frombuffer(data, np.uint8, t.SizeOfRawData, t.PointerToRawData).astype(np.int64)
vals = code[1:-3] | (code[2:-2] << 8) | (code[3:-1] << 16) | (code[4:] << 24)
vals = np.where(vals >= 2**31, vals - 2**32, vals)
pos = np.arange(len(vals))
hits = np.nonzero((code[:-4] == 0xE8) & (t.VirtualAddress + pos + 5 + vals == target))[0]
print(len(hits), "calls")
def rva2off(r): return t.PointerToRawData + r - t.VirtualAddress
for h in hits:
    rva = t.VirtualAddress + h
    fb, fe, _ = funcs[bisect.bisect_right(begins, rva) - 1]
    lines = list(md.disasm(data[rva2off(fb):rva2off(fe)], base + fb))
    idx = next((i for i, ins in enumerate(lines) if ins.address == base + rva), None)
    print(f"--- call at {hex(base + rva)} in {hex(base + fb)} ({fe - fb} bytes)")
    if idx is None:
        print("   (not on an instruction boundary)"); continue
    for ins in lines[max(0, idx - before): idx + 1]:
        print("   ", hex(ins.address), ins.mnemonic, ins.op_str)
