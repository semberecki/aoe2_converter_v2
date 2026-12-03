"""What makes the mod's sun wobble, and how much steadier variants are. Runs on super."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala/scripts"))
sys.path.insert(0, str(ROOT / "mandala"))
import relic_icon_propositions as r  # noqa: E402

N = 60                       # pictures a round, as the 60-frame carriers
STEP = 45 / N                # degrees the sun turns from picture to picture (2 rays a round)


def core_middle(frame):
    """Where a mod frame's bright core is (its pixels' mean), in the frame."""
    a = np.asarray(frame).astype(np.float32)
    luma = a[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
    ys, xs = np.nonzero((luma > 240) & (a[..., 3] > 250))
    return xs.mean() + 0.5, ys.mean() + 0.5


def shifted(frame, dx, dy):
    """A frame moved by (dx, dy) pixels, smoothly."""
    return frame.convert("RGBa").transform(frame.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy),
                                           Image.BICUBIC).convert("RGBA")


def blend(frames, weights):
    """Frames laid over each other as light mixes, each with its weight."""
    acc = None
    total = sum(weights)
    for f, w in zip(frames, weights):
        a = np.asarray(f.convert("RGBa")).astype(np.float32) * (w / total)
        acc = a if acc is None else acc + a
    return Image.fromarray(np.clip(acc + 0.5, 0, 255).astype(np.uint8), "RGBa").convert("RGBA")


def make(frames, position, steady=False, smooth=0):
    """The mod frame at ``position`` (counted in its frames, may fall between two), optionally each
    moved so its core is where the cores are on average, and averaged over +-``smooth`` frames."""
    count = len(frames)
    first = math.floor(position)
    part = position - first
    pieces, weights = [], []
    for k in range(-smooth, smooth + 2):
        w = max(0.0, 1 - abs(k - part) / (smooth + 1))
        if w > 0:
            pieces.append(frames[(first + k) % count])
            weights.append(w)
    return blend(pieces, weights) if len(pieces) > 1 else pieces[0]


def pictures(variant, frames):
    out = []
    for step in range(N):
        if variant["exact"]:
            position = step * len(frames) / N
        else:
            position = step * len(frames) // N
        frame = make(frames, position, smooth=variant["smooth"])
        rgb, opacity = r.placed(frame)
        out.append(r.picture(rgb, opacity, r.glow_and_beam(opacity, beam=False), rim=r.RIM))
    return out


def turned(mask, degrees):
    """A mask turned about the middle of the 120 x 120 cut-out (the canvas middle)."""
    image = Image.fromarray(mask.astype(np.uint8) * 255)
    return np.asarray(image.rotate(degrees, resample=Image.BILINEAR, center=(60, 60))) > 127


def measure(pics):
    """Centre jitter, how evenly it turns, and how much of its outline changes beyond turning."""
    suns = [p.front & ~p.player for p in pics]
    rims = [p.front & p.player for p in pics]
    cent = np.array([[xs.mean(), ys.mean()] for ys, xs in (np.nonzero(s) for s in suns)])
    jitter = np.hypot(*(cent - cent.mean(0)).T)
    wob_sun, wob_rim, counts = [], [], []
    sub = (slice(140, 260), slice(60, 180))      # around the canvas middle (120, 200)
    # which way it turns: the way that explains more of the change over a few pictures
    trial = [sum(int((turned(suns[i][sub], sign * STEP) ^ suns[i + 1][sub]).sum()) for i in range(0, 50, 5))
             for sign in (1, -1)]
    sign = 1 if trial[0] <= trial[1] else -1
    for i in range(N):
        j = (i + 1) % N
        a = turned(suns[i][sub], sign * STEP)
        b = suns[j][sub]
        wob_sun.append(int((a ^ b).sum()))
        ra = turned(rims[i][sub], sign * STEP)
        wob_rim.append(int((ra ^ rims[j][sub]).sum()))
        counts.append(int(suns[i].sum()))
    return (f"centre moves {jitter.max():.2f} px at most; sun {np.mean(counts):.0f} px; "
            f"beyond turning, per picture: sun {np.mean(wob_sun):.0f} px (most {max(wob_sun)}), "
            f"rim {np.mean(wob_rim):.0f} px (most {max(wob_rim)}); restart: sun {wob_sun[-1]}, rim {wob_rim[-1]}")


def main():
    frames = r.official_frames()
    mids = np.array([core_middle(f) for f in frames])
    print(f"the official frames' cores: x {mids[:, 0].min():.2f}-{mids[:, 0].max():.2f}, "
          f"y {mids[:, 1].min():.2f}-{mids[:, 1].max():.2f}")
    mean = mids.mean(0)
    steady = [shifted(f, mean[0] - x, mean[1] - y) for f, (x, y) in zip(frames, mids)]
    variants = [
        ("now (nearest frame)", frames, dict(exact=False, smooth=0)),
        ("exact positions", frames, dict(exact=True, smooth=0)),
        ("exact, smoothed +-4", frames, dict(exact=True, smooth=4)),
        ("exact, smoothed +-8", frames, dict(exact=True, smooth=8)),
    ]
    for label, source, variant in variants:
        print(f"{label}: {measure(pictures(variant, source))}")
    still = rigid(frames)
    out = []
    for step in range(N):
        rgb, opacity = r.placed(still(45 * step / N))
        out.append(r.picture(rgb, opacity, r.glow_and_beam(opacity, beam=False), rim=r.RIM))
    print(f"one sun turning, no shimmer: {measure(out)}")


def turned_frame(frame, degrees):
    """A mod frame turned about the sun's middle (counter-clockwise for positive degrees)."""
    return frame.convert("RGBa").rotate(degrees, resample=Image.BICUBIC,
                                        center=r.SUN_MIDDLE).convert("RGBA")


def rigid(frames):
    """The mod's sun without its shimmer: every frame turned back by as much as the sun has
    turned by then (2 rays in the loop), averaged, then averaged over its eight 2-ray turns so
    that turning it by 2 rays brings it back exactly; -> picture(degrees) turned forward."""
    count = len(frames)
    best = None
    for sign in (1, -1):
        back = [turned_frame(f, -sign * 45 * k / count) for k, f in enumerate(frames[::6])]
        k6 = list(range(0, count, 6))
        back = [turned_frame(f, -sign * 45 * k / count) for k, f in zip(k6, frames[::6])]
        stack = np.array([np.asarray(b.convert("RGBa"), np.float32) for b in back])
        spread = stack.std(0).mean()
        if best is None or spread < best[0]:
            best = (spread, sign)
    sign = best[1]
    print(f"the mod's sun turns {'counter-clockwise' if sign > 0 else 'clockwise'} in the picture "
          f"(spread {best[0]:.2f})")
    mean = blend([turned_frame(f, -sign * 45 * k / count) for k, f in enumerate(frames)], [1] * count)
    symmetric = blend([turned_frame(mean, 45 * j) for j in range(8)], [1] * 8)
    return lambda degrees: turned_frame(symmetric, sign * degrees)


if __name__ == "__main__":
    main()
