"""How far the relic's sun and the monk's icon reach in each direction, in the user's movie."""
from pathlib import Path

import numpy as np
from PIL import Image

MOVIE = Path.home() / "intel/aoe2-mods-ai/new_mandala/input_data/4_units_animals/priests/carry_2022/AoE2DE_s_yL8Tb12RUt.gif"
BINS = 36


def reach(mask, cx, cy):
    """Per 10-degree bin (0 = right, counted clockwise as y grows down), the farthest pixel."""
    ys, xs = np.nonzero(mask)
    dx, dy = xs + 0.5 - cx, ys + 0.5 - cy
    r = np.hypot(dx, dy)
    a = (np.degrees(np.arctan2(dy, dx)) % 360 / (360 / BINS)).astype(int)
    out = np.zeros(BINS)
    np.maximum.at(out, a, r)
    return out


def main():
    im = Image.open(MOVIE)
    suns, rims, cores = [], [], []
    for i in range(0, im.n_frames, 3):
        im.seek(i)
        rgb = np.asarray(im.convert("RGB")).astype(int)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        luma = 0.3 * r + 0.59 * g + 0.11 * b
        bright = (luma > 215) & (r > 200) & (g > 190)
        blue = (b > 180) & (r < 90) & (g < 140)
        win = np.zeros_like(bright); win[330:500, 350:510] = True
        core = (luma > 240) & win
        ys, xs = np.nonzero(core)
        cx, cy = xs.mean() + 0.5, ys.mean() + 0.5
        cores.append((cx, cy, len(xs)))
        suns.append(reach(bright & win, cx, cy))
        rwin = np.zeros_like(blue); rwin[300:465, 920:1095] = True
        ys, xs = np.nonzero(blue & rwin)
        # the rim's middle: the middle of its extent left-right and of its top part
        rcx = (xs.min() + xs.max() + 1) / 2
        rims.append((reach(blue & rwin, rcx, 391.0), rcx))
    suns = np.median(np.array(suns), axis=0)
    rim = np.median(np.array([r for r, _ in rims]), axis=0)
    print("relic core middle", np.median([c[0] for c in cores]), np.median([c[1] for c in cores]),
          "core pixels", np.median([c[2] for c in cores]))
    print("deg  relic-sun  icon-rim")
    for k in range(BINS):
        print(f"{k * 10:3d}-{k * 10 + 10:3d}  {suns[k]:6.1f}  {rim[k]:6.1f}")
    def side(arr, lo, hi):
        return np.median([arr[k % BINS] for k in range(lo // 10, hi // 10)])
    for name, arr in (("relic sun", suns), ("icon rim", rim)):
        horiz = np.median([side(arr, 350, 370 + 20), side(arr, 160, 200)])
        up = side(arr, 250, 290)
        print(f"{name}: left/right {side(arr, 160, 200):.1f}/{side(arr, 340, 380):.1f}  up {up:.1f}  "
              f"up/sideways {up / horiz:.3f}")


if __name__ == "__main__":
    main()
