r"""See-through interface panels: the game's panel pictures -> the same at half opacity.

``input_data/1_interface/panels/ande-ref/ANDE`` holds the Andean panels made see-through by
hand (in Photoshop) from the originals in ``input_data/1_interface/panels/org/ANDE``.
Every one of them got the same change, which this script applies to the other
cultures:

    alpha a -> round(a * 128 / 255)     Photoshop's 50% opacity; opaque 255 -> 128
    fully transparent pixels -> black   the colours of all other pixels stay

to the panels, the top and bottom bars, and the resource panel, which is
written as ``resource-panel-disabled.png``. For ANDE the result holds the same
pixels as the reference (the files differ only in what Photoshop writes into
them besides the pixels: colour profile, EXIF and XMP); the script compares
the two when a culture has a reference folder.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\panel_transparency.py

or open it in the editor and press Run. Put a # in front of the cultures or
files you do not want. For every culture this writes OUTPUT/<CULTURE>/<file>.png.
"""
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "1_interface" / "panels" / "org"        # <CULTURE>/<file>.png
REFERENCE = PROJECT.parent / "input_data" / "1_interface" / "panels" / "ande-ref"  # hand-made results, if any
OUTPUT = PROJECT.parent / "output" / "1_interface" / "panels"

CULTURES = [
    "ANDE",             # has a reference: checked against it
    "GREEK",
    "MACEDONIAN",
    "NORD",
    "PERSIAN",
    "PURU",
    "THRACIAN",
]
FILES = {               # the game's file -> the file written
    "bottombar.png": "bottombar.png",
    "command-panel_collapsed.png": "command-panel_collapsed.png",
    "command-panel_extended.png": "command-panel_extended.png",
    "map-panel.png": "map-panel.png",
    "menu-panel.png": "menu-panel.png",
    "resource-panel.png": "resource-panel-disabled.png",
    "single-selection-panel.png": "single-selection-panel.png",
    "topbar.png": "topbar.png",
}
OPACITY = 128           # out of 255: Photoshop's 50%


def see_through(img: Image.Image, opacity: int = OPACITY) -> Image.Image:
    """Multiply the alpha by opacity / 255, rounded as Photoshop does; fully transparent pixels black."""
    rgba = np.array(img.convert("RGBA"))
    alpha = rgba[..., 3].astype(np.uint32)
    new = ((alpha * opacity + 127) // 255).astype(np.uint8)
    rgba[..., 3] = new
    rgba[new == 0, :3] = 0
    return Image.fromarray(rgba)


def differing_pixels(a: Image.Image, b: Image.Image) -> int:
    """How many pixels differ in colour or alpha; -1 if the sizes differ."""
    a = np.asarray(a.convert("RGBA"))
    b = np.asarray(b.convert("RGBA"))
    if a.shape != b.shape:
        return -1
    return int(np.count_nonzero((a != b).any(axis=2)))


def main():
    for culture in CULTURES:
        out = OUTPUT / culture
        out.mkdir(parents=True, exist_ok=True)
        for source, target in FILES.items():
            result = see_through(Image.open(SOURCE / culture / source))
            result.save(out / target)
            note = ""
            reference = REFERENCE / culture / target
            if reference.exists():
                n = differing_pixels(result, Image.open(reference))
                note = ("  = reference" if n == 0 else
                        "  REFERENCE HAS ANOTHER SIZE" if n < 0 else
                        f"  {n} pixels differ from the reference")
            print(f"{culture}/{target}{note}")
    print(f"written to {OUTPUT}")


if __name__ == "__main__":
    main()
