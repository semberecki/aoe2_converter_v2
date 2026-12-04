r"""The mill's foundation with Anne HK's sign and the farms around it: SLD file -> SLD file.

The old mod "[sempire] town center farms - mill" had, next to its mills, a
foundation of the mill with the farms drawn round it: Anne HK's foundation of
2021 (an SMX with her sign, the mill's icon on the player's colour), its farms
drawn by the old tool. This script makes it anew in the way of the other
foundations (see foundation_labels.py) and the mills (buildings_farms.py):
the game's own b_misc_foundation_mill_x2.sld, only the sign taken from Anne's
file, then the farm outlines of a mill (mandala.farms.MILL), as around the
mills themselves.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\mill_foundation.py               the foundation and its picture
    .venv\Scripts\python.exe scripts\mill_foundation.py collect       copy the inputs first
    .venv\Scripts\python.exe scripts\mill_foundation.py picture       only draw the picture again

`collect` copies Anne's SMX into input_data/5_buildings_walls/foundations/old/anne_orgs (the
place of her other foundations) and the old mod's foundation, for comparing,
into input_data/5_buildings_walls/building_farms/mill/old. The game's file is input_data/5_buildings_walls/building_farms/mill's own.

A run writes into OUTPUT, beside the mills:

    b_misc_foundation_mill_x2.sld       the file for the game
    b_misc_foundation_mill_x2/          its frames, as an SLX project
    org/b_misc_foundation_mill_x2/      the game's frames, as they came out of its SLD
    foundation_differences.png          its last stage: the old mod's | the new | where they differ
"""
import shutil
import sys
import time
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import FarmOutlines, Labels, find_label, run, sld   # noqa: E402
from mandala.farms import MILL                                   # noqa: E402
from foundation_labels import text_strip, where_they_differ, sheet_of   # noqa: E402

# ---------------------------------------------------------------- settings
MODS = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods")
ANNE = (MODS / "local-redundant-buildings" / "[sempire] Building Foundation Label (with Player Color) - farms"
        / "resources" / "_common" / "drs" / "graphics" / "anne_orgs" / "b_misc_foundation_mill_x2.smx")
OLD = (MODS / "local" / "[sempire] town center farms - mill"
       / "resources" / "_common" / "drs" / "graphics" / "old_sld" / "b_misc_foundation_mill_x2.sld")

NAME = "b_misc_foundation_mill_x2"
SOURCE = PROJECT.parent / "input_data" / "5_buildings_walls" / "building_farms" / "mill" / f"{NAME}.sld"                # the game's
SIGN = PROJECT.parent / "input_data" / "5_buildings_walls" / "foundations" / "old" / "anne_orgs" / f"{NAME}.smx"
OLD_RESULT = PROJECT.parent / "input_data" / "5_buildings_walls" / "building_farms" / "mill" / "old" / f"{NAME}.sld"     # the old mod's
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "building_farms" / "mill"

DARKNESS = 255          # how dark the farms' lines are, 0-255 (255 = black), as the mills'
WIDTH = 6               # thickness of the lines in pixels, as the mills'
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = 1             # a foundation has three frames: other processes would take longer to start
# -------------------------------------------------------------------------


def collect():
    """Copy Anne's SMX and the old mod's foundation into input_data."""
    for source, target in ((ANNE, SIGN), (OLD, OLD_RESULT)):
        if not source.is_file():
            print(f"missing: {source}")
        elif not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            print(f"copied: {target}")


def labels():
    """Anne's sign on every frame (one a stage of building), found against the game's frames."""
    found = [find_label(game, anne) for game, anne in
             zip(sld.slx_frames(SOURCE), sld.slx_frames(SIGN))]
    print(f"{NAME}: sign of " + ", ".join(f"{label.pixels}" for label in found) + " pixels")
    return Labels(tuple(found))


def make(output=OUTPUT):
    """The game's foundation, Anne's sign laid on, then the farms drawn round it."""
    farms = FarmOutlines(farms=MILL, darkness=DARKNESS, width=WIDTH)
    result = run(SOURCE, output, [labels(), farms], to_sld=True, overwrite=OVERWRITE,
                 png=PNG, log=print, workers=WORKERS, name=NAME)
    print(f"  -> {result.sld}")
    return result


def picture(output=OUTPUT, stage=-1, scale=0.5):
    """output/foundation_differences.png: the old mod's foundation | the new | where they differ."""
    old = sld.slx_frames(OLD_RESULT)[stage]
    new = sld.slx_frames(output / f"{NAME}.sld")[stage]
    label = find_label(sld.slx_frames(SOURCE)[stage], sld.slx_frames(SIGN)[stage])
    cell, line = where_they_differ(old, new, label)
    print(f"{NAME}: {line}")
    title = text_strip(cell.shape[1], 48, [NAME], 32)
    path = output / "foundation_differences.png"
    sheet_of([np.concatenate([title, cell], axis=0)], path, scale)
    print(f"picture: {path}")


def main():
    started = time.perf_counter()
    make()
    picture()
    print(f"done in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["collect"]:
        collect()
    elif arguments == ["picture"]:
        picture()
    else:
        main()
