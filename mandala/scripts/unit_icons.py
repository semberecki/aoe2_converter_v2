r"""Icons above units: the game's SLD files -> SLD files with an icon on every frame.

Monks get folded hands, monks who carry a relic a sun, and the boar, the
rhino and the elephant a picture of themselves.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\unit_icons.py

or open it in the editor and press Run. Put a # in front of the groups you do
not want. Every group is a folder of the game's SLD files, the files in it
that get an icon, and the icon.

For every group this is written to OUTPUT/<group's folder>:

    <name>.sld      the file for the game
    <name>/         the frames with the icon, as an SLX project
    org/<name>/     the frames as they came out of the game's SLD, as an SLX project

An icon is a PNG file, see-through around the icon. Pure blue (0,0,255) in it
- the sleeves of the folded hands, the rim of the sun - becomes the player's
colour.
"""
import re
import time
from pathlib import Path

from mandala import Icon, run

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data"
OUTPUT = PROJECT.parent / "output"
ICONS = PROJECT / "icons"

# An icon: its file, how many pixels wide it is drawn (the height follows;
# None = as large as it is in the file), and how many pixels above the unit's
# anchor its top edge is. Sizes and places are the old tool's.
HANDS = Icon(ICONS / "folded-hands.256x247_blue.png", width=62, top=182)                # 62 x 60
SUN = Icon(ICONS / "0001_no_alpha3_cropped_borderize_alpha255.png", width=None, top=250)    # 120 x 120
BOAR = Icon(ICONS / "5896_floink_contour2_0.png", width=84, top=182)                    # 84 x 84
RHINO = Icon(ICONS / "rhinoceros.256x168_contour1.png", width=76, top=182)              # 76 x 50
ELEPHANT = Icon(ICONS / "elephant.256x178_contour1.png", width=80, top=182)             # 80 x 56

GROUPS = [
    # (folder in SOURCE and in OUTPUT, which of its .sld files, the icon)
    # monks, priests, the priestess and the warrior priest without a relic ...
    ("priests", r"u_\w+_(idle|attack|walk|task)[AB]?_x2", HANDS),
    # ... and with one
    ("priests", r"u_\w+_carry(idle|walk)[AB]?_x2", SUN),
    # animals worth finding; dying and dead ones get no icon
    ("animals", r"a_hunt_boar_(idle|attack|run|walk)[AB]_x2", BOAR),
    ("animals", r"a_hunt_rhino_(idle|attack|run|walk)[AB]_x2", RHINO),
    ("animals", r"a_hunt_elephant_(idle|attack|run|walk)[AB]_x2", ELEPHANT),
]

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes to share the frames out between: None = one a core
                        # (up to 32), 1 = no other processes. The result is the same.
# -------------------------------------------------------------------------


def sources(folder, pattern):
    """The .sld files of a folder whose names fit the pattern, in the order of their names."""
    return sorted(path for path in (SOURCE / folder).glob("*.sld")
                  if re.fullmatch(pattern, path.stem))


def main(groups=GROUPS, output=OUTPUT):
    started = time.perf_counter()
    done = frames = 0
    for folder, pattern, icon in groups:
        for source in sources(folder, pattern):
            # SLD -> SLX, the icon on every frame, SLX -> SLD
            result = run(source, output / folder, [icon], to_sld=True, overwrite=OVERWRITE,
                         png=PNG, log=print, workers=WORKERS)
            print(f"  -> {result.sld}")
            done += 1
            frames += result.frames
    print(f"{done} animations, {frames} frames in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
