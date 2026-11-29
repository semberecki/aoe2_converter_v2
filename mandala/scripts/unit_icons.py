r"""Icons above units: the game's SLD files -> SLD files with an icon on every frame.

Monks get folded hands, monks who carry a relic a sun; the boar, the rhino and
the elephant a picture of themselves; the other animals one icon for each kind:
a deer above small hunt, a sheep above the herdables, a golden fox head above
the foxes (they give gold), a warning sign above the predators.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\unit_icons.py                  every group
    .venv\Scripts\python.exe scripts\unit_icons.py herdables foxes  only these

or open it in the editor and press Run. Put a # in front of the groups you do
not want. Every group has a name, a folder of the game's SLD files, the files
in it that get an icon, and the icon.

For every group this is written to OUTPUT/<group's folder>:

    <name>.sld      the file for the game
    <name>/         the frames with the icon, as an SLX project
    org/<name>/     the frames as they came out of the game's SLD, as an SLX project

An icon is a PNG file, see-through around the icon. Pure blue (0,0,255) in it
- the sleeves of the folded hands, the rim of the sun - becomes the player's
colour.

Where an icon goes:

* ``Icon(picture, width, top)`` - its top edge ``top`` pixels above the anchor,
  the same for every animal of the group (the monks, boar, rhino, elephant:
  the old tool's places);
* ``Above(picture, width)`` - just above the animal: its lowest pixel GAP
  pixels above the height the animal stands to. That height is measured on its
  idle, walk and run animations - in nine frames of ten the animal is no
  taller - so a deer's icon is higher than a fox's, and the icon is in the
  same place in all of an animal's animations.
"""
import math
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np

from mandala import Icon, run, sld, workers

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data"
OUTPUT = PROJECT.parent / "output"
ICONS = PROJECT / "icons"


@dataclass(frozen=True)
class Above:
    """An icon placed just above each animal (see the notes at the top)."""
    picture: Path
    width: Optional[int] = None


GAP = 16                # pixels between an Above icon and the animal below it

# An icon: its file, how many pixels wide it is drawn (the height follows;
# None = as large as it is in the file) and, for Icon, how many pixels above
# the unit's anchor its top edge is. HANDS to ELEPHANT: sizes and places of the
# old tool. The others are 256 x 256 pictures drawn at 72 x 72, all at the same
# scale, so the icons keep the sizes they have against each other.
HANDS = Icon(ICONS / "folded-hands.256x247_blue.png", width=62, top=182)                # 62 x 60
SUN = Icon(ICONS / "0001_no_alpha3_cropped_borderize_alpha255.png", width=None, top=250)    # 120 x 120
BOAR = Icon(ICONS / "5896_floink_contour2_0.png", width=84, top=182)                    # 84 x 84
RHINO = Icon(ICONS / "rhinoceros.256x168_contour1.png", width=76, top=182)              # 76 x 50
ELEPHANT = Icon(ICONS / "elephant.256x178_contour1.png", width=80, top=182)             # 80 x 56
BOAR_ABOVE = Above(ICONS / "5896_floink_contour2_0.png", width=84)                      # 84 x 84
DEER = Above(ICONS / "small-hunt-deer.png", width=72)                                   # 52 x 69 drawn
JAVELINA = Above(ICONS / "medium-hunt-javelina.png", width=72)                          # 69 x 42
SHEEP = Above(ICONS / "herdables-sheep.png", width=72)                                  # 69 x 45
FOX = Above(ICONS / "gold-hunt-fox-golden.png", width=72)       # 51 x 48; gold-hunt-fox.png: orange
WARNING = Above(ICONS / "predators-warning.png", width=72)                              # 70 x 61

MOVING = r"_(idle|attack|run|walk)[A-Z]?_x2"     # the animations that get an icon: not dying, dead

