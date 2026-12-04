"""Batch B: per-frame numbers of the files called STEM in one event and the game's.
Usage: B_frames.py STEM EVENT [step]
Prints per frame: box of the drawn picture relative to the anchor (x0,y0,x1,y1),
main pixels, player pixels, shadow pixels, mean RGB."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
import smxconv
MODS = ROOT / "input_data" / "9_event_mods" / "events"
GAME = HERE / "data" / "game"
stem, event = sys.argv[1].lower(), sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
paths = [p for p in sorted(MODS.rglob("*")) if p.stem.lower() == stem and p.suffix.lower() in (".smx", ".sld") and event.lower() in str(p).lower()]
paths += [p for p in GAME.iterdir() if p.name.lower() == stem + ".sld"]
sprites = [(p.parts[-6] if "event_mods" in str(p) else "game", smxconv.read_sprite(p)) for p in paths]
def desc(f):
    a = f.alpha
    if not a.any():
        n = 0; box = "-"
    else:
        ys, xs = np.nonzero(a)
        box = "%d,%d,%d,%d" % (xs.min() - f.anchor_x, ys.min() - f.anchor_y, xs.max() - f.anchor_x, ys.max() - f.anchor_y)
        n = int(a.sum())
    pl = int(((f.player if f.player is not None else 0) > 0).sum()) if f.player is not None else 0
    sh = int((f.shadow > 0).sum()) if f.shadow is not None else 0
    rgb = f.rgb[a].mean(0).astype(int).tolist() if a.any() else "-"
    return "%-20s n%6d pl%5d sh%5d %s" % (box, n, pl, sh, rgb)
print("files:", [(s, len(sp.frames)) for s, sp in sprites])
N = max(len(sp.frames) for _, sp in sprites)
for i in range(0, N, step):
    print("%4d" % i, " | ".join((desc(sp.frames[i]) if i < len(sp.frames) else "-") for _, sp in sprites))
