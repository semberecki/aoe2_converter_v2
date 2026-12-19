r"""Icons above units: the game's SLD files -> SLD files with an icon on every frame.

Monks get folded hands, monks who carry a relic a sun; the boar, the rhino, the
elephant, the tapir, the elk and the walrus the boar's or their own picture;
the other animals one icon for each kind: a deer above small hunt, a chicken
above the hunted chickens, hares, peacock and pheasant (which are also drawn
half again as large), a sheep above the herdables - the herded chickens too,
after a ring in their owner's colour at their feet - a cow above the cows and the buffalo, a
golden fox head above the foxes (they give gold), a warning sign above the
predators.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\unit_icons.py                  every group
    .venv\Scripts\python.exe scripts\unit_icons.py herdables foxes  only these

or open it in the editor and press Run. Put a # in front of the groups you do
not want. Every group has a name, a folder of the game's SLD files, the files
in it that get an icon, the icon, and what else is done to them first.

For every group this is written to its results folder (FOLDERS: the priests' to
output/04_priests/icons, the animals' to output/05_animals/icons):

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
  same place in all of an animal's animations;
* ``Above(picture, width, like="a_hunt_zebra")`` - the same, but every animal
  of the group gets the height of that one, so all their icons are at one
  height;
* ``Above(picture, width, bottom=HEALTH_BAR)`` - its lowest pixel that many
  pixels above the anchor, whatever the animal: on the game's health bar.
"""
import math
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple, Union

import numpy as np

from mandala import Icon, PlayerRing, run, sld, workers
from mandala.scale import Scale

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chicken_rings  # noqa: E402 - the herded chickens' ring, as that script draws it

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input" / "game"
OUTPUT = PROJECT.parent / "output"
# a group's folder: where its .sld files lie under SOURCE, where its results go under OUTPUT
FOLDERS = {
    "priests": ("04_priests", "04_priests/icons"),
    "priests_carry": ("04_priests/carry_2022", "04_priests/carry_2022"),
    "animals": ("05_animals", "05_animals/icons"),
}
ICONS = PROJECT / "icons"


@dataclass(frozen=True)
class Above:
    """An icon placed just above each animal (see the notes at the top)."""
    picture: Path
    width: Optional[int] = None
    like: Optional[str] = None      # every animal gets this animal's height
    bottom: Optional[int] = None    # or: its lowest pixel this many pixels above the anchor
                                    # (this wins over like)
    shift: int = 0                  # pixels right of its middle place (negative: left)


@dataclass(frozen=True)
class Group:
    name: str                       # to run it alone: unit_icons.py <name>
    folder: str                     # one of FOLDERS: where its files lie and its results go
    pattern: str                    # which of the folder's .sld files
    icon: Union[Icon, Above, None]  # None: no icon, only what `before` does
    before: Tuple = ()              # operations done to every frame before the icon is drawn


def drawn_rows(picture, width):
    """From an icon's top edge: how many rows down its drawing starts, and how many down it ends."""
    rows = np.nonzero(Icon(picture, width).pixels().solid.any(axis=1))[0]
    return int(rows[0]), int(rows[-1]) + 1


GAP = 16                # pixels between an Above icon and the animal below it
# The top of the health bar the game draws over a selected animal, in pixels above its
# anchor: 126 for every animal measured - pig, guanaco, tapir, javelina, boar, elephant,
# rhino, pheasant, cow (the user's screenshots, 2026-12-02; the bar is about 11 tall). The
# hunt's and the herd's icons have their lowest pixel there, on the bar.
HEALTH_BAR = 126
# The bar's right end, in pixels right of the anchor (it runs from about 32 left of it to 32
# right of it, the same screenshots). Icons wider than the bar end there on the right.
BAR_RIGHT = 32


def to_bar_right(picture, width):
    """How far to move an icon sideways (Icon.shift) for its drawing to end at BAR_RIGHT."""
    pixels = Icon(picture, width).pixels()
    right = int(np.nonzero(pixels.solid.any(axis=0))[0][-1]) + 1 - pixels.width // 2
    return BAR_RIGHT - right

