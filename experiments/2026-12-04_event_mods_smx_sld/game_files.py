"""Which of the game's graphics the event mods replace, and their siblings.

Reads input_data/9_event_mods/events (every .smx and .sld under drs/graphics) and the
game's graphics folder, and writes two lists next to this script:

  game_listing.txt   every file of the game's graphics folder: size, name
  game_wanted.txt    the files worth copying to super: each replaced file
                     and the other files of the same unit (same name up to
                     the action), x1 and x2

Run on the PC:  .venv/Scripts/python.exe ../experiments/2026-12-04_event_mods_smx_sld/game_files.py
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODS = ROOT / "input_data" / "9_event_mods" / "events"
GAME = Path("C:/Program Files (x86)/Steam/steamapps/common/AoE2DE/resources/_common/drs/graphics")

names = sorted(os.listdir(GAME))
with open(HERE / "game_listing.txt", "w") as out:
    for n in names:
        out.write("%d\t%s\n" % ((GAME / n).stat().st_size, n))
lower = {n.lower(): n for n in names}

stems = set()
for p in MODS.rglob("*"):
    if p.suffix.lower() in (".smx", ".sld") and "graphics" in [x.lower() for x in p.parts]:
        stems.add(p.stem.lower())
prefixes = set()
for s in stems:
    parts = s.split("_")
    if parts[-1] in ("x1", "x2"):
        parts = parts[:-1]
    base = "_".join(parts[:-1]) + "_" if len(parts) > 3 else "_".join(parts)
    prefixes.add(base)
wanted = sorted(n for l, n in lower.items() if l.endswith(".sld") and any(l.startswith(p) for p in prefixes))
missing = sorted(s for s in stems if s + ".sld" not in lower)
with open(HERE / "game_wanted.txt", "w", newline="\n") as out:      # read by tar: no \r\n
    out.write("\n".join(wanted) + "\n")
size = sum((GAME / n).stat().st_size for n in wanted)
print(len(stems), "replaced names,", len(prefixes), "prefixes,", len(wanted), "game files, %.1f GB" % (size / 1e9))
print("replaced names the game does not have:", missing)
