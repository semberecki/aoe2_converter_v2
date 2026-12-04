"""The knight's and Roger Bosso's idle files of 2022 against today's: which is which?

The user had the game's SMX files of July 2022 for the knight and the hero
Roger Bosso (u_cav_knight_*.smx and u_cav_hero_roger_bosso_*.smx, 26 files,
140 MB; put in a folder "bosso" for this check and not kept afterwards - the
result is written down in input_data/9_event_mods/events/2021_07_Lords_of_the_West/
about_roger_bosso.txt and in the README here). This compares the shapes of their idle animations with each other
and with today's SLD files (data/game), frame by frame on the anchor, to see
whether the game renamed the knight's idles since.

Prints the frame counts and, for every pair of idle files, the mean overlap
of the pictures (1.0 = the same motion; about 0.65 = another motion).

Run on super from new_mandala/mandala:
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/knight_idles_2022.py
or anywhere with the two folders named (the 2022 files, the game's graphics):
    knight_idles_2022.py C:/.../new_mandala/bosso "C:/Program Files (x86)/Steam/steamapps/common/AoE2DE/resources/_common/drs/graphics"
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
sys.path.insert(0, str(HERE))

import smxconv  # noqa: E402
from compare import frame_pair  # noqa: E402

OLD = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data" / "bosso_2022"
NEW = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "data" / "game"
_cache = {}


def sprite(folder, name):
    key = (folder, name)
    if key not in _cache:
        path = folder / name
        if not path.exists():
            path = None
        _cache[key] = smxconv.read_sprite(path) if path else None
    return _cache[key]


def overlap(a, b):
    n = min(len(a.frames), len(b.frames))
    return float(np.mean([frame_pair(a.frames[i], b.frames[i])["iou"] for i in range(0, n, 5)]))


def table(title, rows, cols):
    print()
    print(title)
    print("%-30s" % "" + "".join("%-26s" % c[0] for c in cols))
    for rname, r in rows:
        line = "%-30s" % rname
        for _cname, c in cols:
            line += "%-26s" % ("-" if r is None or c is None else "%.3f" % overlap(r, c))
        print(line)


old_knight = [("2022 knight idle%s" % x, sprite(OLD, "u_cav_knight_idle%s_x2.smx" % x)) for x in "ABC"]
old_hero = [("2022 hero idle%s" % x, sprite(OLD, "u_cav_hero_roger_bosso_idle%s_x2.smx" % x)) for x in "AB"]
new_knight = [("today's knight idle%s" % x, sprite(NEW, "u_cav_knight_idle%s_x2.sld" % x)) for x in "ABC"]
new_hero = [("today's hero idle%s" % x, sprite(NEW, "u_cav_hero_roger_bosso_idle%s_x2.sld" % x)) for x in "AB"]

print("frames:")
for name, s in old_knight + old_hero + new_knight + new_hero:
    print("   %-24s %s" % (name, len(s.frames) if s else "no file"))

table("the knight: 2022 (rows) against today (columns)", old_knight, new_knight)
table("the hero: 2022 (rows) against today (columns)", old_hero, new_hero)
table("2022: the hero (rows) against the knight (columns)", old_hero, old_knight)
table("today: the hero (rows) against the knight (columns)", new_hero, new_knight)

print()
print("the other animations, 2022 against today (same name):")
for unit in ("u_cav_knight", "u_cav_hero_roger_bosso"):
    for act in ("attackA", "deathA", "decayA", "walkA"):
        a, b = sprite(OLD, "%s_%s_x2.smx" % (unit, act)), sprite(NEW, "%s_%s_x2.sld" % (unit, act))
        if a and b:
            print("   %-34s frames %d / %d, overlap %.3f" % (unit + "_" + act, len(a.frames), len(b.frames), overlap(a, b)))
