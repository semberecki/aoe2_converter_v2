r"""Anne HK's palisade wall, no flags: the game's own fence with her player colour panel.

The old mod "[sempire] sld 55841_Anne_HK - New Palisade Wall (with Player
Color) No Flags version" (the game's mods\local) shows the palisade wall as a
low square fence, the same in all five frames of the wall, and leaves out its
flags. The fence is the game's own: frame 3 of b_scen_fence, the scenario
fence, onto which Anne drew a panel in the player's colour between the two
front rails - in 2022, as SMX files, so the whole fence came out in palette
colours. This script starts from the game's SLD of that fence instead. Its
frame 3 is taken over, block for block, as every frame of the wall
(sld.pick_frames), and only the panel is cut out of Anne's file and laid onto
it (mandala.label, without the outline: the panel lies in two pieces around
the inside of the fence). The flags are the game's flag file with every frame
emptied, so the frame count is today's.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\palisade_wall.py            both sizes, the mod, a picture
    .venv\Scripts\python.exe scripts\palisade_wall.py collect    copy the inputs first

`collect` copies into INPUT:

    org/            the game's fence, palisade wall and flag SLD files, x1 and x2
    old/            the old mod's SLD files, the files that are replaced
    old/smx/        Anne's SMX files, which the old mod's SLD files were made from
    old/mod/        the old mod's info.json and thumbnail.jpg

A run writes into OUTPUT, at both sizes: fence/<wall>.sld (the fence's frame
3 as every frame of the wall), <wall>.sld with the panel and <flag>.sld with
nothing (with their frames as SLX projects); then all of them into
OUTPUT/mod/<MOD_NAME>, a folder that goes as it is into the game's
mods\local, and OUTPUT/differences.png: the old wall | the new | where they
differ, at both sizes.
"""
import shutil
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import find_label, run, sld                                    # noqa: E402
from mandala.frame import DAMAGE_EMPTY, MAGENTA, MASK_EMPTY, SLD_DAMAGE_EMPTY  # noqa: E402
from foundation_labels import sheet_of, text_strip, where_they_differ        # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
MOD_NAME = "[sempire] sld 55841_Anne_HK - New Palisade Wall (with Player Color) No Flags version"
OLD_MOD = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods\local") / MOD_NAME
INPUT = PROJECT.parent / "input_data" / "5_buildings_walls" / "palisade"
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "palisade"

SIZES = ("x1", "x2")
WALL = "b_dark_wall_palisade"           # the palisade wall: its five frames become the fence
FLAG = "b_dark_wall_palisade_flag"      # its flags: every frame emptied
FENCE = "b_scen_fence"                  # the game's fence that Anne drew on
FENCE_FRAME = 2                         # its square, counted from 0 (frame 3)

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = 1             # processes to share a file's frames out between: five small frames,
                        # and the flags' empty ones, are done sooner without
# -------------------------------------------------------------------------

GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"


def collect():
    """Copy the game's files, the old mod's files and Anne's SMX files into INPUT."""
    old_graphics = OLD_MOD / GRAPHICS
    for folder in ("org", "old/smx", "old/mod"):
        (INPUT / folder).mkdir(parents=True, exist_ok=True)
    copied = 0
    for size in SIZES:
        for source, target in [(GAME / f"{name}_{size}.sld", INPUT / "org" / f"{name}_{size}.sld")
                               for name in (FENCE, WALL, FLAG)] + \
                              [(old_graphics / f"{name}_{size}.sld", INPUT / "old" / f"{name}_{size}.sld")
                               for name in (WALL, FLAG)] + \
                              [(old_graphics / "smx" / f"{name}_{size}.smx",
                                INPUT / "old" / "smx" / f"{name}_{size}.smx") for name in (WALL, FLAG)]:
            if source.is_file() and not target.exists():
                shutil.copy2(source, target)
                copied += 1
    for extra in ("info.json", "thumbnail.jpg"):
        if (OLD_MOD / extra).is_file():
            shutil.copy2(OLD_MOD / extra, INPUT / "old" / "mod" / extra)
    print(f"{copied} files copied into {INPUT}")


