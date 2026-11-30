r"""See-through interface panels: the game's panel pictures -> the same, more transparent.

``input_data/panels/afri`` holds the African panels made see-through by hand
(in Photoshop) from the originals in ``input_data/panels/org/AFRI``. Comparing
the two, every panel got the same change in transparency, which this script
applies to the other cultures:

    command-panel_collapsed, command-panel_extended, map-panel, menu-panel,
    single-selection-panel      opacity 50%: alpha a -> round(a * 128 / 255)
    topbar, bottombar           opacity 25%: alpha a -> round(a * 64 / 255)
                                (opaque in most cultures, so 255 -> 64)

    map-panel                   the black diamond under the minimap stays
                                fully opaque (KEEP_MINIMAP_OPAQUE)

Fully transparent pixels get the colour black, as in the hand-made files.
The colours of all other pixels are not changed.

The hand-made AFRI panels also have parts cut out (the parchment and the round
button wells of the map panel, the top edge of the single-selection panel, most
of the extended command panel's background). Those depend on each culture's
drawing and are not made here.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\panel_transparency.py

or open it in the editor and press Run. Put a # in front of the cultures or
files you do not want. For every culture this writes OUTPUT/<CULTURE>/<file>.png.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "panels" / "org"   # <CULTURE>/<file>.png
OUTPUT = PROJECT.parent / "output" / "panels"

CULTURES = [
    "ANDE",
    "GREEK",
    "MACEDONIAN",
    "NORD",
    "PERSIAN",
    "PURU",
    "THRACIAN",
]
FILES = {               # file -> opacity, out of 255 (Photoshop's 50% is 128, 25% is 64)
    "bottombar": 64,
    "command-panel_collapsed": 128,
    "command-panel_extended": 128,
    "map-panel": 128,
    "menu-panel": 128,
    "single-selection-panel": 128,
    "topbar": 64,
}
KEEP_MINIMAP_OPAQUE = True      # the map panel's black diamond keeps its full alpha
MINIMAP_CENTRE = (479, 223)     # a pixel inside the diamond, the same in every culture
MINIMAP_DARKEST = 15            # the diamond: opaque pixels no brighter than this, joined to the centre


def minimap_diamond(rgba: np.ndarray) -> np.ndarray:
    """The black diamond under the minimap: the opaque near-black pixels joined to its centre."""
    dark = (rgba[..., :3].max(axis=2) <= MINIMAP_DARKEST) & (rgba[..., 3] == 255)
    mask = Image.fromarray(np.where(dark, 255, 0).astype(np.uint8)).copy()  # fromarray's image is read-only
    if mask.getpixel(MINIMAP_CENTRE) != 255:
        raise ValueError(f"the minimap centre {MINIMAP_CENTRE} is not black")
    ImageDraw.floodfill(mask, MINIMAP_CENTRE, 128)
    return np.asarray(mask) == 128


def see_through(img: Image.Image, opacity: int, keep: np.ndarray = None) -> Image.Image:
    """Multiply the alpha by opacity / 255, rounded as Photoshop does; pixels in keep stay as they are."""
    rgba = np.array(img.convert("RGBA"))
    alpha = rgba[..., 3].astype(np.uint32)
    new = ((alpha * opacity + 127) // 255).astype(np.uint8)
    if keep is not None:
        new[keep] = rgba[..., 3][keep]
    rgba[..., 3] = new
    rgba[new == 0, :3] = 0
    return Image.fromarray(rgba)


def main():
    for culture in CULTURES:
        out = OUTPUT / culture
        out.mkdir(parents=True, exist_ok=True)
        for name, opacity in FILES.items():
            img = Image.open(SOURCE / culture / f"{name}.png")
            keep = None
            if name == "map-panel" and KEEP_MINIMAP_OPAQUE:
                keep = minimap_diamond(np.asarray(img.convert("RGBA")))
            see_through(img, opacity, keep).save(out / f"{name}.png")
            kept = f", {keep.sum()} minimap pixels kept opaque" if keep is not None else ""
            print(f"{culture}/{name}.png  opacity {opacity}/255{kept}")
    print(f"written to {OUTPUT}")


if __name__ == "__main__":
    main()
