"""The official event mods' files that are not sprites, against the game's own files.

For every file of input_data/9_event_mods/events/<event>/official that is not .sld/.smx
(particle effects, textures, sounds, lighting, AI, texts) it looks for the
file of the same path in the game's folder and says:

  SAME        byte for byte the game's file (the mod changes nothing there)
  NO_GAME     the game has no file at that path (a new file: only used if
              something refers to it, or a path the game no longer reads)
  for .dds    size, format and mip levels in the mod and in the game
  for .json   which keys or list lengths differ from the game's file, and
              texture names the game's file mentions that the mod's does not

Run on the PC (the game is installed here), from new_mandala/mandala:
    .venv/Scripts/python.exe ../experiments/2026-12-04_event_mods_smx_sld/nonsprite_vs_game.py > ../experiments/2026-12-04_event_mods_smx_sld/data/nonsprite_vs_game.txt
"""
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODS = HERE.parents[1] / "input_data" / "9_event_mods" / "events"
GAME = Path("C:/Program Files (x86)/Steam/steamapps/common/AoE2DE")
SKIP = {"info.json", "thumbnail.jpg", "thumbnail.png"}


def dds(path):
    with open(path, "rb") as f:
        h = f.read(148)
    if h[:4] != b"DDS ":
        return "not a DDS"
    height, width = struct.unpack_from("<II", h, 12)
    mips = struct.unpack_from("<I", h, 28)[0]
    fourcc = h[84:88].decode("latin1").strip("\0") or "RGB"
    if fourcc == "DX10":
        fourcc += "/%d" % struct.unpack_from("<I", h, 128)[0]
    return "%dx%d %s mips %d" % (width, height, fourcc, mips)


def load_json(path):
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    try:
        return json.loads(text)
    except Exception:
        return None


def walk(a, b, where, out, limit=12):
    """Differences in shape between two JSON values (keys, list lengths, types)."""
    if len(out) >= limit:
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append("%s: key '%s' only in the game's file" % (where, k))
            elif k not in b:
                out.append("%s: key '%s' only in the mod's file" % (where, k))
            else:
                walk(a[k], b[k], where + "/" + str(k), out, limit)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append("%s: %d entries in the mod, %d in the game" % (where, len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, "%s[%d]" % (where, i), out, limit)
    elif type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        out.append("%s: %s in the mod, %s in the game" % (where, type(a).__name__, type(b).__name__))


def names(value, found):
    if isinstance(value, dict):
        for v in value.values():
            names(v, found)
    elif isinstance(value, list):
        for v in value:
            names(v, found)
    elif isinstance(value, str) and re.search(r"\.(dds|png|json)$|atlas|textures", value, re.I):
        found.add(value)


for event in sorted(p for p in MODS.iterdir() if p.is_dir()):
    official = event / "official"
    if not official.is_dir():
        continue
    for mod in sorted(d for d in official.iterdir() if d.is_dir()):
        files = sorted(p for p in mod.rglob("*") if p.is_file() and p.suffix.lower() not in (".sld", ".smx")
                       and p.name.lower() not in SKIP)
        if not files:
            continue
        print()
        print("## %s | %s" % (event.name, mod.name))
        for p in files:
            rel = p.relative_to(mod)
            g = GAME / rel
            line = "   %-78s " % str(rel).replace("\\", "/")
            if not g.exists():
                extra = dds(p) if p.suffix.lower() == ".dds" else "%d bytes" % p.stat().st_size
                print(line + "NO_GAME  (%s)" % extra)
                continue
            if p.read_bytes() == g.read_bytes():
                print(line + "SAME as the game's")
                continue
            if p.suffix.lower() == ".dds":
                a, b = dds(p), dds(g)
                print(line + ("mod %s | game %s%s" % (a, b, "" if a == b else "   <-- differs")))
            elif p.suffix.lower() == ".json":
                a, b = load_json(p), load_json(g)
                if a is None or b is None:
                    print(line + "could not read as JSON (%s)" % ("mod" if a is None else "game"))
                    continue
                diffs = []
                walk(a, b, "", diffs)
                na, nb = set(), set()
                names(a, na)
                names(b, nb)
                print(line + ("same shape as the game's, other values" if not diffs else "%d shape difference(s)" % len(diffs)))
                for d in diffs[:8]:
                    print("        " + d)
                if nb - na:
                    print("        names in the game's file, not in the mod's: " + ", ".join(sorted(nb - na))[:300])
                if na - nb:
                    print("        names in the mod's file, not in the game's: " + ", ".join(sorted(na - nb))[:300])
            else:
                print(line + "differs (mod %d bytes, game %d bytes)" % (p.stat().st_size, g.stat().st_size))
