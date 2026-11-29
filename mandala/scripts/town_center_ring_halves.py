r"""Range rings too wide for one sprite, shared out between parts of the town center.

The game draws no shadow of a frame wider than 4096 pixels: around the town
center a ring of 15 tiles (4084 pixels) is drawn, one of 16 is not. The town
center is drawn from several sprites in the same place, though, so wider rings
can be cut into parts, each in a sprite of its own:

    main    the building and its farms, as scripts\town_center_farms.py makes them
    front   the lower right quarter of every ring, and nothing else
    back    the upper right quarter of every ring, and nothing else
    center  the left half of every ring, and nothing else

The game decides part by part whether to draw it, by where the part stands and
not by how large its picture is: "front" stays on screen longest when the town
center scrolls out at the top, "center" nearly as long, "back" leaves first.
(Tried in the game: whichever half was in "front" stayed longer than the one
in "back". A larger frame or shadow of "main" changes nothing.) So the lower
part of the rings belongs in "front" and the upper part in "back". Only the
right half can be cut that way: a part that runs across a whole ring would be
as wide as the ring. This arrangement was the most consistent one in the game.

(Tried in the game with the 18 tile ring: its halves meet. The left halves
cannot go into "main": with the farms, which reach 867 pixels to the right,
the frame of the 28 tile ring would be 4672 pixels wide.)

    .venv\Scripts\python.exe scripts\town_center_ring_halves.py

Written to OUTPUT, the three files for the game and the SLX projects they were
made from:

    b_dark_town_center_age1_main_x2.sld
    b_dark_town_center_age1_front_x2.sld
    b_dark_town_center_age1_back_x2.sld
    b_dark_town_center_age1_center_x2.sld

The front, back and center files hold nothing of the game's own parts: they
are for a mod whose town center is drawn by "main" alone.
"""
import time
from pathlib import Path

import numpy as np

from mandala import FarmOutlines, RangeRing, run, sld, slx
from mandala.frame import MAGENTA, MASK_EMPTY, Frame

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "tc-dark"
OUTPUT = PROJECT.parent / "output" / "tc-dark-versions" / "10_tc-dark-ranges-quarters-astra3"

MAIN = "b_dark_town_center_age1_main_x2-astra3/b_dark_town_center_age1_main_x2.sld"
MAIN_NAME = "b_dark_town_center_age1_main_x2"
# Which part of every ring each of the game's other sprites gets: "left" or
# "right" half, or a quarter such as "lower-right"; None for nothing at all.
# Together the parts have to make whole rings, and none may be wider than 4096.
PARTS = {
    "b_dark_town_center_age1_front_x2": "lower-right",
    "b_dark_town_center_age1_back_x2": "upper-right",
    "b_dark_town_center_age1_center_x2": "left",
}

RINGS = [18, 22, 28]    # how far from the middle of the town center each ring lies, in tiles
DASHED = {28: 0.06}     # rings drawn as a broken line: the length of a piece, and of a
                        # gap, in tiles on the ground. 0.06 gives dots (8 pixels
                        # sideways), 0.5 dashes. The others are solid.
FOOTPRINT = 0           # counted from the middle of the building (see town_center_ranges.py)
RING_DARKNESS = 255     # how dark the rings are, 0-255 (255 = black)
RING_WIDTH = 3          # thickness of the rings in pixels

FARM_DARKNESS = 255     # how dark the farms' lines are
FARM_WIDTH = 6          # thickness of the farms' lines in pixels

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
# -------------------------------------------------------------------------


def rings_only(folder, name, side=None):
    """A sprite that holds nothing but one half of every ring, around its anchor.

    Without a side it holds nothing at all.
    """
    frame = Frame(np.full((4, 4, 3), MAGENTA, np.uint8), np.full((4, 4, 3), MASK_EMPTY, np.uint8),
                  (0, 0))
    for tiles in RINGS if side else ():
        frame = RangeRing(tiles, RING_DARKNESS, RING_WIDTH, FOOTPRINT, side,
                          DASHED.get(tiles, 0))(frame)
    ending = ".png" if PNG else ".bmp"
    with slx.SlxWriter(folder / name, name, overwrite=OVERWRITE) as writer:
        writer.add(frame, f"{name}_01{ending}", f"{name}_01d{ending}")
    holds = f"the {side} parts" if side else "nothing"
    print(f"{name}: {holds}, {frame.width} x {frame.height}")
    return sld.slx_to_sld(writer.path, folder, OVERWRITE)


def main(output=OUTPUT):
    started = time.perf_counter()
    result = run(SOURCE / MAIN, output, [FarmOutlines(darkness=FARM_DARKNESS, width=FARM_WIDTH)],
                 to_sld=True, overwrite=OVERWRITE, png=PNG, log=print, name=MAIN_NAME)
    print(f"  -> {result.sld}")
    for name, side in PARTS.items():
        print(f"  -> {rings_only(output, name, side)}")
    print(f"  {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
