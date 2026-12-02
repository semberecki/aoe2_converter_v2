r"""The small hunt's deer and the unlurable hunt's chicken with a thick dark-green border instead of red.

    .venv\Scripts\python.exe scripts\green_icon_borders.py

From the red-bordered icons in icons/ to their green-bordered ones (ICONS below), which
unit_icons.py draws. Two steps on every picture:

1. **Green instead of red.** The border is the near-pure red around the drawing (red at least
   200, green at most 30, blue at most 15) - the chicken's comb (224, 16, 32) and its darker
   reds are not, and stay red. Where the border's soft inner edge mixes its red with the
   drawing's own colour, each pixel is split into the two (the drawing's colour carried out
   from the nearest pixel that is not border) and only the red part becomes GREEN.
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
ICONS = {                       # red-bordered icon -> the green-bordered one written
    PROJECT / "icons" / "small-hunt-deer-outline.png": PROJECT / "icons" / "small-hunt-deer-green.png",
    PROJECT / "icons" / "unlurable-hunt-chicken.png": PROJECT / "icons" / "unlurable-hunt-chicken-green.png",
}
GREEN = (0, 110, 30)            # dark green: (40, 220, 40) bright and (0, 170, 40) medium were tried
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


def green_border(rgba, green):
    """Step 1: the red border green, its soft inner edge mixed as it was."""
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
    out[border] = green
    c = colour[edge]
    d = RED - c
    red_part = np.clip(((rgb[edge] - c) * d).sum(axis=1) / np.maximum((d * d).sum(axis=1), 1), 0, 1)
    out[edge] = red_part[:, None] * np.array(green, float) + (1 - red_part[:, None]) * c
    return np.dstack([out, alpha]), int(border.sum()), int(edge.sum())


def thicker(rgba, extra, green):
    """Step 2: the border grown ``extra`` pixels outwards, on a canvas as much wider."""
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
    rgba[new, :3] = green
    rgba[new, 3] = cover[new]
    return rgba


def main():
    for red, green in ICONS.items():
        rgba = np.asarray(Image.open(red).convert("RGBA")).astype(float)
        rgba, border, edge = green_border(rgba, GREEN)
        rgba = thicker(rgba, EXTRA, GREEN)
        Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8)).save(green)
        print(f"{red.name} -> {green.name}: {border} border pixels green, {edge} on its edge mixed, "
              f"border {EXTRA} thicker, {rgba.shape[1]} x {rgba.shape[0]}")


if __name__ == "__main__":
    main()