GROUPS = [
    # (name, folder in SOURCE and in OUTPUT, which of its .sld files, the icon)
    # monks, priests, the priestess and the warrior priest without a relic ...
    ("monks", "priests", r"u_\w+_(idle|attack|walk|task)[AB]?_x2", HANDS),
    # ... and with one
    ("relics", "priests", r"u_\w+_carry(idle|walk)[AB]?_x2", SUN),
    # big hunt
    ("boar", "animals", r"a_hunt_boar_(idle|attack|run|walk)[AB]_x2", BOAR),
    ("rhino", "animals", r"a_hunt_rhino_(idle|attack|run|walk)[AB]_x2", RHINO),
    ("elephant", "animals", r"a_hunt_elephant_(idle|attack|run|walk)[AB]_x2", ELEPHANT),
    ("javelina", "animals", r"a_hunt_javelina" + MOVING, JAVELINA),
    ("tapir-walrus", "animals", r"a_hunt_(tapir|walrus)" + MOVING, BOAR_ABOVE),
    # small hunt; the argali is hunted, although its files are named "herd"
    ("small-hunt", "animals",
     r"a_(hunt_(deer|zebra|ostrich|ibex|gazelle|mouflon|guanaco|rhea|seal)|herd_argali)" + MOVING,
     DEER),
    # the foxes, which give gold
    ("foxes", "animals", r"a_hunt_fox_(red|arctic)" + MOVING, FOX),
    # herdables, all but the chickens
    ("herdables", "animals",
     r"a_herd_(sheep|goat|llama|llama_white|turkey|pig|goose|capybara|cow_\w+|buffalo)" + MOVING,
     SHEEP),
    # predators, and the campaign's monkey boy, who attacks as they do (the
    # snake's animations under water get none)
    ("predators", "animals", r"a_(pred_\w+|monkeyboy)" + MOVING, WARNING),
]

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------

ANIMATION = re.compile(r"(\w+?)_(idle|attack|run|walk|task|carryidle|carrywalk)([A-Z]?)_x2")


def sources(folder, pattern):
    """The .sld files of a folder whose names fit the pattern, in the order of their names."""
    return sorted(path for path in (SOURCE / folder).glob("*.sld")
                  if re.fullmatch(pattern, path.stem))


def animal(path):
    """Whose animation an .sld file is: its name without the animation (a_hunt_deer)."""
    found = ANIMATION.fullmatch(path.stem)
    return found.group(1) if found else path.stem


def height(path):
    """How far the animal reaches above its anchor in nine frames of ten of an animation."""
    tops = [frame.anchor_y - int(np.argmax(frame.alpha.any(axis=1)))
            for frame in sld.read_frames(path) if frame.alpha.any()]
    return float(np.percentile(tops, 90))


def standing_heights(paths, processes):
    """{animal: how tall it stands}, from its idle, walk and run animations (not the attack)."""
    standing = [path for path in paths if ANIMATION.fullmatch(path.stem)
                and ANIMATION.fullmatch(path.stem).group(2) in ("idle", "walk", "run")]
    with ProcessPoolExecutor(max(1, min(processes, len(standing)))) as pool:
        measured = list(pool.map(height, standing))
    heights = {}
    for path, value in zip(standing, measured):
        heights[animal(path)] = max(heights.get(animal(path), 0), math.ceil(value))
    return heights


def placed(icon, tall):
    """An Above icon as an Icon: its lowest drawn pixel GAP pixels above an animal ``tall`` high."""
    drawn = Icon(icon.picture, icon.width).pixels()
    bottom = int(np.nonzero(drawn.solid.any(axis=1))[0][-1]) + 1     # rows down to its lowest pixel
    return Icon(icon.picture, icon.width, top=tall + GAP + bottom)


def plan(groups):
    """(source, icon) for every animation of the groups, with every Above icon placed."""
    jobs = [(source, icon) for _, folder, pattern, icon in groups
            for source in sources(folder, pattern)]
    floating = [source for source, icon in jobs if isinstance(icon, Above)]
    heights = standing_heights(floating, WORKERS or workers.usual()) if floating else {}
    planned = []
    for source, icon in jobs:
        if isinstance(icon, Above):
            if animal(source) not in heights:
                raise ValueError(f"{source.name}: no idle, walk or run animation of "
                                 f"{animal(source)} to measure how tall it is")
            icon = placed(icon, heights[animal(source)])
        planned.append((source, icon))
    return planned, heights


def main(groups=GROUPS, output=OUTPUT):
    started = time.perf_counter()
    planned, heights = plan(groups)
    for name in sorted(heights):
        print(f"{name}: stands {heights[name]} pixels tall")
    frames = 0
    for source, icon in planned:
        # SLD -> SLX, the icon on every frame, SLX -> SLD
        result = run(source, output / source.parent.name, [icon], to_sld=True,
                     overwrite=OVERWRITE, png=PNG, log=print, workers=WORKERS)
        print(f"  -> {result.sld}  (icon's top edge {icon.top} pixels above the anchor)")
        frames += result.frames
    print(f"{len(planned)} animations, {frames} frames in {time.perf_counter() - started:.1f} s")


def chosen(names):
    """The groups named on the command line; all of them without names."""
    unknown = set(names) - {group[0] for group in GROUPS}
    if unknown:
        sys.exit(f"no such group: {', '.join(sorted(unknown))}; "
                 f"the groups are {', '.join(group[0] for group in GROUPS)}")
    return [group for group in GROUPS if not names or group[0] in names]


if __name__ == "__main__":
    main(chosen(sys.argv[1:]))
