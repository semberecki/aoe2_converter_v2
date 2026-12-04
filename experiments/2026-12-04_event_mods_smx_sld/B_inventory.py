"""Batch B: which graphics files each side of a mod pair has, with frame counts,
and the game's frame count. Usage: B_inventory.py EVENT_SUBSTRING..."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
import smxconv
MODS = ROOT / "input_data" / "9_event_mods" / "events"
GAME = HERE / "data" / "game"

def nframes(p):
    try:
        return len(smxconv.read_sprite(p).frames)
    except Exception as e:
        return "ERR %s" % type(e).__name__

for ev in sorted(MODS.iterdir()):
    if not any(s in ev.name for s in sys.argv[1:]):
        continue
    for side in sorted(ev.iterdir()):
        for mod in sorted(side.iterdir()):
            files = sorted(p for p in mod.rglob("*") if p.suffix.lower() in (".smx", ".sld"))
            if not files:
                continue
            print("##", ev.name, "|", side.name, "|", mod.name, len(files))
            for p in files:
                g = GAME / (p.stem.lower() + ".sld")
                gm = [x for x in GAME.iterdir() if x.name.lower() == p.stem.lower() + ".sld"]
                print("  %-36s %8d %6s  game %s" % (p.name, p.stat().st_size, nframes(p), nframes(gm[0]) if gm else "-"))
