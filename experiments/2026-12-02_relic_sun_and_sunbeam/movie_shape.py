"""Shape of the relic's sun and of the monk's icon in the user's movie."""
from pathlib import Path

import numpy as np
from PIL import Image

MOVIE = Path.home() / "intel/aoe2-mods-ai/new_mandala/input_data/4_units_animals/priests/carry_2022/AoE2DE_s_yL8Tb12RUt.gif"
OUT = Path.home() / "intel/aoe2-mods-ai/new_mandala/experiments/2026-12-02_relic_sun_and_sunbeam/movie"


def shape(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) < 20:
        return None
    w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    cx, cy = xs.mean(), ys.mean()
    cov = np.cov(np.vstack([xs - cx, ys - cy]))
    return dict(w=int(w), h=int(h), cx=cx, cy=cy, sx=np.sqrt(cov[0, 0]), sy=np.sqrt(cov[1, 1]), n=len(xs),
                x0=int(xs.min()), y0=int(ys.min()))


def main():
    im = Image.open(MOVIE)
    rows = []
    for i in range(im.n_frames):
        im.seek(i)
        rgb = np.asarray(im.convert("RGB")).astype(int)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        luma = 0.3 * r + 0.59 * g + 0.11 * b
        bright = (luma > 215) & (r > 200) & (g > 190)          # the sun's light yellow and white
        blue = (b > 180) & (r < 90) & (g < 140)                 # the icon's player-colour rim
        left = np.zeros_like(bright)
        left[300:520, 330:530] = True                           # around the relic's sun
        right = np.zeros_like(bright)
        right[280:480, 900:1110] = True                         # around the monk's icon
        rows.append((i, shape(bright & left), shape(blue & right), shape(bright & right)))
    for i, sun, rim, inner in rows[::10] + rows[-1:]:
        print(i, "relic sun", {k: round(v, 1) for k, v in sun.items()} if sun else None)
        print("   icon rim", {k: round(v, 1) for k, v in rim.items()} if rim else None)
        print("   icon sun", {k: round(v, 1) for k, v in inner.items()} if inner else None)
    suns = [s for _, s, _, _ in rows if s]
    rims = [s for _, _, s, _ in rows if s]
    for name, group in (("relic sun", suns), ("icon rim", rims)):
        w = np.array([s["w"] for s in group]); h = np.array([s["h"] for s in group])
        sx = np.array([s["sx"] for s in group]); sy = np.array([s["sy"] for s in group])
        cx = np.array([s["cx"] for s in group]); cy = np.array([s["cy"] for s in group])
        print(f"{name}: width {np.median(w)} height {np.median(h)} (h/w {np.median(h / w):.3f}); "
              f"spread x {np.median(sx):.2f} y {np.median(sy):.2f} (y/x {np.median(sy / sx):.3f}); "
              f"middle x {cx.min():.0f}-{cx.max():.0f} y {cy.min():.0f}-{cy.max():.0f}")


if __name__ == "__main__":
    main()
