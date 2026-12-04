"""Checks of the review agent's relic icons 10-12 against 6 and the input, from the SLDs."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala"))
from mandala import sld  # noqa: E402

OUT = ROOT / "output/4_units_animals/priests/relic_icons"
INPUT = ROOT / "input_data/4_units_animals/priests/carry_2022"
CENTRE = 190
FOLDERS = ["6_sunbeam-slow", "7_sunbeam-slow-walking-still", "10_relic-sunbeam",
           "11_relic-player-sunbeam", "12_wide-player-sunbeam"]


def window(frame, layer, width, height, top, left):
    """A part of a frame's layer around its anchor (x from -left, y from -top), zero outside."""
    data = getattr(frame, layer)
    data = np.zeros(np.asarray(frame.alpha).shape, np.uint8) if data is None else np.asarray(data)
    if data.ndim == 2:
        data = data[..., np.newaxis]
    if layer == "rgb":
        data = data * np.asarray(frame.alpha, bool)[..., np.newaxis]
    x0, y0 = frame.anchor_x - left, frame.anchor_y - top
    out = np.zeros((height, width, data.shape[2]), np.float32)
    ys, xs = max(0, y0), max(0, x0)
    part = data[ys:y0 + height, xs:x0 + width]
    out[ys - y0:ys - y0 + part.shape[0], xs - x0:xs - x0 + part.shape[1]] = part
    return out


BIG = (520, 700, 520, 260)      # width, height, top above anchor, left of anchor: the whole unit


def whole(frame, layer):
    return window(frame, layer, *BIG)


def main():
    frames = {}
    for kind in ("idle", "walk"):
        name = f"u_monk_west_carry{kind}A_x2.sld"
        source = sld.read_frames(INPUT / name)
        print(f"input {kind}: {len(source)} frames")
        for folder in FOLDERS:
            got = sld.read_frames(OUT / folder / name)
            frames[folder, kind] = got
            # outside the icon's box (x within 130 of the anchor, from 340 above it down to
            # 10 above it) every layer must be as in the input
            bad = 0
            for a, b in zip(source[::40], got[::40]):
                mask = np.ones((BIG[1], BIG[0]), bool)
                mask[BIG[2] - 340:BIG[2] - 10, BIG[3] - 130:BIG[3] + 130] = False
                for layer in ("alpha", "rgb", "player"):
                    diff = np.abs(whole(a, layer) - whole(b, layer)).max(2) > 0
                    bad += int((diff & mask).sum())
            # player layer in the icon area: pixels and their strengths, first frame of dir 2
            each = len(got) // 16
            f = got[2 * each]
            player = window(f, "player", 260, 300, 330, 130)[..., 0]
            alpha = window(f, "alpha", 260, 300, 330, 130)[..., 0] > 0
            sun_ring = np.zeros_like(alpha)
            yy, xx = np.mgrid[:300, :260]
            r = np.hypot(xx - 130, yy - (330 - CENTRE))
            sun_ring = (r > 30) & (r < 52)
            below = (yy > 330 - CENTRE + 45) & (yy < 330 - 15)
            pl = alpha & (player > 0)
            strengths = player[pl & below]
            print(f"  {folder} {kind}: {len(got)} frames, {each}/direction; differing pixels outside "
                  f"the icon box (every 40th frame): {bad}; player pixels in the sun ring {int((pl & sun_ring).sum())}, "
                  f"below the sun {int((pl & below).sum())}"
                  + (f" (strength {strengths.min():.0f}-{strengths.max():.0f}, median {np.median(strengths):.0f})"
                     if strengths.size else ""))

    # what shows at the game's usual zoom: half size, 2x2 averaged; 10 against 11 and 12,
    # first walking frame of 8 directions, in the icon's area
    def half(img):
        h, w = img.shape[0] // 2 * 2, img.shape[1] // 2 * 2
        img = img[:h, :w]
        return img.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))

    print("\nat game zoom (half size), first walk frame, icon area 260 x 300: pixels differing by >= 32")
    for other in FOLDERS[3:] + FOLDERS[:1]:
        counts = []
        for d in range(0, 16, 2):
            a = frames["10_relic-sunbeam", "walk"]
            b = frames[other, "walk"]
            each = len(a) // 16
            fa, fb = a[d * each], b[d * each]
            ra = half(window(fa, "rgb", 260, 300, 330, 130))
            rb = half(window(fb, "rgb", 260, 300, 330, 130))
            counts.append(int((np.abs(ra - rb).max(2) >= 32).sum()))
        print(f"  10 vs {other}: {min(counts)}-{max(counts)}")


if __name__ == "__main__":
    main()
