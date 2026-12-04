"""Batch B: what the odd last frame of a 16-direction unit file is (481, 961, 721...).
Usage: B_lastframe.py PATH...  Prints frame count and which earlier frame the
last one equals (same anchor-relative pixels and colours), or its box if none."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "smx-converter"))
import smxconv

def key(f):
    ys, xs = np.nonzero(f.alpha)
    return (tuple((xs - f.anchor_x).tolist()), tuple((ys - f.anchor_y).tolist()), f.rgb[f.alpha].tobytes())

for p in sys.argv[1:]:
    s = smxconv.read_sprite(p)
    n = len(s.frames)
    last = s.frames[-1]
    k = key(last)
    same = [i for i in range(n - 1) if key(s.frames[i]) == k]
    ys, xs = np.nonzero(last.alpha)
    box = (xs.min() - last.anchor_x, ys.min() - last.anchor_y, xs.max() - last.anchor_x, ys.max() - last.anchor_y) if len(xs) else None
    print("%-60s n=%d last frame = frame %s  box %s pixels %d" % (Path(p).name + " " + Path(p).parts[-6][:22] if "input_data" in p else Path(p).name + " game", n, same[:5], box, int(last.alpha.sum())))
