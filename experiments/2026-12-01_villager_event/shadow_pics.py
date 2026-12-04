import sys
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
from PIL import Image
import smxconv
SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
H = SRC / "[sempire] sld 94072_Villager Event - Herdable Stew" / GR
B = SRC / "[sempire] sld 94071_Villager Event - Boxer Villagers" / GR
def pic(f, box):
    l, t, r, b = box
    h, w = f.alpha.shape
    x, y = -l - f.anchor_x, -t - f.anchor_y
    sh = np.zeros((b - t, r - l), int); al = np.zeros((b - t, r - l), bool)
    sh[y:y+h, x:x+w] = f.shadow; al[y:y+h, x:x+w] = f.alpha
    img = np.repeat((255 - sh)[..., None], 3, 2).astype(np.uint8)
    img[al] = (255, 200, 200)
    return img
rows = []
for paths, i in (((SRC / "game/a_herd_cow_brown_deathA_x2.sld", H / "smx/a_herd_cow_brown_deathA_x2.smx"), 4 * 45 + 20),
                 ((B / "u_vil_male_villager_attackA_x2.sld", B / "smx/u_vil_male_villager_attackA_x2.smx"), 4 * 60 + 24)):
    fs = [smxconv.read_sprite(p).frames[i].cropped(align=4) for p in paths]
    box = (min(-f.anchor_x for f in fs), min(-f.anchor_y for f in fs),
           max(f.alpha.shape[1] - f.anchor_x for f in fs), max(f.alpha.shape[0] - f.anchor_y for f in fs))
    rows.append(np.concatenate([np.pad(pic(f, box), ((2, 2), (2, 2), (0, 0))) for f in fs], 1))
w = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows]
im = Image.fromarray(np.concatenate(rows, 0)); im = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
im.save(ROOT / "new_mandala/experiments/2026-12-01_villager_event/shadow_pics.png"); print(im.size)
