r"""Other animals shown in place of the game's, with the icons of unit_icons.py.

The reindeer of the "[FrostyFriends] Reindeers" mod take the deer's place, with
the deer's icon; Alfred the alpaca, of the campaigns, takes the llama's and the
white llama's, with the sheep's icon. Every file is named as the game's file it replaces, and the
icon goes where unit_icons.py puts it: the deer's and the sheep's both at the
zebra's height.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\stand_in_animals.py

or open it in the editor and press Run. Put a # in front of the animations you
do not want.

The game counts on as many frames a direction as its own animal has. The
reindeer have them (the files may differ by the one frame after the last
direction, as in the mod itself); Alfred has 60 a direction in every
animation, where the llama walks with 45 and dies and decays with 30, so some
of his frames are left out (see the settings). The script reads the numbers
from the game's own files and stops if a list does not give as many.

Every animal has a folder of its own in OUTPUT (reindeer/, alfred/). For every
animation this is written to it:

    <name>.sld              the file for the game; <name> is the game's file it replaces
    retimed/<name>.sld      the animal with the game's number of frames, no icon (if retimed)

and for those with an icon also:

    <name>/                 the frames with the icon, as an SLX project
    org/<name>/             the frames without it, as an SLX project

Alfred also gets a ring in his owner's colour at his feet (RINGS), on the same
animations as the icon. The animals dying and dead get no icon; they are in OUTPUT all the same, so
that the animal does not turn back into the game's when it is killed.

The white llama is Alfred as well: alfred_white/ holds the SLD files of alfred/
under the white llama's names (COPIES), as the game's two llamas have as many
frames a direction.
"""
import re
import shutil
import sys
import time
from pathlib import Path

from mandala import PlayerRing, evenly, run, sld, workers
from mandala.retime import DIRECTIONS, frame_order

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unit_icons  # noqa: E402 - the icons, and where they go

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
GAME = PROJECT.parent / "input" / "game" / "05_animals"        # the game's .sld files
REINDEER = (PROJECT.parent / "input" / "mods_official" / "2022_12_Frosty_Friends_from_the_North" / "official" / "126035_[FrostyFriends] Reindeers"
            / "resources" / "_common" / "drs" / "graphics")
OUTPUT = PROJECT.parent / "output" / "05_animals" / "stand_ins"

# Which frames of the animal's animation are shown: the frames of one direction
# in the order they are shown, numbered from 1 (see mandala/retime.py).
AS_IT_IS = None                 # as many as the game's animal has: all, as they are
THREE_OF_FOUR = evenly(60, 45)  # 45 of 60: every fourth left out
ONE_OF_TWO = evenly(60, 30)     # 30 of 60: every second left out

DEER, SHEEP, NONE = unit_icons.DEER, unit_icons.SHEEP, None

ANIMALS = [
    # (its folder in OUTPUT, the game's files that are replaced, in GAME, and
    #  the animal's files shown instead, both with {} for the animation; and for
    #  every animation of the game's animal: the animation shown for it, its
    #  frames, its icon)
    ("reindeer", "a_hunt_deer_{}_x2.sld", REINDEER / "a_hunt_deer_{}_x2.sld", [
        ("idleA", "idleA", AS_IT_IS, DEER),
        ("idleB", "idleB", AS_IT_IS, DEER),
        ("walkA", "walkA", AS_IT_IS, DEER),
        ("runA", "runA", AS_IT_IS, DEER),
        ("deathA", "deathA", AS_IT_IS, NONE),
        ("decayA", "decayA", AS_IT_IS, NONE),
    ]),
    ("alfred", "a_herd_llama_{}_x2.sld", GAME / "a_alfred_{}_x2.sld", [    # his attack is not needed
        ("idleA", "idleA", AS_IT_IS, SHEEP),
        ("walkA", "walkA", THREE_OF_FOUR, SHEEP),
        ("deathA", "deathA", ONE_OF_TWO, NONE),
        ("decayA", "decayA", ONE_OF_TWO, NONE),
    ]),
]

# A ring in the owner's colour on the ground at the animal's feet, as the herded chickens have
# (chicken_rings.py), on the animations that have an icon. Alfred's only player colour is the
# band of his crown, about 30 pixels where the llama's blanket has 470 (2026-12-21).
RINGS = {
    # its folder in OUTPUT: the ring (radius in tiles to the middle of its stroke, thickness)
    "alfred": PlayerRing(0.26, 3),
}

