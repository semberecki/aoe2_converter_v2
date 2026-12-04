r"""Short tooltips: a mod that cuts the game's long help tooltips down to their title.

    .venv\Scripts\python.exe scripts\short_tooltips_mod.py

Until now the user edited the game's own resources\en\strings\key-value\
key-value-strings-utf8.txt by hand after every patch (the copies _org..._org6
and _mod..._mod6 beside it): the same buttons' tooltips each time, cut to
their bold first line - "<b>Diplomacy<b>\nChange your diplomatic stance ..."
becomes "<b>Diplomacy<b>" - and two blanked. The blanked two are left out
here (see the end of SHORTEN): with them the game crashed on quitting.

The game has a file meant for this: key-value-modded-strings-utf8.txt. A mod
that carries it changes only the strings listed in it; everything else comes
from the game's file of the day ("copy only the strings you wish to modify
into this file", says the game's own copy). So the mod holds 16 lines and
keeps working after patches, as long as the game keeps these numbers.

The texts are taken from the game's current file: TITLE keeps the text before
the first line break. Run the script again after a patch only if one of those
titles changed (it prints any string it no longer finds, and the whole list).
Written to OUTPUT/NAME with an info.json; English only (the English file is
also the game's fallback for every other language).
"""
import json
import sys
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
GAME_STRINGS = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE"
                    r"\resources\en\strings\key-value\key-value-strings-utf8.txt")
STRINGS_FILE = Path("resources") / "en" / "strings" / "key-value" / "key-value-modded-strings-utf8.txt"
OUTPUT = PROJECT.parent / "output" / "1_interface" / "short_tooltips"
NAME = "[sempire] short tooltips v2"        # the folder and the title in the game

TITLE = object()                            # keep only the first line (the bold title)

SHORTEN = {
    # cut in every hand-edited copy (_mod ... _mod6)
    4914: TITLE,                # Diplomacy
    4915: TITLE,                # Menu
    4940: TITLE,                # Signal Allies
    41050: TITLE,               # Normal Mini-map
    41051: TITLE,               # Combat Mini-map
    41053: TITLE,               # Economic Mini-map
    41101: TITLE,               # Technology Tree
    41108: TITLE,               # Idle Villager
    300184: TITLE,              # Mini-map
    300185: TITLE,              # Global Queue
    300186: TITLE,              # Objectives
    300187: "Options",          # "Options\nClick to open ..." (the copies had "Options.", the cut's leftover)
    300289: TITLE,              # Chat
    # cut in the earlier copies only (dropped from the later ones)
    300177: TITLE,              # Control Group Icons (_mod ... _mod5)
    41115: TITLE,               # Town Center, "Go to Town Center." (_mod ... _mod3)
    40048: "Toggle Mini-map",   # "Toggle Mini-map terrain filter. Full Terrain, ..." (_mod, _mod2)
    # Blanked in the copies, left out here: the first version also had 300190 "" ("Show player
    # tech progress panels", every copy) and 170068 "" ("Click to open the Options menu.",
    # _mod ... _mod3), and the game crashed on quitting in 3 of 4 launches with it (2026-12-02).
    # Empty strings work in the game's own file but are the suspects in this one.
}

DESCRIPTION = ("Cuts the long help texts off the interface tooltips and keeps only their title: "
               "Diplomacy, Menu, Signal Allies, the three mini-map modes, Technology Tree, Idle Villager, "
               "Town Center, Mini-map, Global Queue, Objectives, Options, Chat and the control group icons, "
               "and \"Toggle Mini-map\" for the terrain filter. Only these 16 strings are replaced "
               "(key-value-modded-strings-utf8.txt), so the mod keeps working after game patches. English. "
               "v2 (2026-12-02): no empty strings (the first version blanked two and the game crashed "
               "on quitting).")
# -------------------------------------------------------------------------

LINE = re.compile(r'^(\S+)\s+"(.*)"\s*$')
BREAK = "\\n"                               # a line break as the strings file writes it


def read_strings(path):
    """{id: text} of a key-value strings file, texts as written (escapes kept)."""
    strings = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        found = LINE.match(line)
        if found and not line.startswith("//"):
            strings[found.group(1)] = found.group(2)
    return strings


def shortened(game):
    """[(id, game text, new text)] for the SHORTEN strings the game still has; the missing ids."""
    rows, missing = [], []
    for key, rule in SHORTEN.items():
        text = game.get(str(key))
        if text is None:
            missing.append(key)
            continue
        rows.append((key, text, text.split(BREAK)[0] if rule is TITLE else rule))
    return rows, missing


def main():
    game = read_strings(GAME_STRINGS)
    rows, missing = shortened(game)
    folder = OUTPUT / NAME
    target = folder / STRINGS_FILE
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = ["// %s: these strings replace the game's own; all others stay." % NAME,
             "// Made by new_mandala/mandala/scripts/short_tooltips_mod.py.", ""]
    lines += ['%d "%s"' % (key, new) for key, _, new in sorted(rows)]
    target.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))     # LF, no BOM, as the game's files
    info = {"Author": "Unpublished", "CacheStatus": 0, "Description": DESCRIPTION, "Title": NAME}
    modinfo.write(folder / "info.json", info, compact=True)

    for key, old, new in rows:
        note = "  (already short in the game's file)" if old == new else ""
        print("%7d  %-28s <- %s%s" % (key, '"%s"' % new, old[:70] + ("..." if len(old) > 70 else ""), note))
    if missing:
        print("not in the game's file any more:", ", ".join(map(str, missing)))
    print("%d strings -> %s" % (len(rows), target))


if __name__ == "__main__":
    main()
