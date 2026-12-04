r"""The Golden Sheep mod with the herdables' icon: the mod's SLD files -> SLD files with the icon.

    .venv\Scripts\python.exe scripts\golden_sheep_icons.py          the icon, then the mod
    .venv\Scripts\python.exe scripts\golden_sheep_icons.py mod      only the mod, from what is there

The icon is the sheep of unit_icons.py, at the same size and height as above
the game's own herdables (the white llama's height, measured on the game's
files in input_data/4_units_animals/animals/game). Only the x2 files of the living sheep get it;
the dying and the dead sheep and the x1 files are left as the mod has them.

Written to OUTPUT:

    <name>.sld      the file for the game
    <name>/         the frames with the icon, as an SLX project
    org/<name>/     the frames as they came out of the mod's SLD, as an SLX project

and to OUTPUT's parent folder the mod, MOD_NAME/: a folder that goes as it is
into the game's mods\local. It holds every file of the official mod, the three
with the icon in place of its own, its thumbnail, and an info.json of its own.
"""
import json
import shutil
import sys
import time
from pathlib import Path

from mandala import run
from mandala import modinfo  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unit_icons  # noqa: E402 - the icon, and how it is placed

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
OFFICIAL = PROJECT.parent / "input_data" / "4_units_animals" / "animals" / "official_mods" / "96732_[DressToImpress] Golden Sheep"
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"
SOURCE = OFFICIAL / GRAPHICS
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "animals" / "stand_ins" / "golden_sheep"
MOD_NAME = "[sempire] official 96732_[DressToImpress] Golden Sheep - with icon"
DESCRIPTION = (
    "Sheep have a golden fleece, and a sheep icon above them.\n\n"
    "The official mod \"[DressToImpress] Golden Sheep\" (96732, by AoE Official) with an icon "
    "above every standing and walking sheep (2026-12-02): the white sheep that is drawn above "
    "all herd animals, at the same size and height, so the sheep are easy to spot. The icon is "
    "in the high-resolution graphics (x2) only; at standard graphics (x1), and dying and dead, "
    "the sheep are the official mod's, file for file. Turn the official one off when using "
    "this one: both replace the same files.")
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


def make_mod(output=OUTPUT):
    """The official mod's files with the icon's in place of its own, its thumbnail and an
    info.json, into output.parent / MOD_NAME."""
    mod = output.parent / MOD_NAME
    graphics = mod / GRAPHICS
    if graphics.exists():
        shutil.rmtree(graphics)
    graphics.mkdir(parents=True)
    official = sorted(SOURCE.glob("*.sld"))
    for path in official:
        shutil.copy2(path, graphics / path.name)
    for name in ANIMATIONS:
        result = output / f"{name}.sld"
        if not result.is_file():
            raise SystemExit(f"{result} is missing: run the script without 'mod' first")
        shutil.copy2(result, graphics / result.name)
    shutil.copy2(OFFICIAL / "thumbnail.jpg", mod / "thumbnail.jpg")
    modinfo.write(mod / "info.json", {
        "Author": "AoE Official; icon by [sempire]",
        "CacheStatus": 0,
        "Description": DESCRIPTION,
        "Title": MOD_NAME})
    print(f"mod: {mod}\n  {len(official)} files of the official mod, {len(ANIMATIONS)} of them "
          f"with the icon")


if __name__ == "__main__":
    if sys.argv[1:] != ["mod"]:
        main()
    make_mod()
