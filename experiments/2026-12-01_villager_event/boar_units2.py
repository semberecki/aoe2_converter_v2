"""Where do the boar's death (2454) and decay (2456) graphic ids appear, after which unit name?"""
import re
import struct
import sys
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
from mandala import genie
data = genie.load(ROOT / "new_mandala/input_data/4_units_animals/villager_event/game/empires2_x2_p1.dat")
names = [(m.end(2), m.group(2).decode()) for m in re.finditer(rb"\x60\x0a(..)([A-Z][A-Za-z0-9_ ()]{2,30})", data, re.S)
         if struct.unpack("<H", m.group(1))[0] == len(m.group(2))]
ends = [e for e, _n in names]
import bisect
for gid, label in ((2454, "death"), (2456, "decay"), (2455, "idle")):
    for m in re.finditer(re.escape(struct.pack("<h", gid)), data):
        i = bisect.bisect_right(ends, m.start()) - 1
        if i < 0:
            continue
        end, name = names[i]
        off = m.start() - end
        if off < 600 and "BOAR" in name.upper() and "(" not in name:
            around = struct.unpack_from("<" + "h" * 10, data, m.start() - 8)
            print(f"{label:5s} in {name:12s} at +{off:3d}: int16 around {around}")
