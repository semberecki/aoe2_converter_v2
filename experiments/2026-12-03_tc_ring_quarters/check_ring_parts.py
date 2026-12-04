"""Versions 11 to 15 of the town center rings, checked against whole rings and earlier versions.

    .venv/bin/python ../experiments/2026-12-03_tc_ring_quarters/check_ring_parts.py ~/intel/aoe2-mods-ai 13

The second argument is the version, 11 to 15 (11 when left out). Needs the SLD
files of output/5_buildings_walls/town_center_dark/10_tc-dark-ranges-quarters-astra3, of the
version, and of the one it is compared with (SAME_AS: 11 for 12, 13 for 14),
in the mirror. Checks that

* every frame is at most WIDEST pixels wide (the game draws no shadow over 4096);
* main holds everything of version 10's main unchanged (picture, data mask,
  damage), and only ring pixels besides;
* every part holds exactly the ring pixels it should (see EXPECTED: in 11 the
  four parts are disjoint, in 12 they overlap; in 13 and 14 each part is an arc in
  degrees, ARCS, and holds all of it between the columns it is cut at, with
  no dot of the dotted ring cut through), nothing but ring pixels, and
  together the parts are exactly the three whole rings;
* main's part of the 28 tile ring is cut in a column the ring has no pixel in
  (a gap between dots), so no dot is cut through;
* the files that should be the same as an earlier version's are, byte for
  byte (SAME_AS).

Writes out/parts.png (in this folder): the rings coloured by the sprite that
holds them (white where more than one does), a quarter of the size. Delete
out/ when done.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(sys.argv[1]).expanduser()
VERSION = sys.argv[2] if len(sys.argv) > 2 else "11"
sys.path.insert(0, str(ROOT / "new_mandala" / "mandala"))
from mandala import sld                                         # noqa: E402
from mandala.frame import MASK_EMPTY, MASK_SHADOW               # noqa: E402
from mandala.range_ring import ring_pixels, ring_reach          # noqa: E402

VERSIONS = ROOT / "new_mandala" / "output" / "5_buildings_walls" / "town_center_dark"
FOLDERS = {"10": VERSIONS / "10_tc-dark-ranges-quarters-astra3",
           "11": VERSIONS / "11_tc-dark-ranges-upper-left-in-main",
           "12": VERSIONS / "12_tc-dark-ranges-overlap",
           "13": VERSIONS / "13_tc-dark-ranges-overlap-at-joins",
           "14": VERSIONS / "14_tc-dark-ranges-bottom-overlap",
           "15": VERSIONS / "15_tc-dark-ranges-all-that-fits"}
OUT = Path(__file__).resolve().parent / "out"
NAME = "b_dark_town_center_age1_{}_x2.sld"
PARTS = ["main", "center", "front", "back"]
RINGS = {18: 0, 22: 0, 28: 0.06}        # tiles: dash, as town_center_ring_halves.py draws them
CUT = -3216                             # the column main's part of the 28 tile ring starts at
WIDEST = 4092
COLOURS = {"main": (235, 80, 60), "center": (70, 200, 90), "front": (70, 140, 245),
           "back": (245, 195, 50)}

RX, RY = ring_reach(28, 3, 0)
MARGIN = 8
H, W = 2 * (RY + MARGIN), 2 * (RX + MARGIN)     # a canvas around the anchor that holds every ring
AX, AY = RX + MARGIN, RY + MARGIN               # the anchor on it

# the three whole rings, and which ring every pixel belongs to
whole = np.zeros((H, W), bool)
which = np.zeros((H, W), np.int16)
for tiles, dash in RINGS.items():
    rx, ry = ring_reach(tiles, 3, 0)
    pixels = ring_pixels(tiles, 3, 0, dash)
    whole[AY - ry:AY + ry, AX - rx:AX + rx] |= pixels
    which[AY - ry:AY + ry, AX - rx:AX + rx][pixels] = tiles
ys, xs = np.mgrid[0:H, 0:W]
x, y = xs - AX, ys - AY
left, upper = x < 0, y < 0
main_part = left & upper & ((which != 28) | (x >= CUT))
ARCS = {"13": {"main": (45, 225), "back": (-45, 135), "center": (135, 315), "front": (225, 405)},
        "14": {"main": (45, 225), "back": (-90, 135), "center": (135, 315), "front": (180, 360)},
        "15": {"main": (0, 360), "back": (-90, 90), "center": (90, 270), "front": (180, 360)},
        }.get(VERSION)
if ARCS:     # each part an arc in degrees, cut to columns found below from the files
    direction = np.degrees(np.arctan2(-(y + 0.5) / 96, (x + 0.5) / 192))
    EXPECTED = {part: (direction - a) % 360.0 < b - a for part, (a, b) in ARCS.items()}
    del direction
else:                   # where each part's ring pixels lie (within the rings)
    EXPECTED = {
        "11": {"main": main_part,
               "center": left & (~upper | ((which == 28) & (x < CUT))),
               "front": ~left & ~upper,
               "back": ~left & upper},
        "12": {"main": main_part, "center": left, "front": ~left, "back": ~left},
    }[VERSION]
SAME_AS = {"11": {"front": "10", "back": "10"},
           "12": {"main": "11", "center": "10"}, "13": {},
           "14": {"main": "13", "center": "13"}, "15": {"front": "14"}}[VERSION]

problems = []


def check(ok, what):
    print(("ok      " if ok else "PROBLEM ") + what)
    if not ok:
        problems.append(what)


def frame(version, part):
    return sld.slx_frames(FOLDERS[version] / NAME.format(part))[0]


def on_canvas(f, pixels):
    """(h, w) bool of the frame's pixels where ``pixels`` is True, laid on the common canvas."""
    canvas = np.zeros((H, W), bool)
    rows, columns = np.nonzero(pixels)
    rows, columns = rows - f.anchor[1] + AY, columns - f.anchor[0] + AX
    inside = (rows >= 0) & (rows < H) & (columns >= 0) & (columns < W)
    canvas[rows[inside], columns[inside]] = True
    return canvas


