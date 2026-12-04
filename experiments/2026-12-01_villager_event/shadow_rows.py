"""Where do the SMX shadow (as decoded) and a reference shadow disagree?"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
import smxconv

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"


def on(f, box):
    l, t, r, b = box
    z = np.zeros((b - t, r - l), int)
    a = np.zeros((b - t, r - l), bool)
    h, w = f.alpha.shape
    x, y = -l - f.anchor_x, -t - f.anchor_y
    if f.shadow is not None:
        z[y:y + h, x:x + w] = f.shadow
    a[y:y + h, x:x + w] = f.alpha
    return z, a


def compare(label, smx_path, ref_path, frames, show=None):
    s, r = smxconv.read_sprite(smx_path).frames, smxconv.read_sprite(ref_path).frames
    only_s = only_r = both = 0
    diffs = []
    for i in frames:
        f, g = s[i], r[i]
        box = (min(-f.anchor_x, -g.anchor_x), min(-f.anchor_y, -g.anchor_y),
               max(f.alpha.shape[1] - f.anchor_x, g.alpha.shape[1] - g.anchor_x),
               max(f.alpha.shape[0] - f.anchor_y, g.alpha.shape[0] - g.anchor_y))
        a, aa = on(f, box)
        b, ba = on(g, box)
        free = ~aa & ~ba                       # the shadow shows only where no picture is
        only_s += ((a > 0) & (b == 0) & free).sum()
        only_r += ((b > 0) & (a == 0) & free).sum()
        m = (a > 0) & (b > 0) & free
        both += m.sum()
        diffs.append(np.abs(a - b)[m])
        if show == i:
            rows = np.nonzero((((a > 0) & (b == 0)) | ((b > 0) & (a == 0))) & free)[0]
            for y in sorted(set(rows))[:6]:
                xs = np.nonzero(((a[y] > 0) != (b[y] > 0)) & free[y])[0]
                print(f"   row {y}: differ at cols {xs.min()}-{xs.max()} ({len(xs)}); smx row  {a[y, xs.min()-3:xs.max()+3].tolist()}")
                print(f"   {' ' * len(str(y))}       ref row {b[y, xs.min()-3:xs.max()+3].tolist()}")
    d = np.concatenate(diffs)
    print(f"{label}: shadow in both {both}, only smx {only_s}, only ref {only_r}, |diff| where both {d.mean():.1f}")


H = SRC / "[sempire] sld 94072_Villager Event - Herdable Stew" / GR
compare("cow: smx vs game", H / "smx/a_herd_cow_brown_deathA_x2.smx", SRC / "game/a_herd_cow_brown_deathA_x2.sld",
        [d * 45 + k for d in range(16) for k in range(0, 44, 4)])
B = SRC / "[sempire] sld 94071_Villager Event - Boxer Villagers" / GR
compare("boxer: smx vs 2024 sld", B / "smx/u_vil_male_villager_attackA_x2.smx", B / "u_vil_male_villager_attackA_x2.sld",
        list(range(0, 960, 5)), show=4 * 60 + 24)
