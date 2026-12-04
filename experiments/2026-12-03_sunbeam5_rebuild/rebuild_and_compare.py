"""Proposition 5 (the sunbeam) rebuilt with today's code, against its two earlier builds.

Two builds of output/4_units_animals/priests/relic_icons/5_sunbeam/u_monk_west_carry{idle,walk}A_x2.sld exist:
30 November (on the PC) and 1 December (on super). They differ in a few pixels.
This builds 5 again with today's relic_icon_propositions.py into build/ (not into
output/4_units_animals/priests/relic_icons), then says for each pair which frames differ and where,
and draws the first differing spot of each file, enlarged, in all three.

Runs on super, from the project's environment:
    cd ~/intel/aoe2-mods-ai/new_mandala/mandala
    .venv/bin/python ../experiments/2026-12-03_sunbeam5_rebuild/rebuild_and_compare.py
Needs: input_data/4_units_animals/priests/carry_2022/*.sld, input_data/7_effects/particle_mods/old_mods/[sempire] relic
glow sun light, the PC's build in pc_2026-11-30/ and super's in output/4_units_animals/priests/relic_icons/5_sunbeam.
"""
import hashlib
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
MIRROR = HERE.parents[1]
sys.path.insert(0, str(MIRROR / "mandala"))
sys.path.insert(0, str(MIRROR / "mandala" / "scripts"))
from mandala import sld  # noqa: E402
import relic_icon_propositions as r  # noqa: E402

NAMES = ["u_monk_west_carryidleA_x2.sld", "u_monk_west_carrywalkA_x2.sld"]
VERSIONS = {
    "rebuild today": HERE / "build" / "5_sunbeam",
    "PC 30 Nov": HERE / "pc_2026-11-30",
    "super 1 Dec": MIRROR / "output" / "4_units_animals" / "priests" / "relic_icons" / "5_sunbeam",
}
ZOOM = 6


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def rebuild():
    if all((VERSIONS["rebuild today"] / name).exists() for name in NAMES):
        return
    started = time.perf_counter()
    r.OUTPUT = HERE / "build"
    r.overview = lambda: None
    r.main([p for p in r.PROPOSITIONS if p[0] == 5])
    print(f"rebuilt in {time.perf_counter() - started:.0f} s")


def differences(a, b, each):
    """Frames of two files that differ: [(frame from 1, direction from 0, frame in it from 1,
    pixels, box from the anchor)]."""
    out = []
    for i, (x, y) in enumerate(zip(a, b)):
        if x.anchor != y.anchor or x.image.shape != y.image.shape:
            out.append((i + 1, i // each, i % each + 1, -1, None))
            continue
        d = (x.image != y.image).any(axis=2) | (x.mask != y.mask).any(axis=2)
        if d.any():
            rows, cols = np.nonzero(d)
            ax, ay = x.anchor
            out.append((i + 1, i // each, i % each + 1, int(d.sum()),
                        (int(cols.min()) - ax, int(rows.min()) - ay, int(cols.max()) - ax, int(rows.max()) - ay)))
    return out


def spot(frames, index, box, margin=10):
    """The spot ``box`` (from the anchor) of frame ``index`` of every version, enlarged, side by side."""
    left, top, right, bottom = box[0] - margin, box[1] - margin, box[2] + margin + 1, box[3] + margin + 1
    pieces = []
    for label, fs in frames.items():
        f = fs[index]
        ax, ay = f.anchor
        crop = np.full((bottom - top, right - left, 3), 255, np.uint8)
        ys, xs = slice(max(0, ay + top), min(f.image.shape[0], ay + bottom)), slice(max(0, ax + left), min(f.image.shape[1], ax + right))
        crop[ys.start - (ay + top):ys.stop - (ay + top), xs.start - (ax + left):xs.stop - (ax + left)] = f.image[ys, xs]
        big = Image.fromarray(crop).resize((crop.shape[1] * ZOOM, crop.shape[0] * ZOOM), Image.NEAREST)
        canvas = Image.new("RGB", (big.width, big.height + 18), (255, 255, 255))
        canvas.paste(big, (0, 18))
        ImageDraw.Draw(canvas).text((4, 3), label, fill=(0, 0, 0))
        pieces.append(canvas)
    sheet = Image.new("RGB", (sum(p.width for p in pieces) + 8 * (len(pieces) - 1), pieces[0].height), (255, 255, 255))
    x = 0
    for p in pieces:
        sheet.paste(p, (x, 0))
        x += p.width + 8
    return sheet


def main():
    rebuild()
    labels = list(VERSIONS)
    for name in NAMES:
        print(f"\n== {name}")
        for label in labels:
            print(f"  {label:14} {md5(VERSIONS[label] / name)}")
        frames = {label: sld.slx_frames(VERSIONS[label] / name) for label in labels}
        each = len(frames[labels[0]]) // 16
        first_spot = None
        for i, a in enumerate(labels):
            for b in labels[i + 1:]:
                diff = differences(frames[a], frames[b], each)
                print(f"  {a} vs {b}: {len(diff)} of {len(frames[a])} frames differ"
                      + (f", {sum(d[3] for d in diff)} pixels" if diff else " - identical pictures"))
                for frame, direction, within, pixels, box in diff[:20]:
                    print(f"     frame {frame} (direction {direction}, its frame {within} of {each}): "
                          f"{pixels} px, box from anchor {box}")
                if diff and first_spot is None and diff[0][4] is not None:
                    first_spot = diff[0]
        if first_spot:
            frame, direction, within, pixels, box = first_spot
            out = HERE / f"spot_{name[:-4]}_frame{frame}.png"
            spot(frames, frame - 1, box).save(out)
            print(f"  picture: {out.name}")


if __name__ == "__main__":
    main()