# An icon: its file, how many pixels wide it is drawn (the height follows;
# None = as large as it is in the file) and, for Icon, how many pixels above
# the unit's anchor its top edge is. HANDS to ELEPHANT: sizes and places of the
# old tool, but for the boar's, drawn smaller. The others are 256 x 256 pictures
# drawn at 72 x 72, all at the same scale, so the icons keep the sizes they have
# against each other - but for the javelina's, drawn at 84 x 84, and the icons of the
# small hunt, the unlurable hunt, the foxes and the herd, drawn smaller and to
# look as large as each other (but the deer, a quarter larger): the sheep and cow 48 pixels on their longer
# side, the square fox head a little less, 45 x 43, the chicken and the narrow
# deer (no taller than the chicken) the same with a thicker green border around
# them, 49 x 46 and 36 x 47. (The numbers after the lines are the size of the
# drawing.)
HANDS = Icon(ICONS / "folded-hands.256x247_blue.png", width=62, top=182)                # 62 x 60
SUN = Icon(ICONS / "0001_no_alpha3_cropped_borderize_alpha255.png", width=None, top=250)    # 120 x 120
# The big hunt's icons all end on the health bar (126):
# the boar's smaller than the old tool's 84, as tall as the elephant's: from 182 down to 126
BOAR = Icon(ICONS / "5896_floink_contour2_0.png", width=65, top=186)                    # 61 x 56
# the rhino's, the elephant's and the javelina's, wider than the bar, end with it on the right
RHINO_PICTURE, ELEPHANT_PICTURE = (ICONS / "rhinoceros.256x168_contour1.png",
                                   ICONS / "elephant.256x178_contour1.png")
RHINO = Icon(RHINO_PICTURE, width=76, top=176, shift=to_bar_right(RHINO_PICTURE, 76))    # 76 x 50
ELEPHANT = Icon(ELEPHANT_PICTURE, width=80, top=182,
                shift=to_bar_right(ELEPHANT_PICTURE, 80))                               # 80 x 56
# the elk: its own moose head (the user's large-hunt-elk.png), as large as the boar's head
# and in the same place, its drawing from 182 down to 126
ELK = Icon(ICONS / "large-hunt-elk.png", width=64, top=186)                             # 60 x 56
# the walrus: its own (the user's walrus.png), the same size and place
WALRUS = Icon(ICONS / "large-hunt-walrus.png", width=64, top=186)                       # 60 x 56
# 80 x 48 drawn: as wide as the boar's was at 84; its brown 50% brighter (icon_colours.py)
JAVELINA_PICTURE = ICONS / "medium-hunt-javelina-brighter.png"
JAVELINA = Above(JAVELINA_PICTURE, width=84, bottom=HEALTH_BAR,
                 shift=to_bar_right(JAVELINA_PICTURE, 84))
# all small hunt on the health bar; the hunted chickens, hares, peacock and pheasant too,
# the foxes, and all herdables (the cows and the buffalo with their own icon). (like: the
# zebra, for scripts that measure it - golden_sheep_icons.py; bottom decides.)
LINE = dict(like="a_hunt_zebra", bottom=HEALTH_BAR)
# the deer and the chicken with a thick dark-green border, the sheep and the cow with a thick
# gold one (icon_borders.py), their pictures 272 wide instead of 256 for it: drawn as much
# wider (46, 48, 50 and 50 before), the animals inside keep their size
# the deer cream and a quarter larger (49 -> 61) since 2026-12-19, the user's pick: brighter than
# the brown small-hunt-deer-green.png and the golden small-hunt-deer-gold-green.png before it
DEER = Above(ICONS / "small-hunt-deer-cream-green.png", width=61, **LINE)   # 45 x 59
CHICKEN = Above(ICONS / "unlurable-hunt-chicken-green.png", width=51, **LINE)   # 49 x 46
FOX = Above(ICONS / "gold-hunt-fox-golden.png", width=65, **LINE)           # 45 x 43; -fox.png: orange
SHEEP = Above(ICONS / "herdables-sheep-gold.png", width=53, **LINE)         # 51 x 33
COW = Above(ICONS / "herdables-cow-gold.png", width=53, **LINE)             # 51 x 37
# the predators' warning sign on the health bar too
WARNING = Above(ICONS / "predators-warning.png", width=72, bottom=HEALTH_BAR)           # 70 x 61

