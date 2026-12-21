r"""Which units shoot each projectile graphic (p_*) of the game.

For every p_*_x1.sld of the game's graphics folder:
  graphic ids of that file (mandala.genie.graphics)
  -> projectile units (type 60, class 11) standing with that graphic
  -> units whose projectile (or secondary projectile) is one of those.

It is a search in the data file, as genie.attacks is, not a parse: a hit is
kept only where the values around it make sense.

    mandala\.venv\Scripts\python.exe experiments\2026-12-13_projectile_users\projectile_users.py [mod graphics folder]

With a mod's graphics folder given, each projectile is marked "in the mod" or not.
"""
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "mandala"))
from mandala import genie  # noqa: E402

GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common")
DAT = GAME / "dat" / "empires2_x2_p1.dat"
GRAPHICS = GAME / "drs" / "graphics"
ENDINGS = ("_shadow", "_decay")         # not flown by themselves


def last_name(data, at):
    names = re.findall(rb"`\n..([A-Za-z0-9_ ()\-',.]{3,40})", data[max(0, at - 1500):at], re.S)
    return names[-1].decode("latin-1") if names else "?"


def projectile_units(data, graphic_id):
    """{unit id: name} of the type-60 units of class 11 standing with the graphic."""
    found = {}
    pattern = b"\x3c(..)" + b"." * 8 + b"\x0b\x00" + re.escape(struct.pack("<h", graphic_id))
    for match in re.finditer(pattern, data, re.S):
        number, = struct.unpack("<h", match.group(1))
        if number < 0:
            continue
        after = re.search(rb"`\n(..)([A-Za-z0-9_ ()\-',.]{2,40})", data[match.end():match.end() + 700], re.S)
        found[number] = after.group(2).decode("latin-1") if after else "?"
    return found


def shooters(data, projectile):
    """Names of the units whose projectile is that unit (primary, then secondary)."""
    first, second = set(), set()
    key = struct.pack("<h", projectile)
    for match in re.finditer(re.escape(key), data):
        q = match.start()
        if q < 16:
            continue
        # primary: max range, blast, reload (floats), projectile, accuracy, break-off, frame delay
        max_range, _blast, reload_time = struct.unpack_from("<fff", data, q - 12)
        accuracy, = struct.unpack_from("<h", data, q + 2)
        frame_delay, = struct.unpack_from("<h", data, q + 5)
        min_range, = struct.unpack_from("<f", data, q + 20)
        if (0 < max_range <= 30 and 0.1 <= reload_time <= 30 and 0 <= accuracy <= 100
                and 0 <= frame_delay <= 200 and 0 <= min_range <= 20):
            first.add(last_name(data, q))
            continue
        # secondary: total projectiles (float), max (byte), spawning area (3 floats), unit (int32)
        if data[q + 2:q + 4] != b"\0\0" or q < 20:
            continue
        total, = struct.unpack_from("<f", data, q - 17)
        most = data[q - 13]
        area = struct.unpack_from("<fff", data, q - 12)
        if 1 <= total <= 60 and total == int(total) and 1 <= most <= 60 and all(0 <= a <= 10 for a in area):
            second.add(last_name(data, q))
    return first, second


def main(argv):
    data = genie.load(DAT)
    mod = {p.stem for p in Path(argv[0]).glob("*_x1.sld")} if argv else set()
    print(f"{DAT.name}: {genie.version(data)}")
    for path in sorted(GRAPHICS.glob("p_*_x1.sld")):
        file = path.stem
        if file[:-3].endswith(ENDINGS):
            continue
        units = {}
        for graphic in genie.graphics(data, file):
            units.update(projectile_units(data, graphic.id))
        first, second = set(), set()
        for number in units:
            a, b = shooters(data, number)
            first |= a
            second |= b
        mark = "  [in the mod]" if file in mod else ""
        print(f"\n{file[:-3]}{mark}")
        print("  projectile units: " + (", ".join(f"{n} {name}" for n, name in sorted(units.items())) or "none"))
        print("  shot by: " + (", ".join(sorted(first)) or "nobody found"))
        if second - first:
            print("  as extra projectile: " + ", ".join(sorted(second - first)))


if __name__ == "__main__":
    main(sys.argv[1:])
