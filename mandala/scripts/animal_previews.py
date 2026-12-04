r"""Preview pictures of animals: one PNG each, the animal seen from eight directions.

Run it with the project's Python, from any folder, after unit_icons.py:

    .venv\Scripts\python.exe scripts\animal_previews.py

Written to OUTPUT:

    with_icons/<group>/<animal>.png   every animal that unit_icons.py gives an icon, from
                                      the SLD file it wrote - what goes into the game
    with_icons/<group>/<icon file>    the icon that was used, as it is
    hunt/<animal>.png                 the animals that have no icon yet, from the game's
    herd/<animal>.png                 SLD files: those that are hunted, those that are
    predators/<animal>.png            herded, and the predators

Every picture shows the animal standing (its idle animation; walking if it has
none) on grass, the first frame of every second of its 16 directions. The
white cross is the anchor.
"""
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from mandala import sld

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unit_icons  # noqa: E402 - the groups, their icons and where their results are

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "4_units_animals" / "animals" / "game"      # the game's .sld files
WITH_ICONS = unit_icons.OUTPUT / unit_icons.FOLDERS["animals"][1]     # what unit_icons.py wrote
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "animals" / "animal_previews"

# the animals without an icon: (folder in OUTPUT, the start of their files' names)
GROUPS = [("hunt", "a_hunt_"), ("herd", "a_herd_"), ("herd", "a_pasture_"),
          ("predators", "a_pred_"), ("predators", "a_monkeyboy")]
ANIMATIONS = ("idle", "walk", "run")    # the first of these an animal has is shown

DIRECTIONS = 8          # how many of the 16 directions are shown
GRASS = (92, 122, 60)
MARGIN = 6
WORKERS = 16
# -------------------------------------------------------------------------

STANDING = re.compile(r"(\w+?)_(idle|walk|run)([A-Z]?)_x2")


def on_grass(frame):
    """A frame as the game shows it to the blue player: the shadow on the grass, the picture over it."""
    sld._smxconv()
    from smxconv import convert
    rgb = frame.rgb.copy()
    if frame.player is not None:
        tinted = frame.alpha & (frame.player > 0)
        rgb[tinted] = convert.tint_blue(frame.rgb[tinted], frame.player[tinted])
    out = np.broadcast_to(np.array(GRASS, np.float32), rgb.shape).copy()
    if frame.shadow is not None:
        out *= (1 - frame.shadow.astype(np.float32) / 255 * 0.6)[..., np.newaxis]
    out[frame.alpha] = rgb[frame.alpha]
    return out.astype(np.uint8)


def chosen(count):
    """Which frames of an animation of ``count`` frames are shown: one for each direction."""
    if count < 16:
        return sorted(set(np.linspace(0, count - 1, DIRECTIONS).astype(int).tolist()))
    each = count // 16
    return [direction * (16 // DIRECTIONS) * each for direction in range(DIRECTIONS)]


def sheet(job):
    """Lay the chosen frames of an SLD side by side, their anchors on one line, and write the picture."""
    path, target = job
    frames = sld.read_frames(path)
    frames = [frames[index] for index in chosen(len(frames))]
    up = max(frame.anchor_y for frame in frames) + MARGIN
    down = max(frame.height - frame.anchor_y for frame in frames) + MARGIN
    side = max(max(frame.anchor_x, frame.width - frame.anchor_x) for frame in frames) + MARGIN
    cells = []
    for frame in frames:
        cell = np.broadcast_to(np.array(GRASS, np.uint8), (up + down, 2 * side, 3)).copy()
        top, left = up - frame.anchor_y, side - frame.anchor_x
        cell[top:top + frame.height, left:left + frame.width] = on_grass(frame)
        cell[up, side - 3:side + 4] = 255
        cell[up - 3:up + 4, side] = 255
        cells.append(cell)
    result = Image.fromarray(np.hstack(cells))
    ImageDraw.Draw(result).text((4, 2), path.stem, fill=(255, 255, 255))
    target.parent.mkdir(parents=True, exist_ok=True)
    result.save(target)
    return target


def standing(paths):
    """{animal: the .sld file to show} - its idle animation, else walk, else run."""
    best = {}
    for path in paths:
        found = STANDING.fullmatch(path.stem)
        if not found:
            continue
        rank = (ANIMATIONS.index(found.group(2)), found.group(3))
        if found.group(1) not in best or rank < best[found.group(1)][0]:
            best[found.group(1)] = (rank, path)
    return {name: path for name, (_, path) in best.items()}


def main():
    jobs, with_icon = [], set()
    for group in unit_icons.GROUPS:
        if group.folder != "animals" or group.icon is None:
            continue
        shown = standing(unit_icons.sources(group.folder, group.pattern))
        for animal, source in shown.items():
            result = WITH_ICONS / source.name
            if result.is_file():
                jobs.append((result, OUTPUT / "with_icons" / group.name / f"{animal}.png"))
                with_icon.add(animal)
        if shown:
            picture = Path(group.icon.picture)
            (OUTPUT / "with_icons" / group.name).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(picture, OUTPUT / "with_icons" / group.name / picture.name)
    for folder, start in GROUPS:
        shown = standing(SOURCE.glob(f"{start}*.sld"))
        jobs += [(path, OUTPUT / folder / f"{animal}.png") for animal, path in sorted(shown.items())
                 if animal not in with_icon]
    with ProcessPoolExecutor(WORKERS) as pool:
        for target in pool.map(sheet, jobs):
            print(target)
    print(f"{len(jobs)} pictures, {len(with_icon)} of animals with an icon")


if __name__ == "__main__":
    main()
