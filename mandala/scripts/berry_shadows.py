r"""Berry bushes at half their size on a dark tile: the game's SLD files -> SLD files.

The old mandala's berries (``process_bush_scale`` in ``main_aoe1conv_pil.py``,
the "[sempire] berries dark 50 210" mod): every bush drawn at 0.50 of its size
around its anchor (``Scale``, see "Larger units" in the README), then a shadow
over the whole tile it stands on (``TileShadow``), so the bushes stand out
against the grass and the tile they block shows. The shadow is (210, 0, 210) in
the picture, darkness 45 - the "50" and "210" of the mod's name.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\berry_shadows.py

or open it in the editor and press Run. Put a # in front of the kinds or
stages you do not want.

For every file this is written to OUTPUT:

    <name>.sld      the file for the game
    <name>/         the smaller frames with the dark tile, as an SLX project
    org/<name>/     the frames as they came out of the game's SLD, as an SLX project
"""
import time
from pathlib import Path

from mandala import TileShadow, run
from mandala.scale import Scale

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE"
              r"\resources\_common\drs\graphics")       # the game's .sld files
OUTPUT = PROJECT.parent / "output" / "berries"

KINDS = [
    "bush",             # the berry bush
    "fruit",            # the fruit bush
    "papaya",
    "pineapple",
]
STAGES = [
    "",                 # full
    "_66",              # two thirds left
    "_33",              # one third left
]
# Kinds drawn with another kind's pictures. The old mod gave the papaya and the
# pineapple the berry bush's; leave this empty for the game's own pictures.
PICTURES_OF = {
    "papaya": "bush",
    "pineapple": "bush",
}

FACTOR = 0.5            # how large the bushes are drawn: 0.5 = half their size, as
                        # the old mod; 1 leaves them as large as the game's
DARKNESS = 45           # of the shadow, 0-255 (255 = black); the old mod's: 45
SIZE = 1                # tiles along each side of the shadow
PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = 1             # processes to share the frames out between: four frames a
                        # file are done sooner in this one. The result is the same.
# -------------------------------------------------------------------------


def files(kinds=KINDS, stages=STAGES):
    """(name of the result, name of the game's file it is made from)."""
    return [(f"n_forage_{kind}{stage}_x2", f"n_forage_{PICTURES_OF.get(kind, kind)}{stage}_x2")
            for kind in kinds for stage in stages]


def main(output=OUTPUT):
    operations = ([Scale(FACTOR)] if FACTOR != 1 else []) + [TileShadow(SIZE, DARKNESS)]
    for name, source in files():
        started = time.perf_counter()
        # SLD -> SLX, every frame smaller and on a dark tile, SLX -> SLD
        result = run(SOURCE / f"{source}.sld", output, operations, to_sld=True,
                     overwrite=OVERWRITE, png=PNG, log=print, workers=WORKERS,
                     name=name)
        print(f"  -> {result.sld}")
        print(f"  {result.frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
