"""Which frame of the game / SMX is each sampled frame of the official boar and goat files?

For a sampled official frame: the game's or the SMX file's frame with the best outline
agreement (laid on the anchor), and whether it is the very same picture.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
import numpy as np
import smxconv

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
OFF_STEW = SRC / "60286_[Villager] Herdable Stew" / GR
OFF_BANQ = SRC / "60287_[Villager] Boar Banquet" / GR
SMX_STEW = SRC / "[sempire] sld 94072_Villager Event - Herdable Stew" / GR / "smx"
SMX_BANQ = SRC / "[sempire] sld 94070_Villager Event - Boar Banquet" / GR / "smx"
GAME = SRC / "game"


def layers(f):
    return f


def overlap(a, b):
    """Outline agreement and whether the pictures are equal, laid on the anchor."""
    left, top = max(a.anchor_x, b.anchor_x), max(a.anchor_y, b.anchor_y)
    w = left + max(a.rgb.shape[1] - a.anchor_x, b.rgb.shape[1] - b.anchor_x)
    h = top + max(a.rgb.shape[0] - a.anchor_y, b.rgb.shape[0] - b.anchor_y)
    out = []
    for f in (a, b):
        al = np.zeros((h, w), bool)
        rgb = np.zeros((h, w, 3), np.uint8)
        y, x = top - f.anchor_y, left - f.anchor_x
        al[y:y + f.alpha.shape[0], x:x + f.alpha.shape[1]] = f.alpha
        rgb[y:y + f.alpha.shape[0], x:x + f.alpha.shape[1]] = f.rgb
        out.append((al, rgb))
    (a1, r1), (a2, r2) = out
    union = (a1 | a2).sum()
    return ((a1 & a2).sum() / union if union else 1.0), bool(np.array_equal(a1, a2) and np.array_equal(r1[a1], r2[a1]))


def best(f, others):
    scores = [overlap(f, o) for o in others]
    j = max(range(len(others)), key=lambda k: scores[k][0])
    return j, scores[j]


def mapping(label, official, sources, samples):
    print(f"\n{label}: official {len(official)} frames; " + ", ".join(f"{k} {len(v)}" for k, v in sources.items()))
    for i in samples:
        if i >= len(official):
            continue
        parts = [f"{i:4d} (empty)" if not official[i].alpha.any() else f"{i:4d}"]
        for k, fs in sources.items():
            j, (score, eq) = best(official[i], fs)
            parts.append(f"{k} {j:4d} {score:.3f}{' same' if eq else ''}")
        print("   " + " | ".join(parts))


def rd(path):
    return smxconv.read_sprite(path).frames


if __name__ == "__main__":
    per = 45
    samples = [0, 1, 10, 22, 43, 44, per, per + 10, 2 * per, 4 * per + 10, 8 * per, 12 * per + 30, 720]
    mapping("boar deathA x1", rd(OFF_BANQ / "a_hunt_boar_deathA_x1.sld"),
            {"game deathA": rd(GAME / "a_hunt_boar_deathA_x1.sld"), "SMX deathA": rd(SMX_BANQ / "a_hunt_boar_deathA_x1.smx"),
             "off deathB": rd(OFF_BANQ / "a_hunt_boar_deathB_x1.sld")}, samples)
    mapping("boar deathB x1", rd(OFF_BANQ / "a_hunt_boar_deathB_x1.sld"),
            {"game deathA": rd(GAME / "a_hunt_boar_deathA_x1.sld"), "SMX deathA": rd(SMX_BANQ / "a_hunt_boar_deathA_x1.smx")}, samples)
    per = 30
    samples = [0, 1, 10, 20, 28, 29, per, 4 * per + 15, 8 * per, 12 * per + 29, 480]
    mapping("boar decayA x1", rd(OFF_BANQ / "a_hunt_boar_decayA_x1.sld"),
            {"SMX decayA": rd(SMX_BANQ / "a_hunt_boar_decayA_x1.smx"), "game decayA": rd(GAME / "a_hunt_boar_decayA_x1.sld"),
             "off decayB": rd(OFF_BANQ / "a_hunt_boar_decayB_x1.sld")}, samples)
    mapping("boar decayB x1", rd(OFF_BANQ / "a_hunt_boar_decayB_x1.sld"),
            {"SMX decayA": rd(SMX_BANQ / "a_hunt_boar_decayA_x1.smx")}, samples)
    per = 60
    samples = [0, 1, 10, 30, 58, 59, per, per + 30, 4 * per + 10, 8 * per, 12 * per + 59, 960, 961]
    mapping("goat decay x1", rd(OFF_STEW / "a_herd_goat_decayA_x1.sld"),
            {"SMX goat decay": rd(SMX_STEW / "a_herd_goat_decayA_x1.smx")}, samples)
