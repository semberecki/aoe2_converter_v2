"""Average colour of plain (non-player) pixels: the boxers against the game's villager attack."""
import sys
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
import smxconv
SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
F = {"official": SRC / "60285_[Villager] Boxer Villagers" / GR,
     "my rebuild": ROOT / "new_mandala/output/4_units_animals/villager_event/[sempire] sld 94071_Villager Event - Boxer Villagers" / GR,
     "2024 sld": SRC / "[sempire] sld 94071_Villager Event - Boxer Villagers" / GR,
     "game attack": SRC / "game"}
for name in ("u_vil_male_villager_attackA", "u_vil_female_villager_attackA"):
    print(name)
    for label, folder in F.items():
        fs = smxconv.read_sprite(folder / f"{name}_x2.sld").frames[::11]
        px = np.concatenate([f.rgb[f.alpha & (f.player == 0)] for f in fs]).astype(float)
        warm = px[(px[:, 0] > px[:, 2] + 30) & (px.sum(1) > 300)]   # light warm pixels: mostly skin
        print(f"  {label:12s} all plain RGB {px.mean(0).round(1)}   light warm (skin) RGB {warm.mean(0).round(1)} "
              f"R-G {warm[:, 0].mean() - warm[:, 1].mean():5.1f}")
