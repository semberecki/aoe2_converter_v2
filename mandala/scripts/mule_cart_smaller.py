r"""The mule cart three quarters of its size: the game's SLD files -> SLD files.

Every frame of every mule cart file - the cart standing, walking, dying and
decaying, and its foundation, destruction and rubble - is drawn at 0.75 of
its size around its anchor (``Scale``, see "Larger units" in the README), so
it stands where it stood. None of these files has a damage mask, so all of
them can be scaled.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\mule_cart_smaller.py

Names of files after it (without ``.sld``) run only those. For every file this
is written to OUTPUT, named as the game's file:

    <name>.sld      the file for the game
    <name>/         the scaled frames, as an SLX project
    org/<name>/     the frames as they came out of the game's SLD, as an SLX project
"""
import sys
import time
from pathlib import Path

from mandala import run
from mandala.scale import Scale

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "4_units_animals" / "mule_cart"    # the game's .sld files
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "mule_cart"

FACTOR = 0.75           # how large the cart is drawn: 0.75 = three quarters of its size
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def main(names=None, output=OUTPUT):
    files = ([SOURCE / f"{name}.sld" for name in names] if names
             else sorted(SOURCE.glob("*.sld")))
    if not files:
        sys.exit(f"no .sld files in {SOURCE}")
    smaller = Scale(FACTOR)
    started_all = time.perf_counter()
    for file in files:
        started = time.perf_counter()
        # SLD -> SLX, every frame scaled, SLX -> SLD
        result = run(file, output, [smaller], to_sld=True, overwrite=OVERWRITE, png=PNG,
                     log=print, workers=WORKERS)
        print(f"  -> {result.sld}")
        print(f"  {result.frames} frames in {time.perf_counter() - started:.1f} s")
    print(f"{len(files)} files in {time.perf_counter() - started_all:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
