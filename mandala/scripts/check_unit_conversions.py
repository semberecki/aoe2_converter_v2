r"""Check the results of unit_conversions.py against the game's files and the earlier mods.

For every result: as many frames as the game's file it replaces, and every
frame laid over the earlier mod's frame at the same place (where the earlier
mod has the file) - the median and the largest difference, and how many
frames differ more than LIMIT. The earlier mods were made from older SMX
files, so their pixels are close to the hero's, not equal.

    .venv\Scripts\python.exe scripts\check_unit_conversions.py [names]
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import sld                                             # noqa: E402
from read_frame_lists import box_of, pictures                       # noqa: E402
from unit_conversions import CONVERSIONS, INPUT, OUTPUT, animations  # noqa: E402

LIMIT = 0.002           # the same picture comes out below 0.001 (read_frame_lists.py)


def check(job):
    name, result, game, old = job
    frames = sld.read_frames(result)
    line = f"{name:34s} {Path(result).name:46s} {len(frames):4d} frames"
    wanted = sld.frame_count(game)
    if len(frames) != wanted:
        line += f"  <<< the game's file has {wanted}"
    if old is None:
        return line + "   (no file in the earlier mod)"
    before = sld.read_frames(old)
    count = min(len(frames), len(before)) // 16 * 16       # the directions; not the extra frame
    differences = []
    for start in range(0, count, 16):
        a, b = frames[start:start + 16], before[start:start + 16]
        box = box_of(a + b)
        pa, pb = pictures(a, box), pictures(b, box)
        differences += list(((pa - pb) ** 2).mean(axis=1))
    d = np.array(differences)
    line += f"  vs earlier mod: median {np.median(d):.4f}, max {d.max():.4f}"
    if (d > LIMIT).any():
        line += f", {(d > LIMIT).sum()} frames over {LIMIT}"
    return line


def main(words):
    work = []
    for c in CONVERSIONS:
        if words and not any(w in c.name for w in words):
            continue
        game = animations(INPUT / c.name / "game", c.unit)
        old = animations(INPUT / c.name / "old", c.unit)
        for animation, game_file in game.items():
            result = OUTPUT / c.name / game_file.name
            work.append((c.name, str(result), str(game_file),
                         str(old[animation]) if animation in old else None))
    with ProcessPoolExecutor(min(32, os.cpu_count() or 1)) as pool:
        for line in pool.map(check, work):
            print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
