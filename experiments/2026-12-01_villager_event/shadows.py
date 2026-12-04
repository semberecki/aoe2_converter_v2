"""The boxer's shadow layer: SMX, 2024 SLD, rebuilt, and the game's villager, as grey pictures."""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
from PIL import Image
import smxconv

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
OUT = ROOT / "new_mandala/output/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
B = "[sempire] sld 94071_Villager Event - Boxer Villagers"
name = "u_vil_male_villager_attackA_x2"
srcs = [("smx", SRC / B / GR / "smx" / f"{name}.smx"), ("2024", SRC / B / GR / f"{name}.sld"),
        ("rebuilt", OUT / B / GR / f"{name}.sld"), ("game", SRC / "game" / f"{name}.sld")]
sprites = {k: smxconv.read_sprite(p).frames for k, p in srcs}
idx = [4 * 60 + k for k in (0, 24, 32)]
tiles = []
for k, _p in srcs:
    row = []
    for i in idx:
        f = sprites[k][i]
        box = (-60, -70, 70, 40)            # around the anchor
        l, t, r, b = box
        img = np.full((b - t, r - l), 255, np.uint8)
        h, w = f.alpha.shape
        for y in range(b - t):
            yy = y + t + f.anchor_y
            if not 0 <= yy < h:
                continue
            xs = np.arange(l, r) + f.anchor_x
            ok = (xs >= 0) & (xs < w)
            sh = np.zeros(r - l, int)
            al = np.zeros(r - l, bool)
            sh[ok] = f.shadow[yy, xs[ok]] if f.shadow is not None else 0
            al[ok] = f.alpha[yy, xs[ok]]
            img[y] = np.where(al, 200, 255 - sh)
        row.append(img)
    tiles.append(np.concatenate(row, 1))
    s = np.concatenate([sprites[k][i].shadow[sprites[k][i].shadow > 0] for i in range(0, len(sprites[k]), 7)
                        if sprites[k][i].shadow is not None])
    hist = np.bincount(s, minlength=256)
    print(f"{k:8s} shadow pixels {len(s):8d} mean {s.mean():6.1f} max {s.max()} distinct values {np.count_nonzero(hist)}; "
          f"share below 20: {(s < 20).mean():.3f}")
Image.fromarray(np.concatenate(tiles, 0)).resize((390 * 3, 110 * 4 * 3), Image.NEAREST).save(OUT / "previews" / "_shadow_check.png")
