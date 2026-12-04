"""Which villager units have a combat task of their own (action type 7) in the game's data?

A unit record holds its task list (Type40 part) before its combat values (Type50 part),
where the attack graphic is. So the tasks of a unit lie between its name and its attack
graphic number: they are found by their header (task type 1, id, is-default byte,
action type, class, unit, terrain).
"""
import re
import struct
import sys
from collections import Counter, defaultdict

sys.path.insert(0, sys.argv[1] + "/new_mandala/mandala")
from mandala import genie

data = genie.load(sys.argv[1] + "/new_mandala/input_data/4_units_animals/villager_event/game/empires2_x2_p1.dat")
ACTIONS = {3: "garrison?", 5: "gather?", 7: "COMBAT", 10: "fly", 11: "scare hunt", 12: "unload", 21: "?21",
           101: "build", 105: "heal", 106: "repair", 107: "artifact", 110: "gather", 111: "trade",
           121: "deselect", 122: "loot", 123: "housing", 132: "pickup", 149: "shear", 150: "regen"}

GRAPHICS = {"generic attack": 1278, "lumberjack attack": 1330, "hunter attack": 1317, "shepherd attack": 3189}
found = defaultdict(Counter)
for label, gid in GRAPHICS.items():
    for m in re.finditer(re.escape(struct.pack("<h", gid)), data):
        at = m.start()
        if at < 40:
            continue
        max_range, _blast, reload_time = struct.unpack_from("<fff", data, at - 40)
        frame_delay, = struct.unpack_from("<h", data, at - 23)
        if not (0 <= max_range <= 30 and 0.1 <= reload_time <= 20 and 0 <= frame_delay <= 200):
            continue
        back = data[max(0, at - 6000):at]
        names = list(re.finditer(rb"`\n(..)([A-Za-z0-9_ ()\-]{3,40})", back, re.S))
        if not names:
            continue
        name_m = names[-1]
        unit = name_m.group(2).decode()
        region = back[name_m.end():]
        tasks = []
        for p in range(0, len(region) - 14):
            ttype, tid, default, action, cls, uid, terrain = struct.unpack_from("<hhbhhhh", region, p)
            if ttype == 1 and 0 <= tid < 40 and default in (0, 1) and action in ACTIONS \
                    and -1 <= cls < 80 and -1 <= uid < 3000 and -1 <= terrain < 200:
                tasks.append((tid, ACTIONS[action], cls, uid))
        # keep a sequence of ids 0, 1, 2 ... only
        seq, want = [], 0
        for t in tasks:
            if t[0] == want:
                seq.append(t)
                want += 1
        key = (unit, label, tuple(t[1] for t in seq), tuple(t[2] for t in seq if t[1] == "COMBAT"))
        found[key[:2]][key[2:]] += 1

for (unit, label), variants in sorted(found.items()):
    for (actions, combat_classes), n in variants.most_common(2):
        print(f"{unit:12s} ({label:17s}) x{n:3d}: tasks {list(actions)}; combat task classes {list(combat_classes)}")
