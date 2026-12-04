"""All places the boar's death / decay graphic ids appear: count, and the unit name before each (any distance)."""
import bisect
import re
import struct
import sys
from collections import Counter
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
from mandala import genie
data = genie.load(ROOT / "new_mandala/input_data/4_units_animals/villager_event/game/empires2_x2_p1.dat")
names = [(m.end(2), m.group(2).decode()) for m in re.finditer(rb"\x60\x0a(..)([A-Za-z0-9_ ()]{3,30})", data, re.S)
         if struct.unpack("<H", m.group(1))[0] == len(m.group(2))]
ends = [e for e, _n in names]
for gid, label in ((2454, "death"), (2456, "decay")):
    hits = Counter()
    for m in re.finditer(re.escape(struct.pack("<h", gid)), data):
        i = bisect.bisect_right(ends, m.start()) - 1
        end, name = names[i]
        before = struct.unpack_from("<hh", data, m.start() - 4)
        after = struct.unpack_from("<hh", data, m.start() + 2)
        hits[(name, m.start() - end, before, after)] += 1
    print(f"{label} ({gid}):")
    for (name, off, before, after), n in sorted(hits.items(), key=lambda kv: -kv[1])[:12]:
        print(f"   x{n:3d} after {name!r:22s} +{off:5d}  int16 before {before} after {after}")
