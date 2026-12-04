"""The mods installed in the game, checked for the defects found in the event mods.

Reads the user's mods folder (local and subscribed) and the game's files, on
the PC, and prints: the siege ram's idle frame count; whether the Boar
Banquet's boar still falls (its frames against the game's); the goat and
goose decay of the Herdable Stew; whether the laser spear turns with the
game's spear; and, for the particle files of the installed mods, which
settings the game's own file has that the mod's lacks.

Run on the PC from new_mandala/mandala:
    .venv/Scripts/python.exe ../experiments/2026-12-04_event_mods_smx_sld/installed_mods_check.py
"""
import json, os, sys
import numpy as np
sys.path.insert(0, "C:/Users/Piotr/workspace/aoe2-mods-ai/smx-converter")
sys.path.insert(0, "C:/Users/Piotr/workspace/aoe2-mods-ai/new_mandala/experiments/2026-12-04_event_mods_smx_sld")
import smxconv
from compare import frame_pair
from nonsprite_check import walk, load_json
U = "C:/Users/Piotr/Games/Age of Empires 2 DE/76561198162687738/mods/"
GAME = "C:/Program Files (x86)/Steam/steamapps/common/AoE2DE/"
G = "resources/_common/drs/graphics/"
def rd(p): return smxconv.read_sprite(p)
def find(mod, name):
    for dp, dn, fn in os.walk(U + mod):
        for f in fn:
            if f.lower() == name.lower(): return os.path.join(dp, f)
print("== Colorful Siege Ram - fixed: idle")
for x in ("x1", "x2"):
    print("  ", x, len(rd(find("local/[sempire] official 52155_[Carnival2022] Colorful Siege Ram - fixed", "u_sie_siege_ram_idleA_%s.sld" % x)).frames), "frames (game wants 16)")
print("== Boar Banquet (sld 94070): does the boar fall?")
m = rd(find("local/[sempire] sld 94070_Villager Event - Boar Banquet", "a_hunt_boar_deathA_x2.sld")); g = rd(GAME + G + "a_hunt_boar_deathA_x2.sld")
same = [frame_pair(m.frames[i], g.frames[i])["iou"] for i in range(min(len(m.frames), len(g.frames)))]
per = 45
print("   frames mod %d game %d" % (len(m.frames), len(g.frames)))
print("   frames equal to the game's falling boar (overlap > 0.98): %d of %d" % (sum(1 for v in same if v > 0.98), len(same)))
print("   last frame of each direction equal to the game's: %s" % [round(same[d * per + per - 1], 2) for d in range(16)])
print("   first frame of each direction equal to the game's: %s" % [round(same[d * per], 2) for d in range(16)])
print("== Herdable Stew (sld 94072): goat and goose decay")
for a in ("goat", "goose"):
    s = rd(find("local/[sempire] sld 94072_Villager Event - Herdable Stew", "a_herd_%s_decayA_x2.sld" % a))
    px = [int(f.alpha.sum()) for f in s.frames]
    print("   %s: %d frames (game wants 60 x 16 = 960); pixels at the start of directions 0-3: %s; at their ends: %s" % (a, len(px), [px[d * 60] for d in range(4)], [px[d * 60 + 59] for d in range(4)]))
print("== Laser Beam Arrows v3: does the spear turn?")
for name in ("p_spear_x2.sld", "p_spear_fire_x2.sld", "p_arrow_x2.sld"):
    s = rd(find("local/[sempire] Laser Beam Arrows v3", name)); g = rd(GAME + G + name)
    boxes = set(); angle = []
    for i in range(0, len(s.frames), 10):
        f = s.frames[i]; ys, xs = np.nonzero(f.alpha)
        if len(xs) < 3: continue
        boxes.add((int(xs.min() - f.anchor_x), int(ys.min() - f.anchor_y), int(xs.max() - f.anchor_x), int(ys.max() - f.anchor_y)))
        gf = g.frames[i]; gy, gx = np.nonzero(gf.alpha)
        if len(gx) < 3: continue
        # main axis direction of both, compared
        def axis(x, y):
            c = np.cov(np.vstack([x - x.mean(), y - y.mean()])); w, v = np.linalg.eigh(c); return v[:, -1]
        a, b = axis(xs, ys), axis(gx, gy)
        angle.append(abs(float(np.degrees(np.arccos(min(1.0, abs(float(a @ b))))))))
    pl = sum(int((f.player > 0).sum()) if f.player is not None else 0 for f in s.frames[::10]); al = sum(int(f.alpha.sum()) for f in s.frames[::10])
    print("   %-18s %d frames (game %d); different outlines in the 32 sampled frames: %d; angle between the beam and the game's projectile: mean %.1f max %.1f degrees; player-colour share %.0f%%" % (name, len(s.frames), len(g.frames), len(boxes), np.mean(angle), np.max(angle), 100.0 * pl / max(1, al)))
print("== particle files in the installed mods against the game's")
P = "resources/_common/particles/"
for mod in ("local/[sempire] photon-laser v3 aligned", "local/[sempire]Lightning Conversion plus fx v2", "local/[sempire] relic glow sun light v3 fast beam",
            "subscribed/57501_[India] Unit Fire Footstep Particles", "subscribed/48132_[Dec2021] Unit Upgrade Sunshine Particles",
            "subscribed/15544_[Mayhem] Calculating Research FX", "subscribed/19319_[Anniversary2020] Research Complete Confetti FX"):
    d = U + mod + "/" + P
    for f in sorted(os.listdir(d)):
        if not f.endswith(".json"): continue
        gp = GAME + P + f
        if not os.path.exists(gp): print("   %-58s %-36s the game has no such file" % (mod[:58], f)); continue
        if open(d + f, "rb").read() == open(gp, "rb").read(): print("   %-58s %-36s byte for byte the game's file" % (mod[:58], f)); continue
        a, b = load_json(d + f), load_json(gp); diffs = []
        walk(a, b, "", diffs, 30)
        only_game = [x.split("'")[1] for x in diffs if "only in the game" in x]; only_mod = [x.split("'")[1] for x in diffs if "only in the mod" in x]
        print("   %-58s %-36s %s" % (mod[:58], f, ("all the game's settings present" if not only_game else "lacks: " + ", ".join(only_game)) + ("; extra: " + ", ".join(only_mod) if only_mod else "")))
