"""Batch D: numbers compare.py does not give, for the mods of batch D.

For every file of the batch: frames of SMX / SLD / game, shape overlap and
colour difference of the SLD against the game's file (is the official art the
game's own?), empty frames, and where two files with one frame difference
part ways (which frame is the extra one). Plus a few pairings across names:
the official paladin against the game's crusader knight, the sheep's idleA
against idleB, the knight's idleB of the game against idleA.

    D_check.py [pattern]      only files whose stem contains pattern

Run on super, from new_mandala/mandala, with .venv/bin/python.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import compare  # noqa: E402
from compare import smxconv, frame_pair  # noqa: E402

MODS = compare.MODS
GAME = compare.GAME
OFF_GAME = None


def find(event, side, mod, stem):
    d = MODS / event / side
    for m in d.iterdir():
        if m.name.startswith(mod):
            for p in m.rglob("*"):
                if p.stem.lower() == stem.lower() and p.suffix.lower() in (".smx", ".sld"):
                    return p
    return None


MODS_D = [
    ("2022_07_Sun_Festival", "94223", "97907", "u_inf_eliteeaglewarrior", ["attackA", "deathA", "decayA", "idleA", "walkA"]),
    ("2022_08_Dress_to_Impress", "96732", "109601", "a_herd_sheep", ["deathA", "decayA", "idleA", "idleB", "walkA"]),
    ("2022_08_Dress_to_Impress", "96733", "109604", "u_inf_manatarms", ["attackA", "deathA", "decayA", "idleA", "walkA"]),
    ("2022_08_Dress_to_Impress", "96734", "109603", "u_cav_paladin", ["attackA", "deathA", "decayA", "idleA", "idleB", "walkA"]),
    ("2022_08_Dress_to_Impress", "96735", "109602", "u_cav_knight", ["attackA", "deathA", "decayA", "idleA", "idleC", "walkA"]),
    ("2022_09_Penguin_Party", "96739", "112770", "s_town_center", ["extra"]),
    ("2022_09_Penguin_Party", "96741", "112771", "u_inf_eaglewarrior", ["attackA", "deathA", "decayA", "idleA", "walkA"]),
    ("2022_09_Penguin_Party", "96742", "112772", "u_cav_knight", ["attackA", "deathA", "decayA", "idleA", "idleC", "walkA"]),
    ("2022_10_AoE25_25th_Anniversary", "110117", "126738", "s_town_center", ["extra"]),
    ("2020_04_Greatest_Medieval_Technologies", "14787", "15285", "u_sie_bombard_cannon", ["attackA", "deathA", "decayA", "idleA", "walkA"]),
    ("2020_10_Age_of_Empires_III_DE_Launch", "18715", "18962", "u_arc_handcannoneer", ["attackA", "deathA", "decayA", "idleA", "walkA"]),
]


def read(path):
    """Sprite, with the canvas-overhang files read through a widened copy (see D_scan.py)."""
    try:
        return smxconv.read_sprite(str(path))
    except Exception:                                            # noqa: BLE001
        import struct
        import D_scan
        buf, frames = D_scan.walk(path)
        patched = bytearray(buf)
        # every frame gets the same wider canvas: a frame builds on the one
        # before (layer flag 0x80) only when both have the same size
        nw = max(max([w] + [b[2] for _n, b, _f in layers if b]) for _i, _h, w, h, _x, _y, _t, layers in frames)
        nh = max(max([h] + [b[3] for _n, b, _f in layers if b]) for _i, _h, w, h, _x, _y, _t, layers in frames)
        for i, head, w, h, ax, ay, ftype, layers in frames:
            struct.pack_into("<HH", patched, head, max(w, nw), max(h, nh))
        D_scan.TMP.mkdir(parents=True, exist_ok=True)
        tmp = D_scan.TMP / ("%d_%s" % (id(buf), Path(path).name))
        tmp.write_bytes(bytes(patched))
        try:
            return smxconv.read_sprite(str(tmp))
        finally:
            tmp.unlink()


def pair_stats(a, b, offset=0):
    """Mean overlap, mean colour, frames overlapping < 0.5, of a[i] against b[i + offset]."""
    n = min(len(a.frames), len(b.frames) - offset)
    iou, col, low = [], [], []
    for i in range(n):
        p = frame_pair(a.frames[i], b.frames[i + offset])
        iou.append(p["iou"])
        col.append(p["colour"])
        if p["iou"] < 0.5:
            low.append(i)
    return float(np.mean(iou)), float(np.mean(col)), low, iou


def empties(s):
    return [i for i, f in enumerate(s.frames) if not f.alpha.any()]


def split_point(a, b):
    """For files differing by one frame: the first frame where a[i] matches b[i+1] better than b[i]."""
    n = min(len(a.frames), len(b.frames)) - 1
    _m, _c, _l, same = pair_stats(a, b, 0)
    _m, _c, _l, plus = pair_stats(a, b, 1)
    for i in range(n):
        if plus[i] > same[i] + 0.05 and all(plus[j] >= same[j] - 0.01 for j in range(i, min(n, i + 20))):
            return i
    return None


def job(args):
    event, off, oth, unit, action, size = args
    stem = "%s_%s_%s" % (unit, action, size)
    out = [stem + "  (" + event + ")"]
    so, ss = find(event, "official", off, stem), find(event, "zetnus", oth, stem)
    sld = read(so)
    smx = read(ss)
    gp = GAME / (stem + ".sld")
    game = read(gp) if gp.exists() else None
    out.append("  frames smx %d sld %d game %s" % (len(smx.frames), len(sld.frames), len(game.frames) if game else "-"))
    e_smx, e_sld = empties(smx), empties(sld)
    if e_smx or e_sld:
        out.append("  empty frames: smx %s sld %s game %s" % (e_smx[:12], e_sld[:12], empties(game)[:12] if game else "-"))
    m, c, low, _ = pair_stats(smx, sld)
    out.append("  smx~sld  overlap %.3f colour %.1f low-overlap frames %s" % (m, c, low[:15]))
    if game:
        m, c, low, _ = pair_stats(sld, game)
        out.append("  sld~game overlap %.3f colour %.1f low-overlap frames %d %s" % (m, c, len(low), low[:15]))
        m, c, low, _ = pair_stats(smx, game)
        out.append("  smx~game overlap %.3f colour %.1f" % (m, c))
        if len(sld.frames) == len(game.frames) + 1:
            out.append("  sld one frame longer than game: parts ways at frame %s" % split_point(game, sld))
        pl = lambda s: sum(int((f.player > 0).sum()) for f in s.frames if f.player is not None)
        dm = lambda s: sum(1 for f in s.frames if f.damage is not None)
        out.append("  player pixels sld %d game %d | frames with damage layer sld %d game %d"
                   % (pl(sld), pl(game), dm(sld), dm(game)))
    if unit == "u_cav_paladin":
        cp = GAME / (stem.replace("paladin", "crusader_knight") + ".sld")
        ck = read(cp)
        m, c, low, _ = pair_stats(sld, ck)
        out.append("  sld~game crusader_knight frames %d overlap %.3f colour %.1f low %s" % (len(ck.frames), m, c, low[:10]))
    return "\n".join(out)


def extras():
    out = []
    g = lambda n: read(GAME / n)
    for size in ("x1",):
        ia = read(find("2022_08_Dress_to_Impress", "official", "96732", "a_herd_sheep_idleA_" + size))
        ib = read(find("2022_08_Dress_to_Impress", "official", "96732", "a_herd_sheep_idleB_" + size))
        m, c, low, _ = pair_stats(ia, ib)
        out.append("sheep official idleA~idleB %s: overlap %.3f colour %.1f low %d" % (size, m, c, len(low)))
        gi = g("a_herd_sheep_idleA_%s.sld" % size)
        for name, s in (("idleA", ia), ("idleB", ib)):
            m, c, low, _ = pair_stats(gi, s)
            out.append("sheep game idleA ~ official %s: overlap %.3f colour %.1f; split %s" % (name, m, c, split_point(gi, s)))
        ka, kb, kc = g("u_cav_knight_idleA_%s.sld" % size), g("u_cav_knight_idleB_%s.sld" % size), g("u_cav_knight_idleC_%s.sld" % size)
        out.append("knight game frames idleA %d idleB %d idleC %d" % (len(ka.frames), len(kb.frames), len(kc.frames)))
        for name, s in (("idleB~idleA", (kb, ka)), ("idleB~idleC", (kb, kc)), ("idleA~idleC", (ka, kc))):
            m, c, low, _ = pair_stats(*s)
            out.append("knight game %s: overlap %.3f colour %.1f" % (name, m, c))
        for mod, ev in (("96735", "2022_08_Dress_to_Impress"), ("96742", "2022_09_Penguin_Party")):
            a = read(find(ev, "official", mod, "u_cav_knight_idleA_" + size))
            cc = read(find(ev, "official", mod, "u_cav_knight_idleC_" + size))
            m, c, low, _ = pair_stats(a, cc)
            out.append("knight official %s idleA~idleC: overlap %.3f colour %.1f" % (mod, m, c))
    return "\n".join(out)


def main():
    pat = sys.argv[1] if len(sys.argv) > 1 else ""
    jobs = []
    for event, off, oth, unit, actions in MODS_D:
        for a in actions:
            for size in ("x1", "x2"):
                if pat in "%s_%s_%s" % (unit, a, size):
                    jobs.append((event, off, oth, unit, a, size))
    with ProcessPoolExecutor(32) as pool:
        for text in pool.map(job, jobs):
            print(text, flush=True)
    if not pat:
        print(extras())


if __name__ == "__main__":
    main()