# Animals of the game that look like one above: its files are copied under their names.
COPIES = [
    # (its folder in OUTPUT, the folder above that is copied, the start of that animal's file
    #  names, the start of this one's)
    # the white llama (Llama B, in the game since August 2025) is Alfred too
    ("alfred_white", "alfred", "a_herd_llama_", "a_herd_llama_white_"),
]

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def placed(icon, heights):
    """An icon of unit_icons.py as an Icon, where it is there: an Above icon at its
    ``bottom``, or at the height of the game's animal it is placed like."""
    if not isinstance(icon, unit_icons.Above):
        return icon
    if icon.bottom is not None:
        return unit_icons.placed(icon)
    if icon.like is None:
        raise ValueError(f"{icon.picture.name}: only an icon placed like one of the game's "
                         f"animals can be used here")
    if icon.like not in heights:
        paths = unit_icons.sources("animals", re.escape(icon.like) + r"_(idle|walk|run)[A-Z]?_x2")
        heights.update(unit_icons.standing_heights(paths, WORKERS or workers.usual()))
    return unit_icons.placed(icon, heights[icon.like])


def main(animals=ANIMALS, output=OUTPUT):
    began = time.perf_counter()
    heights, done = {}, 0
    for folder, replaced, instead, animations in animals:
        out = output / folder
        for animation, shown, pattern, icon in animations:
            started = time.perf_counter()
            game_file, source = GAME / replaced.format(animation), Path(str(instead).format(shown))
            name = game_file.stem
            wanted, there = sld.frame_count(game_file), sld.frame_count(source)
            if pattern is AS_IT_IS:
                pattern_length = there // DIRECTIONS
            else:
                pattern_length = len(pattern)
            # a direction as long as the game's; the frame after the last direction does not count
            if pattern_length != wanted // DIRECTIONS:
                raise SystemExit(f"{name}: the game's file has {wanted // DIRECTIONS} frames a "
                                 f"direction, but {source.name} would give {pattern_length}. "
                                 f"Nothing was written for it.")
            print(f"{source.name} -> {name}: {there} frames, the game's {wanted}")
            if pattern is not AS_IT_IS:
                picked = sld.pick_frames(source, out / "retimed" / f"{name}.sld",
                                         frame_order(pattern, there), OVERWRITE)
                print(f"  {len(pattern)} of the {there // DIRECTIONS} frames of every direction")
                source = picked.path
            if icon is not None:
                icon = placed(icon, heights)
                # SLD -> SLX, the ring and the icon on every frame, SLX -> SLD
                ring = [RINGS[folder]] if folder in RINGS else []
                result = run(source, out, ring + [icon], to_sld=True, overwrite=OVERWRITE, png=PNG,
                             log=print, workers=WORKERS, name=name).sld
                where = f"icon's top edge {icon.top} pixels above the anchor"
                if ring:
                    where += f", a ring of {ring[0].tiles} tiles in the player's colour"
            else:
                result = out / f"{name}.sld"
                if result.exists() and not OVERWRITE:
                    raise FileExistsError(f"{result} already exists - it was not replaced")
                out.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, result)
                where = "no icon"
            print(f"  -> {result}  ({where}, {time.perf_counter() - started:.1f} s)")
            done += 1
    for folder, copied, start, new_start in COPIES:
        for source in sorted((output / copied).glob(f"{start}*.sld")):
            name = new_start + source.name[len(start):]
            wanted, there = sld.frame_count(GAME / name), sld.frame_count(source)
            if there // DIRECTIONS != wanted // DIRECTIONS:
                raise SystemExit(f"{name}: the game's file has {wanted // DIRECTIONS} frames a "
                                 f"direction, but {source} has {there // DIRECTIONS}.")
            result = output / folder / name
            if result.exists() and not OVERWRITE:
                raise FileExistsError(f"{result} already exists - it was not replaced")
            result.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, result)
            print(f"{copied}/{source.name} -> {result}  (a copy)")
            done += 1
    print(f"{done} animations in {time.perf_counter() - began:.1f} s")


if __name__ == "__main__":
    main()
