"""Which units die with the boar's graphics, and what the javelina and the tapir use.

The Boar Banquet mods replace a_hunt_boar_deathA / decayA. A unit record in
the data file is: type (byte), then from p: id (int16), two language ids
(int32), class at p+10, standing graphics at p+12 and p+14, dying graphic at
p+16, undead graphic at p+18, ..., dead unit id at p+44, icon at p+50 (the
layout the icon lookup of 2026-12-01 confirmed). The unit's name is written
later in its record.

This finds every record whose standing graphic is an idle graphic of the
boar, the javelina or the tapir, and prints its dying graphic and its dead
unit; then every record whose standing graphic is one of their decay
graphics (the corpses). Each is written once per civilization.

Run on super from new_mandala/mandala (needs data/game/empires2_x2_p1.dat):
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/boar_relatives.py
"""
import bisect
import re
import struct
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "mandala"))
from mandala import genie  # noqa: E402

data = genie.load(HERE / "data" / "game" / "empires2_x2_p1.dat")
print("data file version:", genie.version(data))
gname = {-1: "-"}
kind = {}
for animal in ("boar", "javelina", "tapir"):
    for action in ("idleA", "idleB", "deathA", "decayA", "walkA", "attackA", "runA"):
        for g in genie.graphics(data, "a_hunt_%s_%s_x1" % (animal, action)):
            gname[g.id] = g.name
            kind[g.id] = action
print("graphics:", {i: n for i, n in gname.items() if i >= 0})

names = [(m.start(), data[m.end():m.end() + struct.unpack("<H", m.group(1))[0]])
         for m in re.finditer(rb"\x60\x0a(..)", data, re.S) if 2 <= struct.unpack("<H", m.group(1))[0] <= 60]
names = [(s, n.decode("latin-1")) for s, n in names if all(32 <= c < 127 for c in n)]
starts = [s for s, _ in names]


def next_name(pos):
    i = bisect.bisect_left(starts, pos)
    return names[i][1] if i < len(names) and names[i][0] - pos < 1500 else "?"


def show(title, wanted_kinds):
    print()
    print(title)
    found = Counter()
    for gid, action in kind.items():
        if action not in wanted_kinds:
            continue
        for m in re.finditer(re.escape(struct.pack("<h", gid)), data):
            p = m.start() - 12                       # the standing graphic sits at p+12
            if p < 1:
                continue
            uid, _l1, _l2, cls, st1, st2, dying, undead = struct.unpack_from("<hiihhhhh", data, p)
            dead, = struct.unpack_from("<h", data, p + 44)
            icon, = struct.unpack_from("<h", data, p + 50)
            kind_byte = data[p - 1]
            if not (0 <= uid < 6000 and 0 <= cls < 120 and kind_byte in (10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90)):
                continue
            found[(uid, next_name(p + 20), kind_byte, cls, gname.get(st1, st1), gname.get(st2, st2),
                   gname.get(dying, dying), dead, icon)] += 1
    for (uid, name, kb, cls, st1, st2, dying, dead, icon), n in sorted(found.items()):
        print("  unit %4d %-22s type %2d class %2d | standing %-16s %-16s | dying %-16s | dead unit %5d | icon %4d | x%d"
              % (uid, name, kb, cls, st1, st2, dying, dead, icon, n))


show("living animals (standing graphic = an idle of boar / javelina / tapir):", ("idleA", "idleB"))
show("corpses (standing graphic = a decay of boar / javelina / tapir):", ("decayA",))
show("dying units as their own record (standing graphic = a death of boar / javelina / tapir):", ("deathA",))
