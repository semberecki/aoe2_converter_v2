"""What did a rebuild change? Every SLD of an installed mod against the rebuilt file of that name.

    python compare_builds.py <mods\local> <output folder> <report.tsv> [processes]

MODS below says where each installed mod's rebuilt files lie under the output folder. Both
files are read as the game shows them. For every file: the same bytes, or in how many frames
and pixels the picture (colour or presence) differs, and the most in one frame.
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_mods import frames  # noqa: E402

G = "resources/_common/drs/graphics"
MODS = {    # installed mod -> folders of the rebuilt files (the first that has the file counts)
    "[sempire] manadala mango": ["01_mangonel"],
    "[sempire] animal icons v4": ["05_animals/mod/[sempire] animal icons v4/" + G],
    "[sempire] priests with relic sunbeam v3":
        ["04_priests/priest_sunbeam_mod/[sempire] priests with relic sunbeam v3/" + G],
    "[sempire] sld 94070_Villager Event - Boar Banquet":
        ["17_villager_event/[sempire] sld 94070_Villager Event - Boar Banquet/" + G],
    "[sempire] sld 94071_Villager Event - Boxer Villagers":
        ["17_villager_event/[sempire] sld 94071_Villager Event - Boxer Villagers/" + G],
    "[sempire] sld 94072_Villager Event - Herdable Stew":
        ["17_villager_event/[sempire] sld 94072_Villager Event - Herdable Stew/" + G],
    "[sempire] Building Foundation Label (with Player Colors) regenerated":
        # the script's own mod folder has the earlier name; the mill's foundation is mill_foundation.py's
        ["11_foundations/mod/[sempire] Building Foundation Label (with Player Color) - farms/" + G,
         "03_building_farms/mill"],
    "[sempire] Short Walls (proper SLD, RoomOnFire height) - from 604137_[RoomOnFire] - Short Walls":
        ["14_short_walls/mod/[sempire] Short Walls (proper SLD, RoomOnFire height) - from "
         "604137_[RoomOnFire] - Short Walls/" + G],
    "[sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - Bold Fish Border":
        ["22_fish_border/mod/[sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - "
         "Bold Fish Border/" + G],
    "[sempire] units as heroes resynced":
        ["10_units_as_heroes/mods/2_attack_resynced/[sempire] units as heroes resynced/" + G],
    "[sempire] jarl mameluke_range and mule cart": ["06_mameluke", "08_mule_cart"],
    "[sempire] Laser Beam Arrows v4": ["19_laser_arrows/[sempire] Laser Beam Arrows v4/" + G],
    "[sempire] official 14787_[AoE25] Golden Bombard Cannons - fixed":
        ["26_official_skins/fixed/[sempire] official 14787_[AoE25] Golden Bombard Cannons - fixed/" + G],
    "[sempire] official 21735_[WomensHistory] Gbeto to Princess Yodit - fixed":
        ["26_official_skins/fixed/[sempire] official 21735_[WomensHistory] Gbeto to Princess Yodit - fixed/" + G],
    "[sempire] official 52155_[Carnival2022] Colorful Siege Ram - fixed":
        ["26_official_skins/fixed/[sempire] official 52155_[Carnival2022] Colorful Siege Ram - fixed/" + G],
    "[sempire] official 52159_[Carnival2022] Festive Spearman Line - fixed":
        ["26_official_skins/fixed/[sempire] official 52159_[Carnival2022] Festive Spearman Line - fixed/" + G],
    "[sempire] Shah Ismail as Mameluke": ["33_ismail_on_savar/[sempire] Shah Ismail as Mameluke/" + G],
}


SUFFIX = " sld_fix"        # at the end of a fixed mod's folder in mods\\local since 2026-12-13


def installed(mods, mod):
    """The mod's folder in mods\\local: under its name, or with SUFFIX if it has been renamed."""
    renamed = os.path.join(mods, mod + SUFFIX)
    return renamed if os.path.isdir(long(renamed)) else os.path.join(mods, mod)