def panel(size):
    """Anne's panel: what her wall shows that the game's fence does not."""
    fence = sld.slx_frames(INPUT / "org" / f"{FENCE}_{size}.sld")[FENCE_FRAME]
    anne = sld.slx_frames(INPUT / "old" / "smx" / f"{WALL}_{size}.smx")[0]
    return find_label(fence, anne, hull=False)


def wall(size, output=OUTPUT):
    """The wall at one size: the fence's square as every frame, the panel laid onto each."""
    frames = sld.frame_count(INPUT / "org" / f"{WALL}_{size}.sld")
    fence = sld.pick_frames(INPUT / "org" / f"{FENCE}_{size}.sld",
                            output / "fence" / f"{WALL}_{size}.sld", [FENCE_FRAME] * frames,
                            overwrite=OVERWRITE)
    label = panel(size)
    print(f"{WALL}_{size}: {frames} frames of {FENCE}_{size} frame {FENCE_FRAME + 1} "
          f"({fence.packed_anew} of {fence.blocks} blocks packed anew), panel of {label.pixels} pixels")
    return run(fence.path, output, [label], to_sld=True, overwrite=OVERWRITE, png=PNG, log=print,
               workers=WORKERS, name=f"{WALL}_{size}")


def emptied(frame):
    """Frame operation: the frame with nothing in it."""
    def nothing(picture, colour):
        return None if picture is None else np.full_like(picture, colour)
    return replace(frame, image=nothing(frame.image, MAGENTA), mask=nothing(frame.mask, MASK_EMPTY),
                   damage=nothing(frame.damage, DAMAGE_EMPTY),
                   sld_damage=nothing(frame.sld_damage, SLD_DAMAGE_EMPTY))


def flags(size, output=OUTPUT):
    """The flags at one size: the game's flag file, every frame emptied."""
    return run(INPUT / "org" / f"{FLAG}_{size}.sld", output, [emptied], to_sld=True,
               overwrite=OVERWRITE, png=PNG, log=print, workers=WORKERS, name=f"{FLAG}_{size}")


def make_mod(output=OUTPUT):
    """Copy the results, with the old mod's info.json and thumbnail, into OUTPUT/mod/<MOD_NAME>."""
    mod = output / "mod" / MOD_NAME
    graphics = mod / GRAPHICS
    graphics.mkdir(parents=True, exist_ok=True)
    for size in SIZES:
        for name in (WALL, FLAG):
            shutil.copy2(output / f"{name}_{size}.sld", graphics / f"{name}_{size}.sld")
    for extra in ("info.json", "thumbnail.jpg"):
        if (INPUT / "old" / "mod" / extra).is_file():
            shutil.copy2(INPUT / "old" / "mod" / extra, mod / extra)
    print(f"mod: {mod}")


ZOOM = {"x1": 6, "x2": 3}      # differences.png: every pixel drawn so many times as large


def differences(output=OUTPUT):
    """OUTPUT/differences.png: the old wall | the new | where they differ, at both sizes.

    See foundation_labels.where_they_differ; the wall is small, so it is drawn
    larger (ZOOM). The damage masks are not compared.
    """
    rows = []
    for size in reversed(SIZES):
        old = sld.slx_frames(INPUT / "old" / f"{WALL}_{size}.sld")[0]
        new = sld.slx_frames(output / f"{WALL}_{size}.sld")[0]
        cell, line = where_they_differ(old, new, panel(size))
        print(f"{WALL}_{size}: {line}")
        cell = cell.repeat(ZOOM[size], axis=0).repeat(ZOOM[size], axis=1)
        title = text_strip(cell.shape[1], 48, [f"{WALL}_{size}, {ZOOM[size]} times as large"], 32)
        rows.append(np.concatenate([title, cell], axis=0))
    sheet_of(rows, output / "differences.png", 1, what="the panel")
    print(f"differences: {output / 'differences.png'}")


def main(output=OUTPUT):
    started = time.perf_counter()
    for size in SIZES:
        print(f"  -> {wall(size, output).sld}")
        print(f"  -> {flags(size, output).sld}")
    make_mod(output)
    differences(output)
    print(f"done in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["collect"]:
        collect()
    elif not arguments:
        main()
    else:
        raise SystemExit(f"unknown: {' '.join(arguments)} (collect, or nothing)")
