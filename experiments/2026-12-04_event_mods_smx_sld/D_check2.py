"""Batch D, second round: the knight's idle files crossed over, and the
structure (frames per direction) of the bombard cannon's decay.

Run on super, from new_mandala/mandala, with .venv/bin/python.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from D_check import read, find, pair_stats, GAME  # noqa: E402


def g(n):
    return read(GAME / n)


def knight():
    for size in ("x1",):
        ga, gb, gc = (g("u_cav_knight_idle%s_%s.sld" % (k, size)) for k in "ABC")
        for mod, ev in (("96735", "2022_08_Dress_to_Impress"), ("109602", "2022_08_Dress_to_Impress")):
            side = "official" if mod == "96735" else "zetnus"
            ma = read(find(ev, side, mod, "u_cav_knight_idleA_" + size))
            mc = read(find(ev, side, mod, "u_cav_knight_idleC_" + size))
            for mn, m in (("idleA", ma), ("idleC", mc)):
                for gn, gg in (("idleA", ga), ("idleB", gb), ("idleC", gc)):
                    o, c, low, _ = pair_stats(m, gg)
                    print("knight %s %s %s ~ game %s: overlap %.3f colour %.1f low %d" % (side, mod, mn, gn, o, c, len(low)))


def signature(s):
    """Per frame: opaque pixel count and box relative to the anchor."""
    out = []
    for f in s.frames:
        ys, xs = np.nonzero(f.alpha)
        if len(xs) == 0:
            out.append((0, None))
        else:
            out.append((len(xs), (int(xs.min()) - f.anchor_x, int(ys.min()) - f.anchor_y,
                                   int(xs.max()) - f.anchor_x, int(ys.max()) - f.anchor_y)))
    return out


def bombard():
    ev = "2020_04_Greatest_Medieval_Technologies"
    for size in ("x1",):
        sld = read(find(ev, "official", "14787", "u_sie_bombard_cannon_decayA_" + size))
        smx = read(find(ev, "zetnus", "15285", "u_sie_bombard_cannon_decayA_" + size))
        game = g("u_sie_bombard_cannon_decayA_%s.sld" % size)
        for name, s in (("game", game), ("sld", sld), ("smx", smx)):
            sig = signature(s)
            print("== %s decay %s: %d frames; opaque pixels per frame:" % (name, size, len(sig)))
            per = 20 if name == "game" else 30
            for d in range(len(sig) // per):
                print("  dir %2d: %s" % (d, " ".join("%4d" % (n // 10) for n, _b in sig[d * per:(d + 1) * per])))
        # each game frame: which mod frame matches it best (shape)
        from compare import frame_pair
        print("== best SLD frame for each game frame (shape overlap)")
        best = []
        for i, gf in enumerate(game.frames):
            scores = [frame_pair(gf, sf)["iou"] for sf in sld.frames]
            j = int(np.argmax(scores))
            best.append((j, scores[j]))
        for d in range(16):
            print("  game dir %2d: %s" % (d, " ".join("%d(%.2f)" % b for b in best[d * 20:(d + 1) * 20])))


if __name__ == "__main__":
    what = sys.argv[1:] or ["knight", "bombard"]
    if "knight" in what:
        knight()
    if "bombard" in what:
        bombard()
