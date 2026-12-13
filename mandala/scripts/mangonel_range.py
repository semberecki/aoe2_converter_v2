r"""The mangonel with its range ring: the game's SLD files -> SLD files with the ring.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\mangonel_range.py

or open it in the editor and press Run. Put a # in front of the animations
you do not want. For another unit, copy this file and change the settings.

For every animation this is written to OUTPUT:

    <name>.sld      the file for the game
    <name>/         the frames with the ring, as an SLX project
    org/<name>/     the frames as they came out of the game's SLD, as an SLX project
"""
import time
from pathlib import Path

from mandala import RangeRing, run

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input" / "game" / "01_mangonel" / "org"    # the game's .sld files
OUTPUT = PROJECT.parent / "output" / "01_mangonel"

ANIMATIONS = [
    "u_sie_mangonel_idleA_x2",          # 16 frames, a few seconds
    "u_sie_mangonel_walkA_x2",          # 960 frames; with one process about 7 minutes
    "u_sie_mangonel_attackA_x2",        # 960 frames; with one process about 7 minutes
]

TILES = 7               # the mangonel's range
MIN_TILES = 3           # its minimum range (3.0 in the game's data, VER 8.9; the onagers'
                        # too): a second, dotted ring. 0 for none
MIN_DASH = 0.06         # the length of a dot of that ring, and of a gap, in tiles on the
                        # ground: the dots of the Dark Age town center's outer ring
DARKNESS = 255          # how dark the ring is, 0-255 (255 = black)
WIDTH = 3               # thickness of the ring in pixels
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def main(animations=ANIMATIONS, output=OUTPUT):
    rings = [RangeRing(TILES, DARKNESS, WIDTH)]
    if MIN_TILES:
        rings.append(RangeRing(MIN_TILES, DARKNESS, WIDTH, dash=MIN_DASH))
    for name in animations:
        started = time.perf_counter()
        # SLD -> SLX, the rings on every frame, SLX -> SLD
        result = run(SOURCE / f"{name}.sld", output, rings, to_sld=True,
                     overwrite=OVERWRITE, png=PNG, log=print, workers=WORKERS)
        print(f"  -> {result.sld}")
        print(f"  {result.frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
