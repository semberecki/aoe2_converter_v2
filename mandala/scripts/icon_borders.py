r"""Icons with a thick border of another colour instead of red: the small hunt's deer and the
unlurable hunt's chicken dark green, the herd's sheep and cow gold.

    .venv\Scripts\python.exe scripts\icon_borders.py

From the red-bordered icons in icons/ to the new ones (ICONS below), which unit_icons.py
draws. Two steps on every picture:

1. **Another colour instead of red.** The border is the near-pure red around the drawing (red
   at least 200, green at most 30, blue at most 15) - the chicken's comb (224, 16, 32), its
   darker reds and the cow's pink are not, and stay. Where the border's soft inner edge mixes
   its red with the drawing's own colour, each pixel is split into the two (the drawing's
   colour carried out from the nearest pixel that is not border) and only the red part takes
   the new colour.
2. **Thicker, outwards.** The border is grown by EXTRA pixels of the picture outwards, its new
   outer edge smoothed over one pixel; the canvas is widened by EXTRA on every side to hold
   it. Drawn EXTRA * 2 / its old width wider (see unit_icons.py), the animal inside keeps
   its size in the game and only the border is thicker.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
DARK_GREEN = (0, 110, 30)       # (40, 220, 40) bright and (0, 170, 40) medium were tried
GOLD = (235, 170, 0)            # (255, 215, 0) bright yellow and (190, 130, 0) dark gold were tried
ICONS = [                       # (red-bordered icon, the one written, its border's colour)
    ("small-hunt-deer-outline.png", "small-hunt-deer-green.png", DARK_GREEN),
    ("unlurable-hunt-chicken.png", "unlurable-hunt-chicken-green.png", DARK_GREEN),
    ("herdables-sheep-white.png", "herdables-sheep-gold.png", GOLD),
    ("herdables-cow.png", "herdables-cow-gold.png", GOLD),
]
EXTRA = 8                       # pixels of the 256 picture the border grows by
# -------------------------------------------------------------------------

RED = np.array([255, 0, 0], float)


def shifted(mask_or_values, dy, dx):
    """An array moved by (dy, dx), what comes in from outside zero."""
    out = np.zeros_like(mask_or_values)
    h, w = mask_or_values.shape[:2]
    ys, yd = slice(max(0, -dy), h - max(0, dy)), slice(max(0, dy), h - max(0, -dy))
    xs, xd = slice(max(0, -dx), w - max(0, dx)), slice(max(0, dx), w - max(0, -dx))
    out[yd, xd] = mask_or_values[ys, xs]
    return out


def grown(mask, steps):
    for _ in range(steps):
        mask = mask | shifted(mask, 1, 0) | shifted(mask, -1, 0) | shifted(mask, 0, 1) | shifted(mask, 0, -1)
    return mask


def recoloured_border(rgba, paint):
    """Step 1: the red border in ``paint``, its soft inner edge mixed as it was."""
    rgb, alpha = rgba[..., :3], rgba[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    visible = alpha > 0
    border = visible & (r >= 200) & (g <= 30) & (b <= 15)
    edge = visible & grown(border, 3) & ~border & (r > g + 40) & (r > b + 40)
    # the drawing's own colour, carried out ring by ring from the pixels that are neither
    have = visible & ~border & ~edge
    colour = np.where(have[..., None], rgb, 0.0)
    for _ in range(12):
        total = np.zeros(rgb.shape)
        count = np.zeros(alpha.shape)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    total += shifted(colour * have[..., None], dy, dx)
                    count += shifted(have.astype(float), dy, dx)
        fill = ~have & (count > 0)
        colour[fill] = total[fill] / count[fill, None]
        have |= fill
    out = rgb.copy()
    out[border] = paint
    c = colour[edge]
    d = RED - c
    red_part = np.clip(((rgb[edge] - c) * d).sum(axis=1) / np.maximum((d * d).sum(axis=1), 1), 0, 1)
    out[edge] = red_part[:, None] * np.array(paint, float) + (1 - red_part[:, None]) * c
    return np.dstack([out, alpha]), int(border.sum()), int(edge.sum())


def thicker(rgba, extra, paint):
    """Step 2: the border grown ``extra`` pixels outwards, in ``paint``, on a canvas as much wider."""
    rgba = np.pad(rgba, ((extra, extra), (extra, extra), (0, 0)))
    solid = rgba[..., 3] >= 128
    distance = np.full(solid.shape, np.inf)
    for dy in range(-extra - 1, extra + 2):
        for dx in range(-extra - 1, extra + 2):
            d = math.hypot(dy, dx)
            if d <= extra + 1:
                distance = np.where(shifted(solid, dy, dx), np.minimum(distance, d), distance)
    cover = np.clip(extra + 0.5 - distance, 0, 1) * 255
    new = ~solid & (cover > rgba[..., 3])
    rgba[new, :3] = paint
    rgba[new, 3] = cover[new]
    return rgba


def main():
    icons = PROJECT / "icons"
    for red, written, colour in ICONS:
        rgba = np.asarray(Image.open(icons / red).convert("RGBA")).astype(float)
        rgba, border, edge = recoloured_border(rgba, colour)
        rgba = thicker(rgba, EXTRA, colour)
        Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8)).save(icons / written)
        print(f"{red} -> {written}: {border} border pixels {colour}, {edge} on its edge mixed, "
              f"border {EXTRA} thicker, {rgba.shape[1]} x {rgba.shape[0]}")


if __name__ == "__main__":
    main()
