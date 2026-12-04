"""The official Herdable Stew (60286) and Boar Banquet (60287) against the game's files and my rebuild.

For every official file: frames and frames a direction against the game's file;
which frames are the game's own (same pixels, laid on the anchor); the pot or
platter frames against my rebuild (recoloured SMX) and the SMX; whether the pot
and the decays are one picture shared by all animals; the damage layer.
"""
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
sys.path.insert(0, str(ROOT / "new_mandala/experiments/2026-12-01_villager_event"))
import numpy as np
import smxconv
from mandala import genie
from boxer_official import together

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
OUT = ROOT / "new_mandala/output/4_units_animals/villager_event"
OFFICIAL = {"stew": SRC / "60286_[Villager] Herdable Stew" / GR, "banquet": SRC / "60287_[Villager] Boar Banquet" / GR}
MINE = {"stew": OUT / "[sempire] sld 94072_Villager Event - Herdable Stew" / GR,
        "banquet": OUT / "[sempire] sld 94070_Villager Event - Boar Banquet" / GR}
SMX = {"stew": SRC / "[sempire] sld 94072_Villager Event - Herdable Stew" / GR / "smx",
       "banquet": SRC / "[sempire] sld 94070_Villager Event - Boar Banquet" / GR / "smx"}
GAME = SRC / "game"
data = genie.load(GAME / "empires2_x2_p1.dat")


def same(a, b):
    (r1, a1, p1, s1), (r2, a2, p2, s2) = together(a, b)
    return np.array_equal(a1, a2) and np.array_equal(r1[a1], r2[a1]) and np.array_equal(p1[a1], p2[a1]) \
        and np.array_equal(s1, s2)


def diff(a, b):
    (r1, a1, p1, s1), (r2, a2, p2, s2) = together(a, b)
    both = a1 & a2
    plain = both & (p1 == 0) & (p2 == 0)
    return (both.sum() / max((a1 | a2).sum(), 1), np.abs(r1[plain] - r2[plain]).mean() if plain.any() else 0,
            np.abs(p1[both] - p2[both]).mean() if both.any() else 0)


def fmt(d):
    return f"outline {d[0]:.3f} colour {d[1]:5.2f} player {d[2]:5.2f}"


pots = defaultdict(list)       # resolution -> [(animal, frame)]
decays = defaultdict(list)     # (resolution, per) -> [(animal, frames)]
for mod, folder in OFFICIAL.items():
    print(f"\n===== {mod}")
    for path in sorted(folder.glob("*.sld")):
        off = smxconv.read_sprite(path).frames
        name = path.stem
        res = name[-2:]
        kind = "death" if "_death" in name else "decay"
        dmg = sum(int(f.damage_alpha.sum()) for f in off if f.damage_alpha is not None)
        dat = sorted({g.frames for g in genie.graphics(data, name[:-2] + "x1")})
        game_path = GAME / path.name
        line = f"  {name:34s} {len(off):4d} frames (dat: {dat or 'not named'} a direction), damage px {dmg:7d}"
        if not game_path.exists():
            print(line + ", no game file")
            continue
        game = smxconv.read_sprite(game_path).frames
        per = dat[0] if len(dat) == 1 else len(game) // 16
        line += f", game {len(game)}"
        n = min(len(off), len(game))
        equal = [same(off[i], game[i]) for i in range(n)]
        last = {d * per + per - 1 for d in range(16)}
        eq_other = sum(e for i, e in enumerate(equal) if i not in last)
        eq_last = sum(e for i, e in enumerate(equal) if i in last)
        line += f"; same as the game's: {eq_other}/{n - len(last & set(range(n)))} other frames, {eq_last}/16 last frames"
        print(line)
        if not all(e for i, e in enumerate(equal) if i not in last) and kind == "death":
            bad = [i for i, e in enumerate(equal) if not e and i not in last][:8]
            print(f"      differing frames e.g. {bad}: {fmt(diff(off[bad[0]], game[bad[0]]))}")
        mine_path = MINE[mod] / path.name
        if mine_path.exists():
            mine = smxconv.read_sprite(mine_path).frames
            smx = smxconv.read_sprite(SMX[mod] / f"{name}.smx").frames
            n = min(len(off), len(game), len(mine), len(smx))
            if len(off) > 16 * per:
                tail = off[16 * per:]
                print(f"      trailing frames {len(tail)}: same as direction 0's last frame: "
                      f"{[same(t, off[per - 1]) for t in tail]}, as the game's trailing frame: "
                      f"{[same(t, game[16 * per]) if len(game) > 16 * per else None for t in tail]}")
            if kind == "death":
                idx = sorted(last)
                dm = np.mean([diff(off[i], mine[i]) for i in idx], axis=0)
                ds = np.mean([diff(off[i], smx[i]) for i in idx], axis=0)
                print(f"      last frames vs my rebuild {fmt(dm)} | vs SMX {fmt(ds)}")
                if mod == "stew":
                    pots[res].append((name, off[per - 1]))
            else:
                dm = np.mean([diff(off[i], mine[i]) for i in range(0, n, 3)], axis=0)
                ds = np.mean([diff(off[i], smx[i]) for i in range(0, n, 3)], axis=0)
                print(f"      vs my rebuild {fmt(dm)} | vs SMX {fmt(ds)}")
                if mod == "stew":
                    decays[(res, per)].append((name, off))

print("\n===== is the pot one picture?")
for res, items in pots.items():
    first_name, first = items[0]
    print(f"  {res}: same as {first_name}'s: {[n.split('_')[2] + '_' + n.split('_')[3] for n, f in items[1:] if same(f, first)]}")
    others = [n for n, f in items[1:] if not same(f, first)]
    for n in others:
        print(f"      {n}: {fmt(diff(dict(items)[n], first))}")
print("\n===== are the decays shared?")
for (res, per), items in sorted(decays.items()):
    first_name, first = items[0]
    sharing = [n for n, fs in items[1:] if len(fs) == len(first) and all(same(a, b) for a, b in zip(fs[::5], first[::5]))]
    print(f"  {res} {per} a direction: {[n for n, _ in items]}; same as {first_name}: {sharing}")
print("\n===== goat decay x1: which SMX frame of direction 0 is each official frame most like?")
off = smxconv.read_sprite(OFFICIAL["stew"] / "a_herd_goat_decayA_x1.sld").frames
smx = smxconv.read_sprite(SMX["stew"] / "a_herd_goat_decayA_x1.smx").frames
print(f"  official {len(off)} frames, SMX {len(smx)}")
for i in list(range(0, 60, 6)) + [60, 61, 120]:
    best = max(range(min(len(smx), 130)), key=lambda j: diff(off[i], smx[j])[0])
    print(f"  official {i:3d} ~ SMX {best:3d} ({diff(off[i], smx[best])[0]:.3f}); SMX same index {diff(off[i], smx[i])[0]:.3f}")
for name in ("a_hunt_boar_deathB_x1", "a_hunt_boar_decayB_x1"):
    print(f"\n{name} in the dat: {genie.graphics(data, name)}")
