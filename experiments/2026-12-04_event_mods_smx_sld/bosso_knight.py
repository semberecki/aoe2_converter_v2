"""Roger Bosso as the knight: the game's own hero files against Zetnus's SMX mod.

The 2021 Lords of the West event gave a skin that shows the knight as Roger
Bosso. Only Zetnus's SMX copy (40344) is left. The game has the hero himself
as u_cav_hero_roger_bosso_*.sld. This script answers: could those files be
renamed to u_cav_knight_* as they are?

It prints, per animation: frames per direction x directions and frame time
from the data file for the knight's and the hero's graphic; the number of
frames in the game's knight file, the game's hero file and the SMX; and how
well the SMX's frames match the hero's frames of the same number (overlap of
the pictures on the anchor, colour difference, shift).

Run on super from new_mandala/mandala (needs data/game with the knight's and
the hero's files and empires2_x2_p1.dat):
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/bosso_knight.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
sys.path.insert(0, str(ROOT / "mandala"))

import smxconv  # noqa: E402
from mandala import genie  # noqa: E402
from compare import frame_pair  # noqa: E402

GAME = HERE / "data" / "game"
MOD = (ROOT / "input_data" / "9_event_mods" / "events" / "2021_07_Lords_of_the_West" / "zetnus"
       / "40344_2021 LotW - Roger Bosso Knight" / "resources" / "_common" / "drs" / "graphics")
dat = genie.load(GAME / "empires2_x2_p1.dat")


def dat_line(stem):
    found = genie.graphics(dat, stem + "_x1")
    if not found:
        return "not in the data file"
    return "; ".join("%s: %d x %d, %.3f s/frame" % (g.name, g.frames, g.angles, g.frame_duration) for g in found)


def count(path):
    return len(smxconv.read_sprite(path).frames) if path.exists() else None


print("== what the data file wants, and what the files have")
for act in ("attackA", "deathA", "decayA", "idleA", "idleB", "idleC", "walkA"):
    k, h = "u_cav_knight_" + act, "u_cav_hero_roger_bosso_" + act
    print("%-8s knight: %s" % (act, dat_line(k)))
    print("         hero:   %s" % dat_line(h))
    print("         frames in files (x2): game knight %s, game hero %s, SMX mod %s" % (
        count(GAME / (k + "_x2.sld")), count(GAME / (h + "_x2.sld")), count(MOD / (k + "_x2.smx"))))

print()
print("== the SMX mod's frames against the game's hero frames of the same number (x2)")
pairs = [("attackA", "attackA"), ("deathA", "deathA"), ("decayA", "decayA"), ("walkA", "walkA"),
         ("idleA", "idleA"), ("idleA", "idleB"), ("idleC", "idleA"), ("idleC", "idleB")]
for mod_act, hero_act in pairs:
    smx = smxconv.read_sprite(MOD / ("u_cav_knight_%s_x2.smx" % mod_act))
    sld = smxconv.read_sprite(GAME / ("u_cav_hero_roger_bosso_%s_x2.sld" % hero_act))
    n = min(len(smx.frames), len(sld.frames))
    per = [frame_pair(smx.frames[i], sld.frames[i]) for i in range(0, n, 7)]
    shifts = [p["shift"] for p in per if p["shift"]]
    print("mod %-8s vs hero %-8s frames %d / %d: overlap %.3f (min %.3f), colour %.1f, shift (%.1f, %.1f), "
          "player colour pixels %d / %d" % (
              mod_act, hero_act, len(smx.frames), len(sld.frames),
              np.mean([p["iou"] for p in per]), np.min([p["iou"] for p in per]),
              np.mean([p["colour"] for p in per]),
              np.mean([s[0] for s in shifts]), np.mean([s[1] for s in shifts]),
              sum(p["player"][0] for p in per), sum(p["player"][1] for p in per)))

print()
print("== the game's hero against the game's knight: same timing? (x2, shape only)")
for hero_act, knight_act in (("idleA", "idleA"), ("idleA", "idleC"), ("idleB", "idleB"), ("idleB", "idleA"),
                             ("idleB", "idleC"), ("walkA", "walkA"), ("attackA", "attackA"), ("deathA", "deathA")):
    a = smxconv.read_sprite(GAME / ("u_cav_hero_roger_bosso_%s_x2.sld" % hero_act))
    b = smxconv.read_sprite(GAME / ("u_cav_knight_%s_x2.sld" % knight_act))
    n = min(len(a.frames), len(b.frames))
    per = [frame_pair(a.frames[i], b.frames[i])["iou"] for i in range(0, n, 7)]
    print("hero %-8s vs knight %-8s frames %d / %d: overlap %.3f" % (hero_act, knight_act, len(a.frames), len(b.frames), np.mean(per)))
