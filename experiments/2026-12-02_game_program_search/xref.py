import sys, numpy as np, pefile, capstone
pe = pefile.PE("AoE2DE_s.exe", fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
data = open("AoE2DE_s.exe", "rb").read()
secs = [(s.Name.rstrip(b"\0").decode(), s.VirtualAddress, s.PointerToRawData, s.SizeOfRawData, s.Misc_VirtualSize) for s in pe.sections]
for s in secs: print(s)
def off2rva(o):
    for n, va, raw, size, vs in secs:
        if raw <= o < raw + size: return va + o - raw
def rva2off(r):
    for n, va, raw, size, vs in secs:
        if va <= r < va + size: return raw + r - va
target_off = data.find(b"groupnum\0")
target = off2rva(target_off)
print("string rva", hex(target))
text = [s for s in secs if s[0] == ".text"][0]
_, tva, traw, tsize, _ = text
code = np.frombuffer(data, np.uint8, tsize, traw)
# rip-relative disp32 at position p (relative to text), instruction end = p+4 (+imm?) -> check common: lea/mov with disp at i+3, end at i+7
disp = code[:-4].view(np.uint8)
d = np.frombuffer(data[traw:traw + tsize - 3], np.uint8)
# compute int32 at every offset
b = code.astype(np.int64)
vals = (b[:-3] | (b[1:-2] << 8) | (b[2:-1] << 16) | (b[3:] << 24))
vals = np.where(vals >= 2**31, vals - 2**32, vals)
pos = np.arange(len(vals))
hits = np.nonzero(tva + pos + 4 + vals == target)[0]
print("candidate disp positions", [hex(tva + h) for h in hits])
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
for h in hits:
    for back in range(2, 4):
        start = h - back
        ins = list(md.disasm(data[traw + start: traw + start + 16], base + tva + start, count=1))
        if ins and ins[0].size == back + 4:
            print(hex(ins[0].address), ins[0].mnemonic, ins[0].op_str)
