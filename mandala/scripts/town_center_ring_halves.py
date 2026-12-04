r"""Range rings too wide for one sprite, shared out between the parts of the town center.

The game draws no shadow of a frame wider than 4096 pixels: around the town
center a ring of 15 tiles (4084 pixels) is drawn, one of 16 is not. The town
center is drawn from four sprites in the same place, though, so wider rings
can be cut into parts, each in a sprite of its own. As set now (version 15,
"all that fits", chosen by the user on the drawing board named below) the
parts overlap as far as the sprites have room. In degrees, 0 the right end of
a ring on screen, 90 its top, 180 the left end, 270 the bottom:

    main    the building and its farms, and 0 to 360: every ring whole, cut
            to the middle 4092 pixels (2044 to the left, 2048 to the right)
    back    -90 to 90: the right half
    center  90 to 270: the left half
    front   180 to 360: the lower half, cut to the same middle

So the middle of every ring is held twice at the top (main and back or
center) and three times at the bottom (main, front, and back or center); the
left and right ends are in center and back alone.

Version 14, before it, had the parts below, and the paragraph after them was
written for it:

    main    the building and its farms, as scripts\town_center_farms.py makes
            them, and of every ring 45 to 225: the upper left quarter and 45
            degrees more at either end
    back    -90 to 135: the right half, and 45 degrees past the top
    center  135 to 315: the lower left quarter and 45 degrees more at either
            end
    front   180 to 360: the lower half

A part that runs across a whole ring would be as wide as the ring, so every
part is cut to the columns its sprite has room for within WIDEST (through a
gap if the ring is dashed). Back and center hold a whole side of the 28 tile
ring (3805 pixels) and so reach 284 pixels past the top or bottom; main,
whose farms reach 867 pixels to the right, reaches 3223 to the left and as
far as its farms to the right. Front's lower half needs as much on either
side, so it gets the middle: 2044 pixels to the left of the bottom and 2048
to the right, and the lower ends beyond are held by center and back alone.
Front is the part the game keeps longest when the town center scrolls out at
the top, center the next, so the rings then leave from the ends inwards and
the bottom goes last, both sides together. What is cut off goes to OVERFLOW,
or nowhere with OVERFLOW None, when other sprites hold it anyway. The script
stops if the parts do not make whole rings together.

The game draws the four in the same place but decides part by part whether to
draw it, by where the part stands and not by how large its picture is. In the
game's data the town center itself is "back", and the other three are annexes
placed, on screen (x2), 96 pixels above it (main), 48 below (center) and 96
below (front). When the town center scrolls out at the top, "front" stays on
screen longest, then "center", then "back" (all three seen in the game), and
by the data "main" leaves first; when it scrolls out at the bottom the order
is the other way round. (Tried in the game: whichever half was in "front"
stayed longer than the one in "back". A larger frame or shadow of "main"
changes nothing.) So the lower part of the rings belongs in "front" and
"center", the upper part in "main" and "back".

    .venv\Scripts\python.exe scripts\town_center_ring_halves.py

Written to OUTPUT, the four files for the game and the SLX projects they were
made from:

    b_dark_town_center_age1_main_x2.sld
    b_dark_town_center_age1_front_x2.sld
    b_dark_town_center_age1_back_x2.sld
    b_dark_town_center_age1_center_x2.sld

The front, back and center files hold nothing of the game's own parts: they
are for a mod whose town center is drawn by "main" alone.

scripts\town_center_ring_parts.html is a drawing board for PARTS: open it in a
browser, set each sprite's arc, see which sprite holds what, what is missing
and how wide each frame gets, and copy the settings from it into this file.

A part is an arc (from, to) in degrees or a side: "left" or "right" half, or
a quarter such as "lower-right". The other versions are made again with
OUTPUT set to their folder and

    version 14  PARTS = {MAIN_NAME: (45, 225), back: (-90, 135),
                center: (135, 315), front: (180, 360)}, OVERFLOW = None
                (as 13 with front in the middle of the bottom)
    version 13  PARTS = {MAIN_NAME: (45, 225), back: (-45, 135),
                center: (135, 315), front: (225, 405)}, OVERFLOW = None
                (each a quarter and 45 degrees more at either end: overlap
                around the four places the parts meet, 284 pixels at the bottom)
    version 12  PARTS = {MAIN_NAME: "upper-left", center: "left",
                front: "right", back: "right"}, OVERFLOW = None
                (overlap: every piece in every sprite with room for it)
    version 11  PARTS = {MAIN_NAME: "upper-left", center: "lower-left",
                front: "lower-right", back: "upper-right"}, OVERFLOW = center
                (no overlap; the rest of main's quarter goes to center)
    version 10  PARTS = {MAIN_NAME: None, center: "left", front: "lower-right",
                back: "upper-right"} (main without rings)
"""
import time
from pathlib import Path