def shadow(f):
    return np.all(f.mask == MASK_SHADOW, axis=2)


print(f"version {VERSION}: {FOLDERS[VERSION]}")
frames = {part: frame(VERSION, part) for part in PARTS}
for part, f in frames.items():
    check(f.width <= WIDEST, f"{part}: frame {f.width} x {f.height}, at most {WIDEST} wide")

# main: version 10's main, every pixel unchanged, plus rings
old, new = frame("10", "main"), frames["main"]
dx, dy = new.anchor[0] - old.anchor[0], new.anchor[1] - old.anchor[1]
inner = (slice(dy, dy + old.height), slice(dx, dx + old.width))
check(dx >= 0 and dy >= 0 and new.width - new.anchor[0] >= old.width - old.anchor[0]
      and new.height - new.anchor[1] >= old.height - old.anchor[1],
      "main: version 10's canvas lies inside this one's")
check(np.array_equal(new.image[inner], old.image) and np.array_equal(new.mask[inner], old.mask),
      "main: version 10's picture and data mask unchanged (building, player colour, farms)")
for layer in ("damage", "sld_damage"):
    a, b = getattr(old, layer), getattr(new, layer)
    if a is not None and b is not None:
        check(np.array_equal(b[inner], a), f"main: version 10's {layer} unchanged")
outside = np.ones(new.mask.shape[:2], bool)
outside[inner] = False
drawn = ~np.all(new.mask == MASK_EMPTY, axis=2)
check(not (drawn & outside & ~shadow(new)).any(), "main: nothing but shadow beyond version 10's canvas")

