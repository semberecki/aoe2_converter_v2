"""Which layers differ between the game's frames and the output's, for frames that should be equal."""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])            # .../aoe2-mods-ai
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
import smxconv
from smxconv import sld as files

name = sys.argv[2]                  # e.g. a_herd_buffalo_deathA_x2.sld
out = ROOT / "new_mandala/output/4_units_animals/villager_event/[sempire] sld 94072_Villager Event - Herdable Stew/resources/_common/drs/graphics" / name
game_path = ROOT / "new_mandala/input_data/4_units_animals/villager_event/game" / name
game_full = smxconv.read_sprite(game_path).frames
game_crop = files.read_sld(str(game_path), keep_raw=True, crop=True).frames
new = smxconv.read_sprite(out).frames
per = len(game_full) // 16


def laid(f, box):
    l, t, r, b = box
    h, w = f.alpha.shape
    x, y = -l - f.anchor_x, -t - f.anchor_y
    res = {}
    for n in ("alpha", "rgb", "player", "shadow"):
        a = getattr(f, n)
        if a is None:
            a = np.zeros((h, w), np.uint8)
        z = np.zeros((b - t, r - l) + a.shape[2:], a.dtype)
        z[y:y + h, x:x + w] = a
        res[n] = z
    return res


shown = 0
for d in range(16):
    for k in range(per - 1):
        i = d * per + k
        a, g, c = new[i], game_full[i], game_crop[i]
        box = (min(-a.anchor_x, -g.anchor_x), min(-a.anchor_y, -g.anchor_y),
               max(a.alpha.shape[1] - a.anchor_x, g.alpha.shape[1] - g.anchor_x),
               max(a.alpha.shape[0] - a.anchor_y, g.alpha.shape[0] - g.anchor_y))
        A, G = laid(a, box), laid(g, box)
        inside = A["alpha"] | G["alpha"]
        bad = {n: int(((A[n] != G[n]).any(axis=-1) if A[n].ndim == 3 else (A[n] != G[n]))[inside if n == "player" else slice(None)].sum())
               for n in A}
        if any(bad.values()) and shown < 6:
            shown += 1
            ys, xs = np.nonzero(A["alpha"] ^ G["alpha"]) if bad["alpha"] else np.nonzero((A["shadow"] != G["shadow"]))
            where = f"rows {ys.min()}-{ys.max()} cols {xs.min()}-{xs.max()} of box h {box[3]-box[1]} w {box[2]-box[0]}" if len(ys) else ""
            print(f"frame {i} (dir {d} k {k}): differing pixels {bad}; out {a.alpha.shape} anchor {a.anchor_x},{a.anchor_y};"
                  f" crop {c.alpha.shape} anchor {c.anchor_x},{c.anchor_y}; game full {g.alpha.shape}; {where}")
            # is the full game frame drawn outside of the cropped canvas?
            used = g.alpha | (g.shadow > 0) | (g.player > 0 if g.player is not None else False)
            ys2, xs2 = np.nonzero(used)
            print(f"   game drawn: rows {ys2.min()}-{ys2.max()} cols {xs2.min()}-{xs2.max()} (anchor {g.anchor_x},{g.anchor_y}); crop covers rows "
                  f"{g.anchor_y - c.anchor_y}-{g.anchor_y - c.anchor_y + c.alpha.shape[0] - 1} cols {g.anchor_x - c.anchor_x}-{g.anchor_x - c.anchor_x + c.alpha.shape[1] - 1}")
