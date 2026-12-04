"""Batch D: frames where the official SLD has less than half the shadow of the
SMX copy (or the player colour / picture is missing), per file of batch D.
Run on super from new_mandala/mandala with .venv/bin/python."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from D_check import MODS_D, read, find

def count(m):
    return int((m > 0).sum()) if m is not None else 0

def job(a):
    event, off, oth, unit, action, size = a
    stem = "%s_%s_%s" % (unit, action, size)
    s, m = read(find(event, "official", off, stem)), read(find(event, "zetnus", oth, stem))
    weak_sh = [i for i in range(min(len(s.frames), len(m.frames))) if count(m.frames[i].shadow) > 100 and count(s.frames[i].shadow) < 0.5 * count(m.frames[i].shadow)]
    weak_sh2 = [i for i in range(min(len(s.frames), len(m.frames))) if count(s.frames[i].shadow) > 100 and count(m.frames[i].shadow) < 0.5 * count(s.frames[i].shadow)]
    weak_pl = [i for i in range(min(len(s.frames), len(m.frames))) if count(m.frames[i].player) > 100 and count(s.frames[i].player) < 0.5 * count(m.frames[i].player)]
    return "%-40s %-34s sld-shadow-weak %s | smx-shadow-weak %s | sld-player-weak %s" % (stem, event, weak_sh[:12], weak_sh2[:12], weak_pl[:12])

jobs = [(e, o, t, u, a, z) for e, o, t, u, acts in MODS_D for a in acts for z in ("x1", "x2")]
with ProcessPoolExecutor(32) as pool:
    for line in pool.map(job, jobs):
        print(line)