rings = {"main": on_canvas(new, shadow(new) & outside)}
for part in ("center", "front", "back"):
    f = frames[part]
    check(not (~np.all(f.mask == MASK_EMPTY, axis=2) & ~shadow(f)).any(),
          f"{part}: nothing but shadow")
    rings[part] = on_canvas(f, shadow(f))

if ARCS:
    # every ring of a part: all of its arc between the outermost columns the part has of it,
    # and where the dotted ring is cut, no dot cut through (the next column is empty)
    for part in PARTS:
        check(not (rings[part] & ~whole).any(), f"{part}: every shadow pixel is a ring pixel")
        for tiles in RINGS:
            arc = whole & (which == tiles) & EXPECTED[part]
            mine = rings[part] & (which == tiles)
            columns = np.nonzero(mine.any(axis=0))[0]
            first, last = int(columns.min()), int(columns.max())
            share = arc.copy()
            share[:, :first] = False
            share[:, last + 1:] = False
            ends = np.nonzero(arc.any(axis=0))[0]
            cut = [f"at column {c - AX}" for c, limit in ((first, ends.min()), (last, ends.max()))
                   if c != limit]
            check(np.array_equal(mine, share),
                  f"{part}: {tiles} tile ring, all of {ARCS[part][0]} to {ARCS[part][1]} degrees "
                  f"from column {first - AX} to {last - AX}" + (f" (cut {', '.join(cut)})" if cut else ""))
            if RINGS[tiles]:
                check(not arc[:, first - 1].any() and not arc[:, last + 1].any(),
                      f"{part}: no dot of the {tiles} tile ring cut through")
else:
    for part in PARTS:
        check(np.array_equal(rings[part], whole & EXPECTED[part]),
              f"{part}: exactly its share of the rings, nothing else")
together = np.zeros_like(whole)
for part in PARTS:
    together |= rings[part]
check(np.array_equal(together, whole), "the four parts together are exactly the three whole rings")
held = sum(rings[part].astype(np.int8) for part in PARTS)
shared = whole & (held > 1)
print(f"        ring pixels held by more than one sprite: {int(shared.sum())} of {int(whole.sum())}")
for count in (2, 3, 4):
    print(f"        ... by {count} sprites: {int((whole & (held == count)).sum())}")
check(not (whole & (which == 28) & upper)[:, AX + CUT].any(),
      f"the 28 tile ring has no pixel in column {CUT}: main's part cut in a gap")

for part, version in SAME_AS.items():
    same = (hashlib.sha1((FOLDERS[version] / NAME.format(part)).read_bytes()).digest()
            == hashlib.sha1((FOLDERS[VERSION] / NAME.format(part)).read_bytes()).digest())
    check(same, f"{part}: byte for byte version {version}'s file")

# the picture: rings coloured by part (white where shared), the building from main, a quarter
picture = np.full((H, W, 3), 30, np.uint8)
picture[on_canvas(new, drawn & ~shadow(new))] = (150, 150, 150)
picture[on_canvas(new, shadow(new) & ~outside)] = (90, 90, 90)
for part in PARTS:
    picture[rings[part]] = COLOURS[part]
picture[shared] = (255, 255, 255)
small = picture[:H // 4 * 4, :W // 4 * 4].reshape(H // 4, 4, W // 4, 4, 3).max(axis=(1, 3))
image = Image.fromarray(small)
draw = ImageDraw.Draw(image)
for i, (label, colour) in enumerate(list(COLOURS.items()) + [("more than one", (255, 255, 255))]):
    draw.rectangle((12, 12 + 18 * i, 26, 26 + 18 * i), fill=colour)
    draw.text((34, 13 + 18 * i), label, fill=(230, 230, 230))
cut = (AX + CUT) // 4
draw.line((cut, 0, cut, AY // 4), fill=(255, 255, 255))
OUT.mkdir(exist_ok=True)
image.save(OUT / "parts.png")
print(f"\n{len(problems)} problem(s); picture: {OUT / 'parts.png'}")
