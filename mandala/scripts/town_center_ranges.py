r"""The town center with the outlines of its eight farms and range rings around it:
its SLD file -> an SLD file with farms and rings.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\town_center_ranges.py

or open it in the editor and press Run. Put a # in front of the town centers
you do not want. For another town center, add its file to the list.

For every town center this is written to OUTPUT:

    <name>.sld      the file for the game
    <name>/         the frame with farms and rings, as an SLX project
    org/<name>/     the frame as it came out of the SLD, as an SLX project

The frame becomes as large as the widest ring: 7612 x 3810 pixels for 28
tiles, 87 MB a picture while it is worked on (the PNG files are small). The
run takes 1.2 GB of memory.

<name> is the second entry of a town center in the list, not the name of its
source file.

A town center without an SLD file can be given as the folder of its SLX
project (.slx, pictures, damage masks). The SLD is then made from the pictures
alone, which changes the building's colours a little, and there is no org/.
"""
import time
from pathlib import Path

from mandala import FarmOutlines, RangeRing, run

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "5_buildings_walls" / "town_center_dark"      # where the town centers lie
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "town_center_dark" / "2_tc-dark-ranges"

TOWN_CENTERS = [
    # (an .sld file in SOURCE, or a folder there that holds an SLX project,
    #  the name of the result: that of the game's file it is to replace)
    ("b_dark_town_center_age1_main_x2-astra2/b_dark_town_center_age1_main_x2.sld",
     "b_dark_town_center_age1_main_x2"),
]

RINGS = [18, 22, 28]    # how far from the town center each ring lies, in tiles
FOOTPRINT = 0           # where that is counted from: 0 = the middle of the building,
                        # which makes each ring a circle on the ground; 4 = the edge of
                        # its 4 x 4 tiles, as the mangonel's ring counts from the edge
                        # of its one tile.
RING_DARKNESS = 255     # how dark the rings are, 0-255 (255 = black)
RING_WIDTH = 3          # thickness of the rings in pixels

FARM_DARKNESS = 255     # how dark the farms' lines are
FARM_WIDTH = 6          # thickness of the farms' lines in pixels

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def main(town_centers=TOWN_CENTERS, output=OUTPUT):
    operations = [FarmOutlines(darkness=FARM_DARKNESS, width=FARM_WIDTH)]
    operations += [RangeRing(tiles, RING_DARKNESS, RING_WIDTH, FOOTPRINT) for tiles in RINGS]
    for source, name in town_centers:
        started = time.perf_counter()
        # SLD -> SLX, farms and rings on every frame, SLX -> SLD
        result = run(SOURCE / source, output, operations, to_sld=True, overwrite=OVERWRITE,
                     png=PNG, log=print, workers=WORKERS, name=name)
        print(f"  -> {result.sld}")
        print(f"  {result.frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
