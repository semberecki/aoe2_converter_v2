"""Is the official SLD boxer made from the renders (like the game's SLDs) or from the SMX?

Per file: brightness of plain pixels, pixel noise (difference to the right-hand
neighbour), how graded the player colour is, the damage layer, the SLD header.
Then a preview sheet: official / my rebuild / 2024 SLD / the game's own attack.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/experiments/2026-12-01_villager_event"))
import numpy as np
import smxconv
from previews import sheet, frames

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
OUT = ROOT / "new_mandala/output/4_units_animals/villager_event/previews"
FOLDERS = {
    "official": SRC / "60285_[Villager] Boxer Villagers" / GR,
    "my rebuild": ROOT / "new_mandala/output/4_units_animals/villager_event/[sempire] sld 94071_Villager Event - Boxer Villagers" / GR,
    "2024 sld": SRC / "[sempire] sld 94071_Villager Event - Boxer Villagers" / GR,
    "game attack": SRC / "game",
}


def stats(fs):
    lum, noise, graded, levels, dmg = [], [], [], set(), 0
    for f in fs[::7]:
        p = f.player if f.player is not None else np.zeros(f.alpha.shape, np.uint8)
        plain = f.alpha & (p == 0)
        rgb = f.rgb.astype(int)
        lum.append(rgb[plain].mean())
        pair = plain[:, 1:] & plain[:, :-1]
        noise.append(np.abs(rgb[:, 1:] - rgb[:, :-1])[pair].mean())
        pl = p[f.alpha & (p > 0)]
        if len(pl):
            graded.append(((pl > 0) & (pl < 255)).mean())
            levels.update(np.unique(pl).tolist())
        if f.damage_alpha is not None:
            dmg += int(f.damage_alpha.sum())
    return np.mean(lum), np.mean(noise), np.mean(graded), len(levels), dmg


for name, per in (("u_vil_male_villager_attackA", 60), ("u_vil_female_villager_attackA", 45)):
    print(f"\n{name}_x2")
    for label, folder in FOLDERS.items():
        path = folder / f"{name}_x2.sld"
        head = path.read_bytes()[:16]
        lum, noise, graded, levels, dmg = stats(frames(path))
        print(f"  {label:12s} header {head[:4]} v{struct.unpack_from('<H', head, 4)[0]}: brightness {lum:5.1f}, "
              f"noise {noise:5.2f}, player pixels graded {graded:5.1%} ({levels} levels), damage pixels {dmg}")
    ks = [per // 4, per // 2]
    rows = []
    for label, folder in FOLDERS.items():
        fs = frames(folder / f"{name}_x2.sld")
        rows.append((label, [fs[d * per + k] for d in (0, 4, 8, 12) for k in ks]))
    sheet(rows, 2, f"{name}_x2: directions 0/4/8/12, frames {ks}").save(OUT / f"boxer_official_{name}.png")