LARGER = Scale(1.5)     # the hunted chickens, hares, peacock and pheasant: half again as large
RING = PlayerRing(chicken_rings.TILES, chicken_rings.WIDTH)     # at the herded chickens' feet

MOVING = r"_(idle|attack|run|walk)[A-Z]?_x2"     # the animations that get an icon: not dying, dead
DYING = r"_(death|decay)[A-Z]?_x2"
UNLURABLE = r"a_hunt_(chicken_[ABC]|hare_(arctic|brown|grey)|peacock|pheasant)"

GROUPS = [
    # monks, priests, the priestess and the warrior priest without a relic ...
    Group("monks", "priests", r"u_\w+_(idle|attack|walk|task)[AB]?_x2", HANDS),
    # ... and with one
    Group("relics", "priests", r"u_\w+_carry(idle|walk)[AB]?_x2", SUN),
    # the older (2022) carry animations of the western monk, who rides a relic cart
    Group("priests-carry", "priests_carry", r"u_\w+_carry(idle|walk)[AB]?_x2", SUN),
    # big hunt
    Group("boar", "animals", r"a_hunt_boar_(idle|attack|run|walk)[AB]_x2", BOAR),
    Group("rhino", "animals", r"a_hunt_rhino_(idle|attack|run|walk)[AB]_x2", RHINO),
    Group("elephant", "animals", r"a_hunt_elephant_(idle|attack|run|walk)[AB]_x2", ELEPHANT),
    Group("javelina", "animals", r"a_hunt_javelina" + MOVING, JAVELINA),
    # the boar's icon, where it is above the boar
    Group("tapir", "animals", r"a_hunt_tapir" + MOVING, BOAR),
    # their own, as large as the boar's: a moose head, a walrus
    Group("elk", "animals", r"a_hunt_elk" + MOVING, ELK),
    Group("walrus", "animals", r"a_hunt_walrus" + MOVING, WALRUS),
    # small hunt; the argali is hunted, although its files are named "herd"
    Group("small-hunt", "animals",
          r"a_(hunt_(deer|zebra|ostrich|ibex|gazelle|mouflon|guanaco|rhea|seal)|herd_argali)"
          + MOVING, DEER),
    # the hunt that cannot be lured: half again as large, and dying and dead too
    Group("unlurable", "animals", UNLURABLE + MOVING, CHICKEN, before=(LARGER,)),
    Group("unlurable-dying", "animals", UNLURABLE + DYING, None, before=(LARGER,)),
    # the foxes, which give gold
    Group("foxes", "animals", r"a_hunt_fox_(red|arctic)" + MOVING, FOX),
    # herdables, all but the cattle and the chickens
    Group("herdables", "animals",
          r"a_herd_(sheep|goat|llama|llama_white|turkey|pig|goose|capybara)" + MOVING, SHEEP),
    # the cows and the water buffalo
    Group("cows", "animals", r"a_herd_(cow_\w+|buffalo)" + MOVING, COW),
    # the herded chickens: first the ring of chicken_rings.py, then the herdables' icon
    Group("herd-chickens", "animals", r"a_herd_chicken_(black|brown|white)" + MOVING, SHEEP,
          before=(RING,)),
    # predators (the snake's animations under water get none; nor does the campaign's
    # monkey boy, who had the sign until 2026-12-05)
    Group("predators", "animals", r"a_pred_\w+" + MOVING, WARNING),
]

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------

ANIMATION = re.compile(r"(\w+?)_(idle|attack|run|walk|task|carryidle|carrywalk|death|decay)"
                       r"([A-Z]?)_x2")


