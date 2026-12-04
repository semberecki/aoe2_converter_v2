r"""A page that plays two versions of a unit's animations side by side, e.g. an
earlier mod's SLD files against the ones made now.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\animation_compare.py
    .venv\Scripts\python.exe scripts\animation_compare.py --only walk attack

Every SLD file that OLD and NEW both have and whose name holds one of ONLY is
shown. Written to OUTPUT:

    index.html                  open it in a browser: the two versions play side by side,
                                one direction or all 16, at any speed, frame by frame
    data.js                     what the page shows, besides the pictures
    strips/<file>/<side>_<direction>.webp
                                the frames of one direction, side by side (lossless),
                                as the game shows them to the blue player, with their shadow

For every frame the page tells how much the two versions' pictures differ
(as scripts/read_frame_lists.py measures it: up to about 0.001 is the same
picture drawn from other files, 0.01 and more another picture), and which of
the hero's frames each version shows: the old one as read off by
read_frame_lists.py (OUTPUT/frame_lists.json of unit_conversions.py), the new
one as the table of unit_conversions.py has it.
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import sld                                             # noqa: E402
from read_frame_lists import DIRECTIONS, pictures                   # noqa: E402
import unit_conversions                                             # noqa: E402

# ---------------------------------------------------------------- settings
BASE = PROJECT.parent / "output" / "4_units_animals" / "units_as_heroes" / "cav_compare"
OLD = BASE / "cav-old"
NEW = BASE / "cav-new"
OUTPUT = BASE / "idle_compare"
ONLY = ["idle"]
FRAME_LISTS = unit_conversions.OUTPUT / "frame_lists.json"
SHADOW = 0.6            # how dark a full shadow is (as in animal_previews.py)
MARGIN = 4
WORKERS = 8
# -------------------------------------------------------------------------


def rendered(frame, convert):
    """(h, w, 4) uint8: the frame for the blue player, its shadow half see-through black."""
    h, w = frame.alpha.shape
    out = np.zeros((h, w, 4), np.uint8)
    if frame.shadow is not None:
        out[..., 3] = np.rint(frame.shadow.astype(np.float32) * SHADOW).astype(np.uint8)
    rgb = frame.rgb.copy()
    if frame.player is not None:
        tinted = frame.alpha & (frame.player > 0)
        rgb[tinted] = convert.tint_blue(frame.rgb[tinted], frame.player[tinted])
    out[frame.alpha, :3] = rgb[frame.alpha]
    out[frame.alpha, 3] = 255
    return out


def on_canvas(frame, picture, box):
    left, top, right, bottom = box
    cell = np.zeros((bottom - top, right - left, 4), np.uint8)
    y, x = -frame.anchor_y - top, -frame.anchor_x - left
    h, w = picture.shape[:2]
    cell[y:y + h, x:x + w] = picture
    return cell


def new_frames(name, per):
    """For a file of NEW: the hero's animation and frames (from 1) of every direction, or None."""
    for conversion in unit_conversions.CONVERSIONS:
        prefix = conversion.unit + "_"
        if not name.startswith(prefix):
            continue
        animation = name[len(prefix):].rsplit("_", 1)[0]
        if "_" in animation or animation not in conversion.frames:
            continue
        hero, pattern = conversion.frames[animation]
        lists = (pattern if pattern and not isinstance(pattern[0], int)
                 else [pattern] * DIRECTIONS)
        if any(len(frames) != per for frames in lists):
            return None
        return {"conversion": conversion.name, "hero": conversion.hero,
                "lists": [[hero, list(frames)] for frames in lists]}
    return None


def old_frames(name, frame_lists):
    """For a file of OLD: what read_frame_lists.py found its frames to be, or None."""
    for key, found in frame_lists.items():
        if found["file"] == name + ".sld":
            return {"key": key, "directions": found["directions"],
                    "hero_per_direction": found["hero_per_direction"]}
    return None


def one_file(job):
    name, old_path, new_path, out_dir = job
    sld._smxconv()
    from smxconv import convert
    started = time.time()
    old, new = sld.read_frames(old_path), sld.read_frames(new_path)
    per = len(old) // DIRECTIONS
    if len(new) // DIRECTIONS != per:
        raise ValueError(f"{name}: {len(old)} frames old, {len(new)} new")
    directions = []
    for direction in range(DIRECTIONS):
        sides = {"old": old[direction * per:(direction + 1) * per],
                 "new": new[direction * per:(direction + 1) * per]}
        everything = sides["old"] + sides["new"]
        box = (min(-f.anchor_x for f in everything) - MARGIN,
               min(-f.anchor_y for f in everything) - MARGIN,
               max(f.alpha.shape[1] - f.anchor_x for f in everything) + MARGIN,
               max(f.alpha.shape[0] - f.anchor_y for f in everything) + MARGIN)
        for side, frames in sides.items():
            cells = [on_canvas(f, rendered(f, convert), box) for f in frames]
            target = out_dir / "strips" / name / f"{side}_{direction:02d}.webp"
            target.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.hstack(cells), "RGBA").save(target, lossless=True, method=4)
        a, b = pictures(sides["old"], box), pictures(sides["new"], box)
        distance = ((a - b) ** 2).mean(axis=1)
        directions.append({"box": [box[0], box[1], box[2] - box[0], box[3] - box[1]],
                           "distance": [round(float(x), 5) for x in distance]})
    return {"name": name, "frames": len(old), "per": per, "directions": directions,
            "seconds": round(time.time() - started, 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--old", type=Path, default=OLD)
    parser.add_argument("--new", type=Path, default=NEW)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    parser.add_argument("--only", nargs="*", default=ONLY,
                        help="parts of file names to show (all files without it)")
    parser.add_argument("--workers", type=int, default=WORKERS)
    args = parser.parse_args()

    names = sorted(p.stem for p in args.old.glob("*.sld")
                   if (args.new / p.name).is_file()
                   and (not args.only or any(part in p.stem for part in args.only)))
    if not names:
        sys.exit(f"no SLD files in both {args.old} and {args.new}")
    frame_lists = json.loads(FRAME_LISTS.read_text()) if FRAME_LISTS.is_file() else {}
    args.out.mkdir(parents=True, exist_ok=True)
    jobs = [(n, args.old / f"{n}.sld", args.new / f"{n}.sld", args.out) for n in names]
    files = []
    with ProcessPoolExecutor(min(args.workers, len(jobs))) as pool:
        for result in pool.map(one_file, jobs):
            result["old_frames"] = old_frames(result["name"], frame_lists)
            result["new_frames"] = new_frames(result["name"], result["per"])
            files.append(result)
            print(f"{result['name']}: {result['frames']} frames, {result['seconds']} s")
    data = {"old": args.old.name, "new": args.new.name, "files": files}
    (args.out / "data.js").write_text("const DATA = " + json.dumps(data) + ";\n")
    page = Path(__file__).resolve().parent / "animation_compare.html"
    if page.is_file():
        (args.out / "index.html").write_text(page.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"written to {args.out}")


if __name__ == "__main__":
    main()
