r"""Herded chickens with a ring in their owner's colour: the game's SLD files -> SLD files.

The old mandala's chickens (``mandala2_chicken_herd.py``, the "[sempire]
chickens" mod): a small ring on the ground around every herded chicken, in the
colour of the player it belongs to, drawn behind the chicken.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\chicken_rings.py

or open it in the editor and press Run. Put a # in front of the colours or
animations you do not want.

For every animation this is written to OUTPUT:

    <name>.sld      the file for the game
    <name>/         the frames with the ring, as an SLX project
    org/<name>/     the frames as they came out of the game's SLD, as an SLX project
"""
import time
from pathlib import Path

from mandala import PlayerRing, run

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "4_units_animals" / "animals" / "game"      # the game's .sld files
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "animals" / "chickens"

COLOURS = [
    "black",
    "brown",
    "white",
]
ANIMATIONS = [          # those of the old mod; dying and dead chickens get no ring
    "idleA",            # 961 frames
    "idleB",            # 960 frames
    "walkA",            # 481 frames
]

TILES = 0.15            # radius of the ring on the ground, to the middle of its stroke
WIDTH = 3               # thickness of the ring in pixels
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def names(colours=COLOURS, animations=ANIMATIONS):
    return [f"a_herd_chicken_{colour}_{animation}_x2"
            for colour in colours for animation in animations]


def main(files=None, output=OUTPUT):
    ring = PlayerRing(TILES, WIDTH)
    for name in files or names():
        started = time.perf_counter()
        # SLD -> SLX, the ring on every frame, SLX -> SLD
        result = run(SOURCE / f"{name}.sld", output, [ring], to_sld=True,
                     overwrite=OVERWRITE, png=PNG, log=print, workers=WORKERS)
        print(f"  -> {result.sld}")
        print(f"  {result.frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