def sources(folder, pattern):
    """The .sld files of a folder (a name of FOLDERS) whose names fit the pattern, in the order of
    their names."""
    return sorted(path for path in (SOURCE / FOLDERS[folder][0]).glob("*.sld")
                  if re.fullmatch(pattern, path.stem))


def results(source, output=OUTPUT):
    """Where a source file's results go: the results folder of the FOLDERS entry it lies in."""
    for lies_in, goes_to in FOLDERS.values():
        if source.parent == SOURCE / lies_in:
            return output / goes_to
    raise ValueError(f"{source}: not in a folder of FOLDERS")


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
    standing = sorted({path for path in paths if ANIMATION.fullmatch(path.stem)
                       and ANIMATION.fullmatch(path.stem).group(2) in ("idle", "walk", "run")})
    if not standing:
        return {}
    with ProcessPoolExecutor(max(1, min(processes, len(standing)))) as pool:
        measured = list(pool.map(height, standing))
    heights = {}
    for path, value in zip(standing, measured):
        heights[animal(path)] = max(heights.get(animal(path), 0), math.ceil(value))
    return heights


def placed(icon, tall=None):
    """An Above icon as an Icon: its lowest pixel at ``bottom``, or GAP above an animal ``tall`` high."""
    end = drawn_rows(icon.picture, icon.width)[1]
    bottom = icon.bottom if icon.bottom is not None else tall + GAP
    return Icon(icon.picture, icon.width, top=bottom + end, shift=icon.shift)


@dataclass(frozen=True)
class Job:
    source: Path
    operations: Tuple               # everything done to every frame, in order
    icon: Optional[Icon]            # the icon among them, placed


def plan(groups):
    """A Job for every animation of the groups, with every Above icon placed."""
    chosen = [(group, source) for group in groups for source in sources(group.folder, group.pattern)]
    # the animals whose height is needed: their own, or the one they are placed like
    measure = set()
    for group, source in chosen:
        if isinstance(group.icon, Above) and group.icon.bottom is None:
            who = group.icon.like or animal(source)
            measure.update(sources(group.folder, re.escape(who) + r"_(idle|walk|run)[A-Z]?_x2"))
    heights = standing_heights(measure, WORKERS or workers.usual())
    jobs = []
    for group, source in chosen:
        icon = group.icon
        if isinstance(icon, Above):
            if icon.bottom is None:
                who = icon.like or animal(source)
                if who not in heights:
                    raise ValueError(f"{source.name}: no idle, walk or run animation of {who} "
                                     f"to measure how tall it is")
                icon = placed(icon, heights[who])
            else:
                icon = placed(icon)
        operations = tuple(group.before) + ((icon,) if icon is not None else ())
        jobs.append(Job(source, operations, icon))
    return jobs, heights


def main(groups=GROUPS, output=OUTPUT):
    started = time.perf_counter()
    jobs, heights = plan(groups)
    for name in sorted(heights):
        print(f"{name}: stands {heights[name]} pixels tall")
    frames = 0
    for job in jobs:
        # SLD -> SLX, the operations on every frame, SLX -> SLD
        result = run(job.source, results(job.source, output), list(job.operations),
                     to_sld=True, overwrite=OVERWRITE, png=PNG, log=print, workers=WORKERS)
        where = f"icon's top edge {job.icon.top} pixels above the anchor" if job.icon else "no icon"
        print(f"  -> {result.sld}  ({where})")
        frames += result.frames
    print(f"{len(jobs)} animations, {frames} frames in {time.perf_counter() - started:.1f} s")


def chosen(names):
    """The groups named on the command line; all of them without names."""
    unknown = set(names) - {group.name for group in GROUPS}
    if unknown:
        sys.exit(f"no such group: {', '.join(sorted(unknown))}; "
                 f"the groups are {', '.join(group.name for group in GROUPS)}")
    return [group for group in GROUPS if not names or group.name in names]


if __name__ == "__main__":
    main(chosen(sys.argv[1:]))
