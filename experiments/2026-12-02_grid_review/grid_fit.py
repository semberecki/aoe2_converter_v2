"""Fit the grid model (line widths, alpha, colour, crossings) against the author's textures."""
import itertools
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala/input_data"
GAME = ROOT / "grid_review/game/2x"
ORIG = ROOT / "3_terrain/grid_colours_minimap/mods/map-grid/resources/17205_0xDB Ten Five One Grid/resources/_common/terrain/textures/2x"


def load(p):
    im = Image.open(p)
    im.load()
    return np.asarray(im.convert("RGB")).astype(np.float32)


def coverage(n, widths):
    """Per pixel column: coverage (0..1) of each line kind; lines at k*n/10, width scaled by n/2048."""
    s = n / 2048
    x0 = np.arange(n, dtype=np.float64)
    out = np.zeros(n)
    for k in range(10):
        w = widths[0] if k == 0 else widths[1] if k == 5 else widths[2]
        w *= s
        c = k * n / 10
        for shift in (-n, 0, n):
            lo, hi = c + shift - w / 2, c + shift + w / 2
            out = np.maximum(out, np.clip(np.minimum(x0 + 1, hi) - np.maximum(x0, lo), 0, 1))
    return out


def model(game, widths, alpha, colour, cross):
    n = game.shape[0]
    cv = coverage(n, widths)
    a1 = alpha * cv
    ax, ay = a1[None, :], a1[:, None]
    if cross == "max":
        a = np.maximum(ax, ay)
    else:                                   # "over": two layers composited
        a = 1 - (1 - ax) * (1 - ay)
    return game * (1 - a[..., None]) + colour * a[..., None]


def err(names, **kw):
    e = []
    for nm in names:
        g, o = load(GAME / nm), load(ORIG / nm)
        m = model(g, **kw)
        n = g.shape[0]
        cv = coverage(n, kw["widths"]) > 0
        near = cv[None, :] | cv[:, None]
        e.append(np.abs(m - o).max(axis=2)[near].mean())
    return float(np.mean(e))


names = ["g_grs.dds", "g_gr2.dds", "g_ds3.dds", "g_rck.dds", "g_for.dds", "g_r01.dds", "g_wt2.dds", "g_sno.dds"]
g, o = load(GAME / "g_grs.dds"), load(ORIG / "g_grs.dds")
d = (o - g).mean(axis=2)
print("thick line profile, row 1000, cols 2030..2047 and 0..14:", np.round(d[1000:1010, list(range(2030, 2048)) + list(range(0, 15))].mean(0), 1))
print("crossing of thin lines near (205,205):")
print(np.round(d[198:213, 198:213], 0))
best = None
for wt, wm, wn, alpha, colour, cross in itertools.product([14, 16], [8], [3, 4, 5], [0.45, 0.48], [112, 116, 120], ["max", "over"]):
    kw = dict(widths=(wt, wm, wn), alpha=alpha, colour=colour, cross=cross)
    e = err(names[:3], **kw)
    if best is None or e < best[0]:
        best = (e, kw)
print("best on 3:", best)
print("check on all 8:", err(names, **best[1]))
