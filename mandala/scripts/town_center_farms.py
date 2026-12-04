r"""The town center with the outlines of its eight farms: its SLD file -> an SLD file with the farms.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\town_center_farms.py

or open it in the editor and press Run. Put a # in front of the town centers
you do not want. For another town center, add its file to the list.

For every town center this is written to OUTPUT:

    <name>.sld      the file for the game
    <name>/         the frame with the farms, as an SLX project
    org/<name>/     the frame as it came out of the SLD, as an SLX project

<name> is the second entry of a town center in the list, not the name of its
source file.

A town center without an SLD file can be given as the folder of its SLX
project (.slx, pictures, damage masks). The SLD is then made from the pictures
alone, which changes the building's colours a little, and there is no org/.
"""
import time
from pathlib import Path

from mandala import FarmOutlines, run

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "5_buildings_walls" / "town_center_dark"      # where the town centers lie
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "town_center_dark" / "1_tc-dark"

TOWN_CENTERS = [
    # (an .sld file in SOURCE, or a folder there that holds an SLX project,
    #  the name of the result: that of the game's file it is to replace)
    ("b_dark_town_center_age1_main_x2-astra2/b_dark_town_center_age1_main_x2.sld",
     "b_dark_town_center_age1_main_x2"),
]

DARKNESS = 255          # how dark the lines are, 0-255 (255 = black)
WIDTH = 6               # thickness of the lines in pixels
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def main(town_centers=TOWN_CENTERS, output=OUTPUT):
    farms = FarmOutlines(darkness=DARKNESS, width=WIDTH)
    for source, name in town_centers:
        started = time.perf_counter()
        # SLD -> SLX, the farms on every frame, SLX -> SLD
        result = run(SOURCE / source, output, [farms], to_sld=True, overwrite=OVERWRITE,
                     png=PNG, log=print, workers=WORKERS, name=name)
        print(f"  -> {result.sld}")
        print(f"  {result.frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
