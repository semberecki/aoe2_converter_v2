"""Where the game puts the parts of the Dark Age town center, from its data file.

    python tc_annexes.py [path to empires2_x2_p1.dat]

(Run on the PC, where the game is installed; on super, copy the data file
into the mirror first and give its path.) Prints the graphics of the four
parts (main, center, front, back), the units that show them, and the table
of annexes of the town center: the unit and its place in tiles from the town
center. On screen (x2 graphics) a place (x, y) is (x + y) * 96 pixels to the
right and (y - x) * 48 down; with that sign "front" lies lowest, which is
what the game showed (front stays on screen longest when the town center
scrolls out at the top).

Found 2026-12-03: unit 109 (the town center) shows "back" and has the annexes
618 main (1, -1), 619 center (-0.5, 0.5), 620 front (-1, 1) and 890 (-1, 1):
main 96 px above the town center, center 48 px below, front 96 px below, all
on the same column. Each part's graphic draws its own sprite moved back by as
much (a delta of "itself" at y +48 for main, -24 for center, -48 for front,
in x1 pixels; 360 at +50 in main is another graphic), so all four sprites
are drawn at the town center's place, with one anchor - they line up only
so. The annex's own place counts for when the game drops a part: tried in
the game (versions 5 to 7 in output/5_buildings_walls/town_center_dark), front stays longest
when the town center scrolls out at the top, then center, then back; by
these numbers main leaves first.
"""
import re
import struct
import sys
import zlib
from pathlib import Path

DATA = Path(sys.argv[1] if len(sys.argv) > 1 else
            r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\dat"
            r"\empires2_x2_p1.dat")
MARK = b"`\n"
PARTS = ["main", "center", "front", "back"]
TYPES = {10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90}

data = zlib.decompress(DATA.read_bytes(), -15)
print(data[:8].rstrip(b"\0").decode(), DATA)

# a graphic record: name, file name, particle effect name (MARK, length, text each), then
# the sprite number (int32), ... and further on its id; found as genie.graphics does
graphics = {}
for part in PARTS:
    name = f"b_dark_town_center_age1_{part}_x1".encode()
    match = re.search(re.escape(MARK + struct.pack("<H", len(name)) + name + MARK), data)
    p = match.end() - 2
    length, = struct.unpack_from("<H", data, p + 2)
    p += 4 + length + 4 + 3 + 2 + 1 + 8
    deltas, = struct.unpack_from("<H", data, p)
    p += 2 + 7 + 4 + 12 + 1
    graphics[part], = struct.unpack_from("<h", data, p)
    p += 4
    # a delta: graphic (int16, -1 = the graphic's own sprite), two padding fields, x, y (int16,
    # x1 pixels), angle, padding: 16 bytes
    shown = []
    for k in range(deltas):
        graphic, _pad, _ptr, x, y, _angle, _pad2 = struct.unpack_from("<hhihhhh", data, p + 16 * k)
        shown.append(f"{'itself' if graphic == -1 else graphic} at ({x}, {y})")
    print(f"graphic {graphics[part]:5d}  {name.decode()}  deltas: {', '.join(shown)}")

# the units: type byte, id (int16), two int32, class (int16), standing graphics (int16 x2)
units = {}
for part, number in graphics.items():
    for match in re.finditer(re.escape(struct.pack("<h", number)), data):
        p = match.start() - 12
        if p < 1 or data[p - 1] not in TYPES:
            continue
        unit, = struct.unpack_from("<h", data, p)
        if 0 <= unit < 3000:
            units.setdefault(unit, part)
for unit, part in sorted(units.items()):
    print(f"unit {unit:5d} shows {part}")

# the annexes: four (unit id int16, x float, y float) in a row, in the town center's record
rows = set()
for unit in units:
    for match in re.finditer(re.escape(struct.pack("<h", unit)), data):
        for k in range(4):
            first = match.start() - 10 * k
            row = tuple(struct.unpack_from("<hff", data, first + 10 * j) for j in range(4))
            if (len({a for a, _x, _y in row if a in units}) >= 2      # two different parts at least
                    and all(-1 <= a < 3000 and abs(x) < 20 and abs(y) < 20 for a, x, y in row)):
                rows.add(row)
print(f"\n{len(rows)} different annex table(s) (each civilization has its own copy):")
for row in sorted(rows):
    for unit, x, y in row:
        print(f"    unit {unit:5d} {units.get(unit, '-'):6s} at ({x:5.2f}, {y:5.2f}) tiles: "
              f"{(x + y) * 96:+5.0f} px right, {(y - x) * 48:+5.0f} px down")
