r"""The Mameluke shown as the old Jarl, the Elite Mameluke as Shah Ismail, both with a range ring.

The heroes' SLD files -> SLD files named as the Mameluke's, with as many
frames as the Mameluke's have, and a ring of 3 tiles on the animations of a
living unit.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\mameluke_heroes.py

or open it in the editor and press Run. Put a # in front of the animations you
do not want.

The game counts on 60 frames a direction for every animation of the Mameluke
(961 in a file: 16 directions and one frame more). The heroes' animations have
30, 45 or 60, so each gets a list that says which of its frames is shown when
(see the settings). The lists are those of the earlier mod. The script reads
the number of frames from the game's own Mameluke file and stops if a list
does not give exactly that many.

For every animation this is written to OUTPUT:

    <name>.sld              the file for the game; <name> is the Mameluke's file it replaces
    retimed/<name>.sld      the hero's animation with the Mameluke's number of frames, no ring

and for those with a ring also:

    <name>/                 the frames with the ring, as an SLX project
    org/<name>/             the frames without it, as an SLX project

The hero's frames are not packed anew on the way: every one is in the result
as it is in the hero's file.
"""
import shutil
import time
from pathlib import Path

from mandala import RangeRing, each, evenly, run, sld
from mandala.retime import frame_order

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "4_units_animals" / "mameluke"
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "mameluke"

# Which frame of the hero's animation is shown when: the frames of one
# direction in the order they are shown, numbered from 1. Every list is 60
# long, as a direction of the Mameluke's animations is.
AS_IT_IS = each(1, 60)                      # the hero has 60 as well
TWICE = evenly(30, 60)                      # of 30: 1 1 2 2 3 3 ... 30 30
THIRD_TWICE = evenly(45, 60)                # of 45: 1 2 3 3 4 5 6 6 ... 45 45
STILL = each(1, times=60)                   # the first frame all along: the unit stands still
# The attacks have 30: the blow at its own speed, what follows it drawn out.
JARL_ATTACK = each(1, 20) + each(21, 30, times=4)
ISMAIL_ATTACK = each(1, 2, times=2) + each(3, 16) + each(17, 30, times=3)

RING, NO_RING = True, False

UNITS = [
    # (the game's files that are replaced, the hero's files - both in SOURCE,
    #  with {} for the animation - and for every animation of the Mameluke:
    #  the hero's animation shown for it, its frames, ring or not)
    ("mame/u_cam_mameluke_{}_x2.sld", "jarl-previkings/u_cav_hero_jarl_{}_x2.sld", [
        ("idleA", "idleA", STILL, RING),            # AS_IT_IS would show the Jarl's own idling
        ("walkA", "walkA", TWICE, RING),
        ("attackA", "attackA", JARL_ATTACK, RING),
        ("attackB", "attackA", JARL_ATTACK, RING),  # the Jarl has one attack, the Mameluke two
        ("deathA", "deathA", AS_IT_IS, NO_RING),
        ("decayA", "decayA", TWICE, NO_RING),
    ]),
    ("mame_elite/u_cam_mameluke_elite_{}_x2.sld", "ismail/u_cav_hero_ismail_{}_x2.sld", [
        ("idleA", "idleA", THIRD_TWICE, RING),
        ("walkA", "walkA", TWICE, RING),
        ("attackA", "attackA", ISMAIL_ATTACK, RING),
        ("attackB", "attackA", ISMAIL_ATTACK, RING),
        ("deathA", "deathA", THIRD_TWICE, NO_RING),
        ("decayA", "decayA", TWICE, NO_RING),
    ]),
]

TILES = 3               # the Mameluke's range
DARKNESS = 51           # how dark the ring is, 0-255: 51 is the faint ring of the earlier
                        # mod, 255 a black one like the mangonel's
WIDTH = 3               # thickness of the ring in pixels
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def main(units=UNITS, output=OUTPUT):
    ring = RangeRing(TILES, DARKNESS, WIDTH)
    began = time.perf_counter()
    done = 0
    for replaced, hero, animations in units:
        for animation, shown, pattern, with_ring in animations:
            started = time.perf_counter()
            game_file, source = SOURCE / replaced.format(animation), SOURCE / hero.format(shown)
            name = game_file.stem
            # the number of frames the game counts on, and whether the list gives it
            wanted, there = sld.frame_count(game_file), sld.frame_count(source)
            order = frame_order(pattern, there)
            if len(order) != wanted:
                raise SystemExit(f"{name}: the game's file has {wanted} frames, but this list "
                                 f"makes {len(order)} of the {there} of {source.name}. "
                                 f"Nothing was written for it.")
            print(f"{source.name} -> {name}: {there} -> {wanted} frames")
            picked = sld.pick_frames(source, output / "retimed" / f"{name}.sld", order, OVERWRITE)
            if picked.packed_anew:
                print(f"  {picked.packed_anew} of {picked.blocks} blocks could not be taken "
                      f"over as they are and were packed anew")
            else:
                print(f"  every frame as it is in {source.name}")
            if with_ring:
                # SLD -> SLX, the ring on every frame, SLX -> SLD
                result = run(picked.path, output, [ring], to_sld=True, overwrite=OVERWRITE,
                             png=PNG, log=print, workers=WORKERS).sld
            else:
                result = output / f"{name}.sld"
                if result.exists() and not OVERWRITE:
                    raise FileExistsError(f"{result} already exists - it was not replaced")
                shutil.copyfile(picked.path, result)
            print(f"  -> {result}")
            print(f"  {time.perf_counter() - started:.1f} s")
            done += 1
    print(f"{done} animations in {time.perf_counter() - began:.1f} s")


if __name__ == "__main__":
    main()
