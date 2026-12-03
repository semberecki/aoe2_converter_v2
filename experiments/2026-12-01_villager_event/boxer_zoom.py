"""Close-up: two frames, official / my rebuild / 2024 SLD, drawn 5 times as large; and what the damage layer holds."""
import sys
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/experiments/2026-12-01_villager_event"))
import numpy as np
import boxer_quality as q
from previews import sheet, frames

for name, per in (("u_vil_male_villager_attackA", 60), ("u_vil_female_villager_attackA", 45)):
    rows = []
    for label in ("official", "my rebuild", "2024 sld"):
        fs = frames(q.FOLDERS[label] / f"{name}_x2.sld")
        rows.append((label, [fs[2 * per + per // 2], fs[10 * per + per // 4]]))
    sheet(rows, 5, f"{name}_x2 close-up").save(q.OUT / f"boxer_official_zoom_{name}.png")
    f = frames(q.FOLDERS["official"] / f"{name}_x2.sld")[2 * per + per // 2]
    d = f.damage_alpha
    print(name, "damage pixels", int(d.sum()), "main pixels", int(f.alpha.sum()),
          "damage outside main", int((d & ~f.alpha).sum()),
          "damage colours", np.unique(f.damage[d].reshape(-1, 3), axis=0)[:6].tolist(),
          "distinct", len(np.unique(f.damage[d].reshape(-1, 3), axis=0)))
