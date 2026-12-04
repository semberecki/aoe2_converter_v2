"""Check two reviewers' claims on the real files (scratch, read-only).

1. Does the royal janissary's attack move frame for frame like the janissary's?
   (If so, the earlier "same frames" list was exact and the resync is late.)
2. Are the damage layers of our mill builds the game's, inside the building?
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\Users\Piotr\workspace\aoe2-mods-ai\smx-converter")
from smxconv import sld as S  # noqa: E402

GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
OUT = Path(r"C:\Users\Piotr\workspace\aoe2-mods-ai\new_mandala\output\5_buildings_walls\building_farms")


def placed(frame, box):
    """The frame's alpha on a common canvas box = (left, top, right, bottom) around the anchor."""
    left, top, right, bottom = box
    canvas = np.zeros((bottom - top, right - left), bool)
    h, w = frame.alpha.shape
    y0, x0 = -frame.anchor_y - top, -frame.anchor_x - left
    canvas[y0:y0 + h, x0:x0 + w] = frame.alpha
    return canvas


def janissary():
    unit = S.read_sld(GAME / "u_arc_janissary_attackA_x1.sld").frames
    hero = S.read_sld(GAME / "u_arc_royaljanissary_attackA_x1.sld").frames
    per = 30
    print("janissary attack frames:", len(unit), "royal janissary:", len(hero))
    frames = unit[:16 * per] + hero[:16 * per]
    box = (min(-f.anchor_x for f in frames), min(-f.anchor_y for f in frames),
           max(f.alpha.shape[1] - f.anchor_x for f in frames), max(f.alpha.shape[0] - f.anchor_y for f in frames))
    offsets = []
    for d in range(16):
        u = [placed(unit[d * per + i], box) for i in range(per)]
        h = [placed(hero[d * per + j], box) for j in range(per)]
        best = []
        for i in range(per):
            iou = [np.logical_and(u[i], h[j]).sum() / max(1, np.logical_or(u[i], h[j]).sum()) for j in range(per)]
            best.append(int(np.argmax(iou)))
        offsets.append([b - i for i, b in enumerate(best)])
    flat = np.array(offsets)
    print("best hero frame minus unit frame, per direction (0 = same frame):")
    for d, row in enumerate(offsets):
        print(f"  dir {d:2d}: {row}")
    print("share of frames whose best match is the same frame:", float((flat == 0).mean()))


def damage(name, built_folder):
    game = S.read_sld(GAME / name).frames
    ours = S.read_sld(OUT / built_folder / name).frames
    for k, (g, o) in enumerate(zip(game, ours)):
        if g.damage is None or o.damage is None:
            print(f"{name} frame {k}: no damage layer (game {g.damage is not None}, ours {o.damage is not None})")
            continue
        dx, dy = o.anchor_x - g.anchor_x, o.anchor_y - g.anchor_y
        h, w = g.alpha.shape
        o_dmg = o.damage[dy:dy + h, dx:dx + w].astype(int)
        o_dal = o.damage_alpha[dy:dy + h, dx:dx + w]
        o_rgb = o.rgb[dy:dy + h, dx:dx + w].astype(int)
        inside = g.alpha & g.damage_alpha
        diff = np.abs(o_dmg - g.damage.astype(int)).max(axis=2)
        changed = inside & (diff > 0)
        rgb_changed = g.alpha & (np.abs(o_rgb - g.rgb.astype(int)).max(axis=2) > 0)
        print(f"{name} frame {k}: offset ({dx},{dy}); damage pixels inside the building {int(inside.sum())}, "
              f"changed {int(changed.sum())}, largest change {int(diff[inside].max()) if inside.any() else 0}; "
              f"damage opacity differs at {int((inside != (g.alpha & o_dal)).sum())}; "
              f"building colour pixels changed {int(rgb_changed.sum())}")


if __name__ == "__main__":
    janissary()
    for name, folder in [("b_puru_mill_age2_x2.sld", "mill"), ("b_medi_mill_age2_x2.sld", "mill"),
                         ("b_west_mill_age3_x2.sld", "mill"), ("b_misc_foundation_mill_x2.sld", "mill"), ("b_ande_mill_age2_x2.sld", "mill"), ("b_slav_folwark_age2_x2.sld", "mill_other")]:
        if (OUT / folder / name).exists():
            damage(name, folder)
        else:
            print("not built:", folder, name)
