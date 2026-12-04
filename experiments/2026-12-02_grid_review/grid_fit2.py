"""Finer fit of the grid: per-channel line colour, alpha per line kind, widths; error vs the author's files."""
import itertools
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala/input_data"
GAME = ROOT / "grid_review/game/2x"
ORIG = ROOT / "3_terrain/grid_colours_minimap/mods/map-grid/resources/17205_0xDB Ten Five One Grid/resources/_common/terrain/textures/2x"
NAMES = ["g_grs", "g_gr2", "g_gr3", "g_ds3", "g_rck", "g_des", "g_for", "g_r01", "g_wt2", "g_sno", "g_fm1", "g_sha"]


def load(p):
    im = Image.open(p)
    im.load()
    return np.asarray(im.convert("RGB")).astype(np.float32)


def cover(n, w_thick, w_mid, w_thin):
    s = n / 2048
    x = np.arange(n, dtype=np.float64)
    kinds = np.zeros((3, n))
    for k in range(10):
        kind, w = (0, w_thick) if k == 0 else (1, w_mid) if k == 5 else (2, w_thin)
        w *= s
        for sh in (-n, 0, n):
            c = k * n / 10 + sh
            kinds[kind] = np.maximum(kinds[kind], np.clip(np.minimum(x + 1, c + w / 2) - np.maximum(x, c - w / 2), 0, 1))
    return kinds


def fit_one(name):
    """Least squares for alpha per kind and line colour per channel, given widths; returns stats."""
    g, o = load(GAME / f"{name}.dds"), load(ORIG / f"{name}.dds")
    out = {}
    for widths in [(16, 8, 4), (16, 8, 4.5), (14, 8, 4), (18, 8, 4), (16, 8, 3.5)]:
        kv = cover(g.shape[0], *widths)
        # 1-D alpha per column/row = max over kinds weighted later; use pixels on exactly one line (no crossing)
        on_col = kv.max(0)
        best = None
        for a_thick, a_mid, a_thin in itertools.product([0.44, 0.47, 0.50], [0.44, 0.47, 0.50], [0.44, 0.47, 0.50]):
            a1 = np.max(kv * np.array([a_thick, a_mid, a_thin])[:, None], axis=0)
            a = np.maximum(a1[None, :], a1[:, None])[..., None]
            near = (on_col[None, :] > 0) | (on_col[:, None] > 0)
            # colour per channel by least squares: o - g(1-a) = a c
            A = a[near].ravel()
            col = [float((A * (o[..., ch][near] - g[..., ch][near] * (1 - a[..., 0][near]))).sum() / (A * A).sum())
                   for ch in range(3)]
            m = g * (1 - a) + np.array(col) * a
            e = float(np.abs(m - o).max(axis=2)[near].mean())
            if best is None or e < best[0]:
                best = (round(e, 2), (a_thick, a_mid, a_thin), [round(c) for c in col])
        out[widths] = best
    noise = np.abs(g - o).max(axis=2)
    return name, out


if __name__ == "__main__":
    with ProcessPoolExecutor(12) as ex:
        for name, out in ex.map(fit_one, NAMES):
            print(name)
            for w, b in out.items():
                print("   ", w, b)
