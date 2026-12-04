"""The official SLD Boxer Villagers mod (60285) against the game's attacks, my rebuild and the 2024 SLD.

For every file: header, frame count, layers, canvas sizes; then frame by frame, laid
together on their anchors: how much of the outline agrees and how far colours,
player colour and shadow are apart.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
import numpy as np
import smxconv
from mandala import genie

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
OFFICIAL = SRC / "60285_[Villager] Boxer Villagers" / GR
SOURCES = {
    "game attack": SRC / "game",
    "2024 sld": SRC / "[sempire] sld 94071_Villager Event - Boxer Villagers" / GR,
    "my rebuild": ROOT / "new_mandala/output/4_units_animals/villager_event/[sempire] sld 94071_Villager Event - Boxer Villagers" / GR,
}
SMX = SRC / "[sempire] sld 94071_Villager Event - Boxer Villagers" / GR / "smx"
NAMES = ["u_vil_male_villager_attackA", "u_vil_female_villager_attackA"]


def describe(label, sprite):
    f = sprite.frames
    layers = {k for fr in f for k in ("player", "shadow", "damage", "outline") if getattr(fr, k) is not None}
    sizes = np.array([fr.rgb.shape[:2] for fr in f])
    flags = sorted({fr.flags for fr in f})
    print(f"  {label:12s} {len(f):4d} frames, opacity {sprite.opacity:3d}, layers {sorted(layers)}, "
          f"flags {flags}, canvas h {sizes[:, 0].min()}-{sizes[:, 0].max()} w {sizes[:, 1].min()}-{sizes[:, 1].max()}, "
          f"pixels {np.mean([fr.alpha.sum() for fr in f]):.0f}/frame")


def together(a, b):
    """Both frames on one canvas, anchors on the same point: (a layers, b layers)."""
    left = max(a.anchor_x, b.anchor_x)
    top = max(a.anchor_y, b.anchor_y)
    right = max(a.rgb.shape[1] - a.anchor_x, b.rgb.shape[1] - b.anchor_x)
    bottom = max(a.rgb.shape[0] - a.anchor_y, b.rgb.shape[0] - b.anchor_y)
    h, w = top + bottom, left + right
    out = []
    for fr in (a, b):
        y, x = top - fr.anchor_y, left - fr.anchor_x
        fh, fw = fr.rgb.shape[:2]
        sl = (slice(y, y + fh), slice(x, x + fw))
        rgb = np.zeros((h, w, 3), np.int32); rgb[sl] = fr.rgb
        al = np.zeros((h, w), bool); al[sl] = fr.alpha
        pl = np.zeros((h, w), np.int32)
        if fr.player is not None:
            pl[sl] = fr.player
        sh = np.zeros((h, w), np.int32)
        if fr.shadow is not None:
            sh[sl] = fr.shadow
        out.append((rgb, al, pl, sh))
    return out


def compare(official, other, every=1):
    n = min(len(official.frames), len(other.frames))
    iou, col, ply, shd, same = [], [], [], [], 0
    for i in range(0, n, every):
        (r1, a1, p1, s1), (r2, a2, p2, s2) = together(official.frames[i], other.frames[i])
        both = a1 & a2
        iou.append(both.sum() / max((a1 | a2).sum(), 1))
        plain = both & (p1 == 0) & (p2 == 0)
        if plain.any():
            col.append(np.abs(r1[plain] - r2[plain]).mean())
        ply.append(np.abs(p1[both] - p2[both]).mean() if both.any() else 0)
        sh = (s1 > 0) | (s2 > 0)
        shd.append(np.abs(s1[sh] - s2[sh]).mean() if sh.any() else 0)
        same += bool(np.array_equal(a1, a2) and np.array_equal(r1[a1], r2[a1]))
    return (f"outline agreement {np.mean(iou):.3f} (worst {np.min(iou):.3f}), colour {np.mean(col):5.2f}, "
            f"player {np.mean(ply):5.2f}, shadow {np.mean(shd):5.2f}, identical frames {same}/{len(iou)}")


data = genie.load(SRC / "game" / "empires2_x2_p1.dat")
for name in NAMES:
    for res in ("x1", "x2"):
        print(f"\n{name}_{res}")
        off = smxconv.read_sprite(OFFICIAL / f"{name}_{res}.sld")
        describe("official", off)
        others = {k: smxconv.read_sprite(folder / f"{name}_{res}.sld") for k, folder in SOURCES.items()}
        others["smx"] = smxconv.read_sprite(SMX / f"{name}_{res}.smx")
        for k, sp in others.items():
            describe(k, sp)
        for k, sp in others.items():
            print(f"  official vs {k:11s}: {compare(off, sp)}")
    g = genie.graphic(data, f"{name}_x1") if hasattr(genie, "graphic") else None
    print("  dat:", g)