import numpy as np

from mandala import FarmOutlines, RangeRing, run, sld, slx
from mandala.frame import MAGENTA, MASK_EMPTY, SLD_BLOCK, Frame

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "5_buildings_walls" / "town_center_dark"
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "town_center_dark" / "15_tc-dark-ranges-all-that-fits"

MAIN = "b_dark_town_center_age1_main_x2-astra3/b_dark_town_center_age1_main_x2.sld"
MAIN_NAME = "b_dark_town_center_age1_main_x2"
# Which part of every ring each sprite gets: an arc (from, to) in degrees - 0 the right end
# of the ring on screen, 90 its top, 180 the left end, 270 the bottom - or a side: "left" or
# "right" half, or a quarter such as "lower-right"; None for nothing at all. Together the
# parts have to make whole rings; they may overlap. Each is cut to what its sprite has room for.
PARTS = {
    MAIN_NAME: (0, 360),                                # with the building and its farms
    "b_dark_town_center_age1_back_x2": (-90, 90),
    "b_dark_town_center_age1_center_x2": (90, 270),
    "b_dark_town_center_age1_front_x2": (180, 360),
}
WIDEST = 4092           # no frame wider than this: the widest the game has been seen to draw a
                        # shadow for (it draws none over 4096)
OVERFLOW = None         # the sprite that gets what is cut off another's part, or None where
                        # other sprites hold that anyway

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

GAP_SEARCH = 64         # columns to look through for a gap of a dashed ring to cut in


def ring(tiles, where=None, columns=None):
    """A part of a ring: ``where`` is a side, an arc (from, to), or None for all of it."""
    side, arc = (where, None) if where is None or isinstance(where, str) else (None, tuple(where))
    return RangeRing(tiles, RING_DARKNESS, RING_WIDTH, FOOTPRINT, side, DASHED.get(tiles, 0),
                     columns, arc)


def empty_frame():
    """What a sprite that holds nothing but rings starts as."""
    return Frame(np.full((4, 4, 3), MAGENTA, np.uint8), np.full((4, 4, 3), MASK_EMPTY, np.uint8),
                 (0, 0))


