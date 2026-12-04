r"""Farm outlines around the game's town centers, mills and folwarks: SLD files -> SLD files.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\buildings_farms.py

or open it in the editor and press Run. Put a # in front of the groups you do
not want. Every group is a folder of the game's SLD files, the files in it
that get farms, and how the farms lie around such a building.

For every group this is written to OUTPUT/<group>:

    <name>.sld      the file for the game
    <name>/         the frames with the farms, as an SLX project
    org/<name>/     the frames as they came out of the game's SLD, as an SLX project

The dark age town center with its range rings is a matter of its own: see
town_center_farms.py and town_center_ring_halves.py.
"""
import re
import time
from pathlib import Path

from mandala import FarmOutlines, run
from mandala.farms import FOLWARK, MILL, TOWN_CENTER

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "5_buildings_walls" / "building_farms"
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "building_farms"

GROUPS = [
    # (folder in SOURCE and in OUTPUT, which of its .sld files, the farms' layout)
    # town centers of ages 2 to 4: the part that is always drawn (names are matched without
    # regard to capitals: the Puru's Castle Age one is b_puru_town_center_age3_Main_x2)
    ("town_center", r"b_\w+_town_center_age[234]_main_x2", TOWN_CENTER),
    # the Dark Age town center of the Chronicles civs and the Puru, by name: the other dark age
    # one (b_dark_...) is the custom town center of town_center_ring_halves.py
    ("town_center", r"b_archaic_town_center_age1_main_x2", TOWN_CENTER),
    # mills of all ages (not their rubble, destruction or foundation)
    ("mill", r"b_\w+_mill_age\d_x2", MILL),
    # the buildings that stand in for a mill: the folwark and the settlement
    # are 3 x 3 tiles, the granary is taken as a mill
    ("mill_other", r"b_\w+_(folwark|settlement)_age\d_x2", FOLWARK),
    ("mill_other", r"b_scen_granary_x2", MILL),
]

DARKNESS = 255          # how dark the lines are, 0-255 (255 = black)
WIDTH = 6               # thickness of the lines in pixels
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def sources(folder, pattern):
    """The .sld files of a folder whose names fit the pattern (capitals or not), in the order of
    their names."""
    return sorted(path for path in (SOURCE / folder).glob("*.sld")
                  if re.fullmatch(pattern, path.stem, re.IGNORECASE))


def main(groups=GROUPS, output=OUTPUT):
    started = time.perf_counter()
    done = frames = 0
    for folder, pattern, layout in groups:
        farms = FarmOutlines(farms=layout, darkness=DARKNESS, width=WIDTH)
        for source in sources(folder, pattern):
            # SLD -> SLX, the farms on every frame, SLX -> SLD
            result = run(source, output / folder, [farms], to_sld=True, overwrite=OVERWRITE,
                         png=PNG, log=print, workers=WORKERS)
            print(f"  -> {result.sld}")
            done += 1
            frames += result.frames
    print(f"{done} buildings, {frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
