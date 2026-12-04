"""Grid mod review on super: art under the grid vs today's game textures, the grid lines' profile,
the dark snow add-on's darkening. Prints a report; writes nothing but small PNGs to OUT."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala/input_data"
GAME = ROOT / "grid_review/game/2x"
BASE = ROOT / "3_terrain/grid_colours_minimap/mods/map-grid"
ORIG = BASE / "resources/17205_0xDB Ten Five One Grid/resources/_common/terrain/textures/2x"
ADD = BASE / "resources/17248_0xDB Ten Five One Grid - Dark Snow And Ice (addonpatch)/resources/_common/terrain/textures/2x"
MINE = BASE / "my-mod/[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia/resources/_common/terrain/textures/2x"
OUT = Path.home() / "intel/aoe2-mods-ai/new_mandala/experiments/2026-12-02_grid_review"


def load(p):
    im = Image.open(p)
    im.load()
    return np.asarray(im.convert("RGBA")).astype(np.float32)


def line_mask(n, width_frac=6 / 2048):
    """Pixels within a few pixels of a grid line (every n/10), as a 1-D bool array."""
    x = np.arange(n) + 0.5
    step = n / 10
    dist = np.abs(((x / step + 0.5) % 1) - 0.5) * step      # distance to the nearest line
    return dist < max(3, width_frac * n * 1.5)


def art(name):
    o = load(ORIG / name)
    g = load(GAME / name)
    n = o.shape[0]
    if g.shape != o.shape:
        g = np.asarray(Image.fromarray(g.astype(np.uint8)).resize((n, n), Image.LANCZOS)).astype(np.float32)
    lm = line_mask(n)
    away = ~(lm[:, None] | lm[None, :])
    d = np.abs(o[..., :3] - g[..., :3]).max(axis=2)
    alpha = (o[..., 3].min(), g[..., 3].min())
    return name, n, g.shape[0] if g.shape == o.shape else "resized", float(d[away].mean()), float(np.percentile(d[away], 99)), alpha


def profile(names):
    """For the 2048 textures: per offset from a line (in px), fit grid = game*(1-a) + c*a per line kind."""
    kinds = {"thick(10)": [0], "medium(5)": [5], "thin(1)": [1, 2, 3, 4, 6, 7, 8, 9]}
    res = {}
    for kind, ks in kinds.items():
        rows = []
        for off in range(-6, 7):
            xs, ys = [], []
            for name in names:
                o = load(ORIG / name)[..., :3]
                g = load(GAME / name)[..., :3]
                n = o.shape[0]
                if n != 2048 or g.shape != o.shape:
                    continue
                step = n / 10
                for k in ks:
                    c = int(round(k * step)) + off
                    c %= n
                    # take the middle of the column away from crossing lines
                    sel = ~line_mask(n)
                    xs.append(g[sel, c].reshape(-1, 3))
                    ys.append(o[sel, c].reshape(-1, 3))
            x = np.concatenate(xs).ravel()
            y = np.concatenate(ys).ravel()
            # y = (1-a) x + a c  ->  y = s x + t ; a = 1 - s ; c = t / a
            A = np.stack([x, np.ones_like(x)], 1)
            (s, t), *_ = np.linalg.lstsq(A, y, rcond=None)
            a = 1 - s
            rows.append((off, round(float(a), 3), round(float(t / a), 1) if abs(a) > 0.02 else None,
                         round(float(np.abs(y - (s * x + t)).mean()), 2)))
        res[kind] = rows
    return res


def darkening(name):
    """The add-on's dark file vs the plain grid file: fit dark = s*bright + t per channel."""
    b = load(ORIG / name)[..., :3]
    d = load(ADD / name)[..., :3]
    if b.shape != d.shape:
        return name, "sizes differ", b.shape, d.shape
    out = []
    for ch in range(3):
        x = b[..., ch].ravel(); y = d[..., ch].ravel()
        A = np.stack([x, np.ones_like(x)], 1)
        (s, t), *_ = np.linalg.lstsq(A, y, rcond=None)
        out.append((round(float(s), 3), round(float(t), 1), round(float(np.abs(y - s * x - t).mean()), 2)))
    return name, out, float(b.mean()), float(d.mean())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = sorted(p.name for p in ORIG.glob("*.dds"))
    with ProcessPoolExecutor(32) as ex:
        print("== art away from the lines (|grid - game|, max of RGB): mean, p99")
        for r in ex.map(art, names):
            flag = "  <-- differs" if r[3] > 8 else ""
            print(f"{r[0]:26} {r[1]:5} game={r[2]!s:8} mean={r[3]:6.2f} p99={r[4]:6.1f} alpha_min={r[5]}{flag}")
        print("== add-on darkening (dark = s*bright + t per channel; residual)")
        for r in ex.map(darkening, sorted(p.name for p in ADD.glob("*.dds"))):
            print(r)
    print("== grid line profile on 2048 textures (offset px, alpha, colour, residual)")
    plain = [n for n in names if n.startswith(("g_gr", "g_ds", "g_des", "g_pal", "g_rck", "g_bch"))][:8]
    for kind, rows in profile(plain).items():
        print(kind)
        for r in rows:
            print("   ", r)
