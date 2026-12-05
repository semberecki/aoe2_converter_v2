r"""Laser Beam Arrows v2: the 2021 event mod, with the projectiles added to the game since.

The official mod "Feb2021 - Laser Beam Arrows" (Zetnus, 16 SMX files in
input\mods_official\2021_02_Feb2021_Comp-Stomp-Extravaganza\zetnus) turns arrows and spears
into laser beams. Two units came later and still shoot wooden ones under it:
the Blackwood Archer and its elite (p_arrow_bwa*, 2026) and the War Chariot
(p_spear_small*). This script writes the mod anew with them:

* the 16 files of the mod, byte for byte;
* the Blackwood Archer's files as copies of the mod's arrow files (COPIES):
  the game's arrows of that unit have the plain arrow's length (within 4 %),
  its 32 directions and 11 frames, and are centred on the anchor as it is;
* the War Chariot's files as the mod's spear files shrunk around the anchor
  (SMALL): the game's small spear is its spear at 0.48 of the size, shadow
  included. These are new pictures, so they are written as SLD.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\laser_arrows_v2.py          build the mod and the check picture

The game's files for the check picture are those official_mods_review.py
`collect`s. The mod goes to OUTPUT / NAME, the picture next to it.
"""
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import sld  # noqa: E402
from mandala import modinfo  # noqa: E402
import official_mods_review as review  # noqa: E402

# ---------------------------------------------------------------- settings
SOURCE = review.MODS[review.LASER]
OUTPUT = PROJECT.parent / "output" / "19_laser_arrows"
NAME = "[sempire] Laser Beam Arrows v2"
TITLE = NAME
DESCRIPTION = ("Laser beam arrows from the February 2021 event. v2 (2026-12-02): the Blackwood "
               "Archer and Elite Blackwood Archer (copies of the arrow lasers) and the War "
               "Chariot (the spear laser at the size of its small spear) shoot lasers too.")

# new file: the mod's file it is a copy of (x1 and x2 each)
COPIES = {"p_arrow_bwa": "p_arrow", "p_arrow_bwa_fire": "p_arrow_fire",
          "p_arrow_bwa_shadow": "p_arrow_shadow",
          "p_arrow_bwa_elite": "p_arrow", "p_arrow_bwa_elite_fire": "p_arrow_fire",
          # in the game's files, though no graphic of the data names it
          "p_arrow_bwa_elite_shadow": "p_arrow_shadow"}
# new file: the mod's file it is shrunk from
SHRUNK = {"p_spear_small": "p_spear", "p_spear_small_fire": "p_spear_fire",
          "p_spear_small_shadow": "p_spear_shadow"}
SMALL = 0.48            # the game's small spear against its spear (measured: 0.46-0.49)
COVERED = 0.5           # a shrunk pixel is drawn where at least this much of it was
OVERWRITE = True
# -------------------------------------------------------------------------

GRAPHICS = review.GRAPHICS
SIZES = ("x1", "x2")


def shrink(frame, scale):
    """The frame drawn ``scale`` times as large around its anchor, by area (each new
    pixel the mean of what it covers): colour where at least COVERED of a pixel was
    drawn, shadow as the mean darkness.
    """
    h, w = frame.alpha.shape
    ax, ay = frame.anchor_x, frame.anchor_y
    # the new canvas: its anchor on a whole pixel, room for the shrunk picture
    new_ax, new_ay = int(np.ceil(ax * scale)) + 1, int(np.ceil(ay * scale)) + 1
    new_w = new_ax + int(np.ceil((w - ax) * scale)) + 1
    new_h = new_ay + int(np.ceil((h - ay) * scale)) + 1
    # where the new canvas lies on the old one, the old one padded so that it covers that
    pad = int(np.ceil(2 / scale)) + 2
    box = (pad + ax - new_ax / scale, pad + ay - new_ay / scale,
           pad + ax + (new_w - new_ax) / scale, pad + ay + (new_h - new_ay) / scale)

    def resample(layer):
        padded = np.pad(layer.astype(np.float32), pad)
        return np.asarray(Image.fromarray(padded, "F").resize((new_w, new_h), Image.BOX, box=box))

    covered = resample(frame.alpha)
    drawn = covered >= COVERED
    rgb = np.zeros((new_h, new_w, 3), np.uint8)
    for c in range(3):
        mean = resample(frame.rgb[..., c] * frame.alpha) / np.maximum(covered, 1e-6)
        rgb[..., c] = np.where(drawn, mean.round().clip(0, 255), 0).astype(np.uint8)
    shadow = None
    if frame.shadow is not None:
        shadow = resample(frame.shadow).round().clip(0, 255).astype(np.uint8)
        shadow[drawn] = 0                       # the picture lies over its own shadow
    # a new frame: none of the SMX file's other layers (outline, palette slots) carried over
    return type(frame)(new_ax, new_ay, rgb, drawn, shadow=shadow)


