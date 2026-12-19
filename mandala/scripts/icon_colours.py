r"""Icons in other colours: the small hunt's deer and the unlurable hunt's chicken with a thick
dark-green border instead of red, the herd's sheep and cow with a thick gold one; the
javelina's brown brighter.

    .venv\Scripts\python.exe scripts\icon_colours.py

From the icons in icons/ to the new ones (ICONS and BRIGHTER below), which unit_icons.py
draws.

The javelina (BRIGHTER): its brown - the pixels whose red is 50 to 170, more than their green
and more than their blue by 15, their green no less than their blue less 12 - made brighter,
its value (of hue, saturation and value) times FACTOR, its hue and saturation kept. The
near-black lines, the cream collar and the red border are not brown and stay.

The borders (ICONS), two steps on every picture:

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
import colorsys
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
    # brighter deer, propositions (the user's brighter-icons.zip, 2026-12-19): golden and cream
    ("small-hunt-deer-gold.png", "small-hunt-deer-gold-green.png", DARK_GREEN),
    ("small-hunt-deer-cream.png", "small-hunt-deer-cream-green.png", DARK_GREEN),
    ("unlurable-hunt-chicken.png", "unlurable-hunt-chicken-green.png", DARK_GREEN),
    ("herdables-sheep-white.png", "herdables-sheep-gold.png", GOLD),
    ("herdables-cow.png", "herdables-cow-gold.png", GOLD),
]
EXTRA = 8                       # pixels of the 256 picture the border grows by
BRIGHTER = [                    # (icon, the one written, its brown's value times this)
    # 1.2 to 1.8 were tried (output/05_animals/review/javelina-brighter)
    ("medium-hunt-javelina-outline.png", "medium-hunt-javelina-brighter.png", 1.5),
]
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


def brighter_brown(rgba, factor):
    """The brown of a picture brighter: its value times ``factor``, hue and saturation kept."""
    rgb = rgba[..., :3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    brown = (rgba[..., 3] > 0) & (r >= 50) & (r <= 170) & (r > g) & (g + 12 >= b) & (r - b > 15)
    out = rgba.copy()
    out[brown, :3] = [np.array(colorsys.hsv_to_rgb(h, s, min(1.0, v * factor))) * 255
                      for h, s, v in (colorsys.rgb_to_hsv(*(pixel / 255)) for pixel in rgb[brown])]
    return out, int(brown.sum())


def main():
    icons = PROJECT / "icons"
    for source, written, factor in BRIGHTER:
        rgba = np.asarray(Image.open(icons / source).convert("RGBA")).astype(float)
        rgba, count = brighter_brown(rgba, factor)
        Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8)).save(icons / written)
        print(f"{source} -> {written}: {count} brown pixels, their value times {factor}")
    for red, written, colour in ICONS:
        rgba = np.asarray(Image.open(icons / red).convert("RGBA")).astype(float)
        rgba, border, edge = recoloured_border(rgba, colour)
        rgba = thicker(rgba, EXTRA, colour)
        Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8)).save(icons / written)
        print(f"{red} -> {written}: {border} border pixels {colour}, {edge} on its edge mixed, "
              f"border {EXTRA} thicker, {rgba.shape[1]} x {rgba.shape[0]}")


if __name__ == "__main__":
    main()
