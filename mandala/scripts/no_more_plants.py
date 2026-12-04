r"""No more plants v2: the plants the game has added since, hidden as well.

"No more plants" (2553, by Sogomn, last updated 2025-05) hides the small plants
that only decorate the map: every n_plant_* graphic and the lavender
(s_aura_quest_indicator_lavender, a lavender bush despite its name), each as
an SMX file of one empty frame. Since then the game has three more such
plants, which still show: heather (n_plant_heather, 8 variants), kelp
(n_plant_kelp_seaweeds, an animation of 49 frames in 16 variants, in the
water) and water lilies (n_water_lily, 5 variants).

This script copies the mod as it is and adds those three, at both sizes. A new
file is the mod's own empty frame (from its n_plant_weed file of that size)
repeated byte for byte as many times as the game's graphic has frames - one
frame would do for a still plant, as the mod has it, but the kelp moves, and
an empty frame written anew by the smx-converter is not the same as the mod's
(nor tried in the game). Not added, being no small plants: the grapevine on
its posts (s_grapevine) and the fallen leaves under maples and peach trees
(n_fallen_leaves_*); add their names to ADDED to hide them too.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\no_more_plants.py

It writes the mod folder OUTPUT/<MOD_NAME>, which goes as it is into the
game's mods\local (turn the original off: both replace the same files).
"""
import json
import shutil
import struct
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import sld  # noqa: E402
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
ORIGINAL = PROJECT.parent / "input_data" / "6_trees_plants_fish" / "old_visual_mods" / "2553_No more plants"
OUTPUT = PROJECT.parent / "output" / "6_trees_plants_fish" / "no_more_plants"
MOD_NAME = "[sempire] No more plants v2 - from 2553_No more plants"
ADDED = ("n_plant_heather", "n_plant_kelp_seaweeds", "n_water_lily")
TEMPLATE = "n_plant_weed"       # the mod's file whose empty frame the new files repeat
SIZES = ("x1", "x2")
DESCRIPTION = (
    "Removes all of those small plants that only affect the game visually. v2 (2026-12-02): "
    "also the plants the game has added since - heather, kelp in the water and water lilies. "
    "The original mod \"No more plants\" (2553, by Sogomn) with three more plants; turn the "
    "original off when using this one: both replace the same files.")
# -------------------------------------------------------------------------

GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"
HEADER = struct.Struct("<4shhII16s")    # signature, version, frames, frame bytes, unpacked size, comment


def empty_smx(template: Path, frames: int) -> bytes:
    """An SMX file of ``frames`` copies of the one frame of ``template``, byte for byte."""
    data = template.read_bytes()
    signature, version, count, packed, unpacked, comment = HEADER.unpack_from(data)
    if signature != b"SMPX" or count != 1 or len(data) != HEADER.size + packed:
        raise ValueError(f"{template.name} is not an SMX file of one frame")
    frame = data[HEADER.size:]
    return HEADER.pack(signature, version, frames, packed * frames, unpacked * frames,
                       comment) + frame * frames


def main():
    mod = OUTPUT / MOD_NAME
    if mod.exists():
        shutil.rmtree(mod)
    shutil.copytree(ORIGINAL, mod)
    graphics = mod / GRAPHICS
    for size in SIZES:
        template = graphics / f"{TEMPLATE}_{size}.smx"
        for name in ADDED:
            frames = sld.frame_count(GAME / f"{name}_{size}.sld")
            target = graphics / f"{name}_{size}.smx"
            target.write_bytes(empty_smx(template, frames))
            back = sld.read_sprite_frames(target)
            drawn = sum(int(f.alpha.sum()) for f in back)
            print(f"{target.name}: {len(back)} empty frames ({drawn} pixels drawn), "
                  f"{target.stat().st_size:,} bytes")
    info = json.loads((ORIGINAL / "info.json").read_text(encoding="utf-8"))
    info.update(Description=DESCRIPTION, Title=MOD_NAME)
    modinfo.write(mod / "info.json", info)
    print(f"mod: {mod} ({len(list(graphics.iterdir()))} files)")


if __name__ == "__main__":
    main()
