import sys
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.argv = sys.argv[:2]
import importlib.util
spec = importlib.util.spec_from_file_location("sv", ROOT / "new_mandala/experiments/2026-12-01_villager_event/shadow_variant.py")
import numpy as np, smxconv
# reuse parse() and frames_of() without running the survey at import: copy them
src = (ROOT / "new_mandala/experiments/2026-12-01_villager_event/shadow_variant.py").read_text().split("SRC = ROOT")[0]
ns = {"__name__": "x", "sys": sys}
exec(src, ns)
parse, frames_of = ns["parse"], ns["frames_of"]
SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
H = SRC / "[sempire] sld 94072_Villager Event - Herdable Stew/resources/_common/drs/graphics"
game = smxconv.read_sprite(SRC / "game/a_herd_cow_brown_deathA_x2.sld").frames
stats = {True: [0, 0, 0, []], False: [0, 0, 0, []]}
for idx, (buf, at) in enumerate(frames_of(H / "smx/a_herd_cow_brown_deathA_x2.smx")):
    if idx % 45 == 44 or idx % 3:
        continue
    g = game[idx]
    for way in (True, False):
        r = parse(buf, at, way)
        if r is None:
            continue
        a, hx, hy = r[0], r[1], r[2]
        h, w = a.shape
        y0, x0 = g.anchor_y - hy, g.anchor_x - hx
        gs = g.shadow[y0:y0 + h, x0:x0 + w].astype(int)
        free = ~g.alpha[y0:y0 + h, x0:x0 + w]
        s = stats[way]
        s[0] += ((a > 0) & (gs > 0) & free).sum(); s[1] += ((a > 0) & (gs == 0) & free).sum(); s[2] += ((a == 0) & (gs > 0) & free).sum()
        s[3].append(np.abs(a.astype(int) - gs)[(a > 0) & (gs > 0) & free])
        # outside the layer: game shadow pixels the layer cannot hold
for way, s in stats.items():
    d = np.concatenate(s[3])
    print(f"{'with end byte' if way else 'without      '}: both {s[0]}, only smx {s[1]}, only game {s[2]}, |diff| where both {d.mean():.2f}, exact {np.mean(d == 0):.3f}")