def room(whole, left, right):
    """How far a sprite may reach from its anchor, (left, right), to stay within WIDEST.

    ``whole`` are its parts of the rings, uncut; ``left`` and ``right`` how far
    its frame reaches before any ring is drawn. The side the parts need more of
    gets all it needs, if what the sprite holds already leaves room for that,
    and the other side the rest; parts that need as much on either side get
    the middle. On the left the canvas grows by whole blocks.
    """
    def by_blocks(pixels):
        return -(-max(0, pixels) // SLD_BLOCK) * SLD_BLOCK

    def blocks_within(pixels):
        return max(0, pixels) // SLD_BLOCK * SLD_BLOCK

    need_left = max(part.reach()[0] for part in whole)
    need_right = max(part.reach()[2] for part in whole)
    full_left, full_right = left + by_blocks(need_left - left), max(right, need_right)
    if full_left + full_right <= WIDEST:
        return full_left, full_right
    if need_left == need_right:
        middle = left + blocks_within(WIDEST // 2 - left)
        if WIDEST - middle >= right:
            return middle, WIDEST - middle
    if need_left >= need_right:
        if full_left + right <= WIDEST:
            return full_left, WIDEST - full_left
        return left + blocks_within(WIDEST - right - left), right
    if left + full_right <= WIDEST:
        return left + blocks_within(WIDEST - full_right - left), full_right
    return left, WIDEST - left


def shares(frames):
    """The ring parts every sprite gets: {name: [RangeRing, ...]}.

    ``frames`` are the sprites as they are before any ring ({name: Frame}).
    Where a part reaches further than its sprite has room for (see
    :func:`room`), the sprite keeps the columns it has room for, cut through a
    gap if the ring is dashed, and OVERFLOW gets the rest.
    """
    parts = {name: [] for name in PARTS}
    for name, where in PARTS.items():
        if where is None:
            continue
        frame = frames[name]
        whole = [ring(tiles, where) for tiles in RINGS]
        room_left, room_right = room(whole, frame.anchor[0], frame.width - frame.anchor[0])
        for part in whole:
            left, _up, right, _down = part.reach()
            first = end = None
            if left > room_left:
                first = part.free_column(-room_left, min(0, -room_left + GAP_SEARCH))
                first = -room_left if first is None else first
            if right > room_right:
                end = part.free_column(room_right - 1, max(-1, room_right - 1 - GAP_SEARCH))
                end = room_right if end is None else end
            if first is None and end is None:
                parts[name].append(part)
                continue
            parts[name].append(ring(part.tiles, where, (first, end)))
            if OVERFLOW is not None and OVERFLOW != name:
                if first is not None:
                    parts[OVERFLOW].append(ring(part.tiles, where, (None, first)))
                if end is not None:
                    parts[OVERFLOW].append(ring(part.tiles, where, (end, None)))
    return parts


def check_whole(parts):
    """Stop unless the sprites' parts together are every pixel of every ring."""
    def pixels(operation):
        rows, columns = operation.points()
        return rows.astype(np.int64) * 100_000 + columns

    for tiles in RINGS:
        whole = pixels(ring(tiles))
        held = [pixels(operation) for operations in parts.values() for operation in operations
                if operation.tiles == tiles]
        once, times = np.unique(np.concatenate(held + [np.empty(0, np.int64)]), return_counts=True)
        missing = np.setdiff1d(whole, once).size
        if missing:
            raise SystemExit(f"{missing} of the {whole.size} pixels of the {tiles} tile ring are in "
                             f"no sprite: change PARTS, or give what is cut off to OVERFLOW")
        print(f"the {tiles} tile ring: whole; {int((times > 1).sum())} of its {whole.size} pixels "
              f"are in more than one sprite")


def described(operations):
    if not operations:
        return "nothing"
    words = []
    for operation in operations:
        where = (operation.side if operation.arc is None else
                 f"from {operation.arc[0]:g} to {operation.arc[1]:g} degrees")
        first, end = operation.columns or (None, None)
        cut = (f", from column {first}" if first is not None else "") + \
              (f", up to column {end}" if end is not None else "")
        words.append(f"{operation.tiles:g} {where}{cut}")
    return "; ".join(words)


def fits(name, frame):
    print(f"{name}: {frame.width} x {frame.height}")
    if frame.width > WIDEST:
        raise SystemExit(f"{name} is {frame.width} pixels wide, more than {WIDEST}: "
                         f"the game would draw none of its shadow")


def rings_only(folder, name, operations):
    """A sprite that holds nothing but these parts of the rings, around its anchor."""
    frame = empty_frame()
    for operation in operations:
        frame = operation(frame)
    print(f"{name}: {described(operations)}")
    fits(name, frame)
    ending = ".png" if PNG else ".bmp"
    with slx.SlxWriter(folder / name, name, overwrite=OVERWRITE) as writer:
        writer.add(frame, f"{name}_01{ending}", f"{name}_01d{ending}")
    return sld.slx_to_sld(writer.path, folder, OVERWRITE)


def main(output=OUTPUT):
    started = time.perf_counter()
    farms = FarmOutlines(darkness=FARM_DARKNESS, width=FARM_WIDTH)
    frames = {name: empty_frame() for name in PARTS}
    frames[MAIN_NAME] = farms(sld.slx_frames(SOURCE / MAIN)[0])
    parts = shares(frames)
    check_whole(parts)
    print(f"{MAIN_NAME}: the building, its farms and {described(parts[MAIN_NAME])}")
    result = run(SOURCE / MAIN, output, [farms] + parts[MAIN_NAME], to_sld=True,
                 overwrite=OVERWRITE, png=PNG, log=print, name=MAIN_NAME)
    fits(MAIN_NAME, sld.slx_frames(result.sld)[0])
    print(f"  -> {result.sld}")
    for name in PARTS:
        if name != MAIN_NAME:
            print(f"  -> {rings_only(output, name, parts[name])}")
    print(f"  {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
