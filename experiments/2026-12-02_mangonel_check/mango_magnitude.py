"""On super: how large are the unit differences, game vs fresh, and does fresh equal the game's own unit?"""
import sys
from pathlib import Path
import numpy as np
MIRROR = Path.home() / "intel" / "aoe2-mods-ai" / "new_mandala"
sys.path.insert(0, str(MIRROR / "mandala"))
from mandala import compare, slx
S = Path.home() / "intel" / "aoe2-mods-ai" / "new_mandala" / "experiments" / "2026-12-02_mangonel_check" / "slx"
for name in ["u_sie_mangonel_idleA_x2", "u_sie_mangonel_walkA_x2", "u_sie_mangonel_attackA_x2"]:
    p = {k: slx.read_project(S / k / name / f"{name}.slx") for k in ("game", "fresh", "org")}
    for i in (0, 5, 400):
        if i >= len(p["game"].entries):
            continue
        g, f, o = (p[k].load(p[k].entries[i]) for k in ("game", "fresh", "org"))
        g2, f2 = compare.on_common_canvas(g, f)
        d = compare.differing(g2.image, f2.image)
        delta = np.abs(g2.image.astype(int) - f2.image.astype(int)).max(axis=2)[d]
        m = compare.differing(g2.mask, f2.mask)
        # fresh vs the game's own unit, on the unit's pixels
        o2, f3 = compare.on_common_canvas(o, f)
        unit = (o2.image != np.array([255, 0, 255], np.uint8)).any(axis=2)
        fo = compare.differing(o2.image, f3.image) & unit
        o4, g4 = compare.on_common_canvas(o, g)
        unit4 = (o4.image != np.array([255, 0, 255], np.uint8)).any(axis=2)
        go = compare.differing(o4.image, g4.image) & unit4
        print(f"{name} frame {i+1}: unit {int(unit.sum())} px; game vs fresh {int(d.sum())} px differ "
              f"(colour off by median {int(np.median(delta)) if delta.size else 0}, max {int(delta.max()) if delta.size else 0}), "
              f"mask {int(m.sum())}; game's own unit vs fresh {int(fo.sum())}, vs installed {int(go.sum())}")
