"""Does smoothing the SMX palette noise bring the mod's pictures closer to the game's?

Test bed: the mod's animal frames (SMX, palette 28) against the game's SLD frames of
the same animal and frame. Colours recoloured with a match learned on the OTHER animals.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
import numpy as np
import smxconv
from mandala.recolour import ColourMatch, pixel_pairs

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
STEW = SRC / "[sempire] sld 94072_Villager Event - Herdable Stew" / GR
BOAR = SRC / "[sempire] sld 94070_Villager Event - Boar Banquet" / GR
ANIMALS = {n: STEW for n in ("a_herd_buffalo_deathA", "a_herd_cow_black_deathA", "a_herd_cow_brown_deathA",
                              "a_herd_goat_deathA", "a_herd_goose_deathA", "a_herd_llama_deathA",
                              "a_herd_pig_deathA", "a_herd_sheep_deathA", "a_herd_turkey_deathA")}
ANIMALS["a_hunt_boar_deathA"] = BOAR
TEST = ["a_herd_sheep_deathA", "a_herd_cow_brown_deathA", "a_herd_goat_deathA", "a_hunt_boar_deathA"]

frames = {}
for name, folder in ANIMALS.items():
    game = smxconv.read_sprite(SRC / "game" / f"{name}_x2.sld").frames
    old = smxconv.read_sprite(folder / "smx" / f"{name}_x2.smx").frames
    per = len(game) // 16
    idx = [d * per + k for d in range(0, 16, 2) for k in range(0, per - 1, 5)]
    frames[name] = [(game[i].cropped(align=1), old[i]) for i in idx]


def shifted(a, dy, dx):
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    ys, yd = (slice(max(dy, 0), h), slice(0, h - max(dy, 0))) if dy >= 0 else (slice(0, h + dy), slice(-dy, h))
    xs, xd = (slice(max(dx, 0), w), slice(0, w - max(dx, 0))) if dx >= 0 else (slice(0, w + dx), slice(-dx, w))
    out[yd, xd] = a[ys, xs]
    return out


def gauss(rgb, ok, sigma):
    r = 1 if sigma < 0.9 else 2
    acc = np.zeros(rgb.shape, float)
    wsum = np.zeros(rgb.shape[:2], float)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            k = np.exp(-(dy * dy + dx * dx) / (2 * sigma * sigma))
            m = shifted(ok, dy, dx) * k
            acc += shifted(rgb.astype(float), dy, dx) * m[..., None]
            wsum += m
    out = rgb.astype(float).copy()
    out[ok] = acc[ok] / wsum[ok][:, None]
    return out


def bilateral(rgb, ok, sigma, range_sigma):
    r = 2
    x = rgb.astype(float)
    acc = np.zeros(x.shape)
    wsum = np.zeros(x.shape[:2])
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            n = shifted(x, dy, dx)
            k = np.exp(-(dy * dy + dx * dx) / (2 * sigma * sigma)) * shifted(ok, dy, dx)
            k = k * np.exp(-((n - x) ** 2).sum(2) / (2 * range_sigma ** 2))
            acc += n * k[..., None]
            wsum += k
    out = x.copy()
    out[ok] = acc[ok] / wsum[ok][:, None]
    return out


def median(rgb, ok):
    x = rgb.astype(float)
    stack = np.stack([shifted(x, dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)])
    oks = np.stack([shifted(ok, dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)])
    stack[~oks] = np.nan
    out = x.copy()
    med = np.nanmedian(stack, axis=0)
    out[ok] = med[ok]
    return out


FILTERS = {"none": lambda rgb, ok: rgb.astype(float),
           "gauss 0.5": lambda rgb, ok: gauss(rgb, ok, 0.5),
           "gauss 0.7": lambda rgb, ok: gauss(rgb, ok, 0.7),
           "gauss 1.0": lambda rgb, ok: gauss(rgb, ok, 1.0),
           "median 3x3": median,
           "bilateral 1/20": lambda rgb, ok: bilateral(rgb, ok, 1.0, 20),
           "bilateral 1/40": lambda rgb, ok: bilateral(rgb, ok, 1.0, 40)}

results = {f: [] for f in FILTERS}
for test in TEST:
    old_c, game_c = [], []
    for name, pairs in frames.items():
        if name == test:
            continue
        o, g = pixel_pairs([p[0] for p in pairs], [p[1] for p in pairs], [(i, i) for i in range(len(pairs))], every=4)
        old_c.append(o); game_c.append(g)
    match = ColourMatch.learn(np.concatenate(old_c), np.concatenate(game_c))
    for fname, f in FILTERS.items():
        errs = []
        for g, o in frames[test]:
            ok = o.alpha & ((o.player == 0) if o.player is not None else True)
            fixed = o.rgb.copy()
            plain = o.alpha & (o.player == 0)
            fixed[plain] = match.colours(o.rgb[plain])
            smooth = f(fixed, ok)
            q = type(o)(o.anchor_x, o.anchor_y, np.clip(smooth + 0.5, 0, 255).astype(np.uint8), o.alpha, o.player)
            a, b = pixel_pairs([g], [q], [(0, 0)])
            errs.append(np.abs(a.astype(int) - b.astype(int)).ravel())
        results[fname].append(np.concatenate(errs).mean())
print(f"{'filter':16s}" + "".join(f"{t.split('_')[2]:>12s}" for t in TEST) + "        mean")
for fname, r in results.items():
    print(f"{fname:16s}" + "".join(f"{v:12.2f}" for v in r) + f"{np.mean(r):12.2f}")