def long(path):
    return "\\\\?\\" + os.path.abspath(path) if os.name == "nt" else path


def compare(job):
    mod, name, old, new = job
    if new is None:
        return mod, name, "no rebuilt file", 0, 0, 0, 0, 0
    try:
        if os.path.getsize(old) == os.path.getsize(new) and open(old, "rb").read() == open(new, "rb").read():
            return mod, name, "same bytes", 0, 0, 0, 0, 0
        a = frames(old, False)
        count = differing = px = worst = other = 0
        b = list(frames(new, False))
        for i, (ax, ay, pa, _) in enumerate(a):
            count += 1
            if i >= len(b):
                continue
            bx, by, pb, _ = b[i]
            if (ax, ay) != (bx, by) or pa.shape != pb.shape:
                # lay both on one canvas by their anchors
                left, top = max(ax, bx), max(ay, by)
                h = top + max(pa.shape[0] - ay, pb.shape[0] - by)
                w = left + max(pa.shape[1] - ax, pb.shape[1] - bx)
                ca, cb = np.zeros((h, w, 4), np.uint8), np.zeros((h, w, 4), np.uint8)
                ca[top - ay:top - ay + pa.shape[0], left - ax:left - ax + pa.shape[1]] = pa
                cb[top - by:top - by + pb.shape[0], left - bx:left - bx + pb.shape[1]] = pb
                pa, pb = ca, cb
                other += 1
            d = int((pa != pb).any(-1).sum())
            differing += d > 0
            px += d
            worst = max(worst, d)
        state = "picture the same" if px == 0 and count == len(b) else "changed"
        if count != len(b):
            state = f"frames {count} -> {len(b)}"
        return mod, name, state, count, differing, px, worst, other
    except Exception as problem:
        return mod, name, f"{type(problem).__name__}: {problem}", 0, 0, 0, 0, 0


if __name__ == "__main__":
    mods, output, target = sys.argv[1:4]
    jobs = []
    only = sys.argv[5] if len(sys.argv) > 5 else ""       # part of a mod's name: only those
    for mod, folders in MODS.items():
        if only not in mod:
            continue
        graphics = os.path.join(installed(mods, mod), G)
        for d, _, files in os.walk(long(graphics)):
            for f in sorted(files):
                if not f.lower().endswith(".sld"):
                    continue
                if os.path.normcase(d) != os.path.normcase(long(graphics)):
                    continue                        # side folders of older work
                new = next((long(os.path.join(output, folder, f)) for folder in folders
                            if os.path.isfile(long(os.path.join(output, folder, f)))), None)
                jobs.append((mod, f, os.path.join(d, f), new))
    jobs.sort(key=lambda job: -os.path.getsize(job[2]))
    rows = []
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 10) as pool:
        for done, row in enumerate(pool.imap_unordered(compare, jobs, chunksize=1), 1):
            rows.append(row)
            if done % 100 == 0:
                print(done, "of", len(jobs), flush=True)
    rows.sort()
    with open(target, "w", encoding="utf-8") as fh:
        fh.write("mod\tfile\tresult\tframes\tframes differing\tpixels differing\tmost in a frame\t"
                 "frames laid elsewhere\n")
        for row in rows:
            fh.write("\t".join(str(v) for v in row) + "\n")
    for mod in MODS:
        mine = [r for r in rows if r[0] == mod]
        kinds = {}
        for r in mine:
            key = r[2] if r[2] in ("same bytes", "picture the same", "changed", "no rebuilt file") else "other: " + r[2]
            kinds[key] = kinds.get(key, 0) + 1
        changed = [r for r in mine if r[2] == "changed"]
        worst = max(changed, key=lambda r: r[6], default=None)
        print(f"{mod[:62]:62s} {len(mine):4d} files: {kinds}"
              + (f" | most: {worst[1]} {worst[6]} px in a frame, {worst[5]} in all" if worst else ""))
