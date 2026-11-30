r"""The Golden Sheep mod with the herdables' icon: the mod's SLD files -> SLD files with the icon.

    .venv\Scripts\python.exe scripts\golden_sheep_icons.py

The icon is the sheep of unit_icons.py, at the same size and height as above
the game's own herdables (the white llama's height, measured on the game's
files in input_data/animals). Only the x2 files of the living sheep get it;
the dying and the dead sheep and the x1 files are left as the mod has them.

Written to OUTPUT:

    <name>.sld      the file for the game
    <name>/         the frames with the icon, as an SLX project
    org/<name>/     the frames as they came out of the mod's SLD, as an SLX project
"""
import sys
import time
from pathlib import Path

from mandala import run

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unit_icons  # noqa: E402 - the icon, and how it is placed

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = (PROJECT.parent / "input_data" / "animals_special"
          / "96732_[DressToImpress] Golden Sheep" / "resources" / "_common" / "drs" / "graphics")
OUTPUT = PROJECT.parent / "output" / "animals2" / "golden_sheep"
ANIMATIONS = ["a_herd_sheep_idleA_x2", "a_herd_sheep_idleB_x2", "a_herd_sheep_walkA_x2"]
ICON = unit_icons.SHEEP         # placed like every herdable: at the white llama's height
OVERWRITE = True
WORKERS = None
# -------------------------------------------------------------------------


def main():
    started = time.perf_counter()
    like = unit_icons.sources("animals", ICON.like + r"_(idle|walk|run)[A-Z]?_x2")
    tall = unit_icons.standing_heights(like, WORKERS or unit_icons.workers.usual())[ICON.like]
    icon = unit_icons.placed(ICON, tall)
    print(f"{ICON.like} stands {tall} pixels tall: the icon's top edge is {icon.top} pixels "
          f"above the anchor")
    frames = 0
    for name in ANIMATIONS:
        result = run(SOURCE / f"{name}.sld", OUTPUT, [icon], to_sld=True, overwrite=OVERWRITE,
                     log=print, workers=WORKERS)
        print(f"  -> {result.sld}")
        frames += result.frames
    print(f"{len(ANIMATIONS)} animations, {frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