def write_shrunk(job):
    source, target = job
    frames = [shrink(f, SMALL) for f in sld.read_sprite_frames(source)]
    written = sld.write_frames(target, frames, overwrite=OVERWRITE)
    return f"{target.name}: {written.frames} frames, {written.blocks} blocks"


def build():
    folder = OUTPUT / NAME
    graphics = folder / GRAPHICS
    if folder.exists() and OVERWRITE:
        shutil.rmtree(folder)
    graphics.mkdir(parents=True)
    originals = sorted((SOURCE / GRAPHICS).glob("*.smx"))
    for path in originals:
        shutil.copy2(path, graphics / path.name)
    print(f"{len(originals)} files of the mod copied")
    for new, old in COPIES.items():
        for size in SIZES:
            shutil.copy2(SOURCE / GRAPHICS / f"{old}_{size}.smx", graphics / f"{new}_{size}.smx")
            print(f"{new}_{size}.smx = {old}_{size}.smx")
    jobs = [(SOURCE / GRAPHICS / f"{old}_{size}.smx", graphics / f"{new}_{size}.sld")
            for new, old in SHRUNK.items() for size in SIZES]
    with ProcessPoolExecutor(len(jobs)) as pool:
        for line in pool.map(write_shrunk, jobs):
            print(line)
    shutil.copy2(SOURCE / "thumbnail.jpg", folder / "thumbnail.jpg")
    info = json.loads((SOURCE / "info.json").read_text(encoding="utf-8"))
    info.update({"Title": TITLE, "Description": DESCRIPTION, "CacheStatus": 0})
    modinfo.write(folder / "info.json", info, compact=True)
    return graphics


def check(graphics):
    """v2's new files next to the game's, and the arrow and spear lasers they come from."""
    def ours(name):
        for ending in (".sld", ".smx"):
            if (graphics / f"{name}{ending}").is_file():
                return graphics / f"{name}{ending}"
        return None

    game = review.game_file
    bands = []
    for x in ("x2", "x1"):
        arrow_rows = [("laser p_arrow (v2 = mod)", ours(f"p_arrow_{x}")),
                      ("p_arrow_bwa (v2)", ours(f"p_arrow_bwa_{x}")),
                      ("p_arrow_bwa (game)", game(f"p_arrow_bwa_{x}")),
                      ("p_arrow_bwa_elite (game)", game(f"p_arrow_bwa_elite_{x}"))]
        spear_rows = [("laser p_spear (v2 = mod)", ours(f"p_spear_{x}")),
                      ("p_spear_small (v2)", ours(f"p_spear_small_{x}")),
                      ("p_spear_small (game)", game(f"p_spear_small_{x}"))]
        fire_rows = [("p_spear_small_fire (v2)", ours(f"p_spear_small_fire_{x}")),
                     ("p_spear_small (game)", game(f"p_spear_small_{x}"))]
        shadow_rows = [("p_spear_small_shadow (v2)", ours(f"p_spear_small_shadow_{x}")),
                       ("p_spear_small_shadow (game)", game(f"p_spear_small_shadow_{x}")),
                       ("p_arrow_bwa_shadow (v2)", ours(f"p_arrow_bwa_shadow_{x}")),
                       ("p_arrow_bwa_shadow (game)", game(f"p_arrow_bwa_shadow_{x}"))]
        bands += [review.band(f"{x}: Blackwood Archer, frame 6", arrow_rows,
                              review.directions(arrow_rows[2][1], 5)),
                  review.band(f"{x}: Blackwood Archer, direction 5", arrow_rows,
                              review.flight(arrow_rows[2][1], 4)),
                  review.band(f"{x}: War Chariot, frame 6", spear_rows,
                              review.directions(spear_rows[2][1], 5)),
                  review.band(f"{x}: War Chariot, direction 5", spear_rows,
                              review.flight(spear_rows[2][1], 4)),
                  review.band(f"{x}: War Chariot fire", fire_rows, review.directions(fire_rows[1][1], 5)),
                  review.band(f"{x}: shadows", shadow_rows, review.directions(shadow_rows[1][1], 5))]
    return review.stack(bands, OUTPUT / "check_v2.png")


def main():
    graphics = build()
    for path in sorted(graphics.iterdir()):
        game = review.game_file(path.stem)
        count = len(sld.read_sprite_frames(path))
        expected = len(sld.read_sprite_frames(game)) if game else None
        mark = "" if count == expected else f"  <-- the game's has {expected}"
        print(f"{path.name:32s} {count:4d} frames{mark}")
    print(check(graphics))


if __name__ == "__main__":
    main()
