"""Which units use the boar's death and decay graphics, and in which place of their record?

A unit record starts: type (byte), name (0x0A60 + length + text), id, two language
ids (int32), class, standing graphics (2 x int16), dying graphic, undead graphic ...
So for every unit named like a boar the int16 values after its name are printed, with
the graphics' names, and the dead-unit chain is followed by unit id where it can be found.
"""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
from mandala import genie

data = genie.load(ROOT / "new_mandala/input_data/4_units_animals/villager_event/game/empires2_x2_p1.dat")
gids = {}
for name in ("a_hunt_boar_deathA_x1", "a_hunt_boar_decayA_x1", "a_hunt_boar_idleA_x1", "a_hunt_boar_standA_x1"):
    for g in genie.graphics(data, name):
        gids[g.id] = g.name
print("graphics:", gids)

for m in re.finditer(rb"\x60\x0a(..)([A-Za-z_ ()]{3,30})", data, re.S):
    length = struct.unpack("<H", m.group(1))[0]
    name = m.group(2)[:length]
    if length != len(m.group(2)[:length]) or b"BOAR" not in name.upper():
        continue
    p = m.start(2) + length
    # id, language dll name, language dll creation, class, standing x2, dying, undead
    try:
        uid, _l1, _l2, cls, st1, st2, dying, undead = struct.unpack_from("<hiihhhhh", data, p)
    except struct.error:
        continue
    if not (0 <= uid < 3000 and -1 <= cls < 100):
        continue
    used = {k: v for k, v in (("stand", st1), ("stand2", st2), ("dying", dying), ("undead", undead)) if v in gids}
    after = struct.unpack_from("<" + "h" * 24, data, p + 22)
    dead_guess = [v for v in after if 0 < v < 3000]
    print(f"{name.decode():24s} id {uid:4d} class {cls:3d}  stand {st1:5d} {st2:5d} dying {dying:5d} undead {undead:5d}"
          f"  {used if used else ''}")
