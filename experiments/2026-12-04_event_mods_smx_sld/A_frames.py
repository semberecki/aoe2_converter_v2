"""Batch A checks: frame structure of mismatched unit files, extra frames, equal pictures.

For a file it prints, per frame boundary, how much the silhouette changes from
one frame to the next (IoU on the anchor); a direction boundary shows as a
low IoU, so the lowest ones reveal frames per direction. It also matches the
extra frame of a mod file against its neighbours and the game's file.

Run on super from new_mandala/mandala:
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/A_frames.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
import smxconv  # noqa: E402

E = ROOT / "input_data" / "9_event_mods" / "events"
G = HERE / "data" / "game"


def find(event, side, stem):
    hits = [p for p in (E / event / side).rglob("*") if p.stem.lower() == stem.lower()]
    return hits[0] if hits else None


def mask(f, w=1000):
    a = (f.alpha > 0) if f.alpha is not None else np.zeros((1, 1), bool)
    out = np.zeros((w, w), bool)
    ox, oy = w // 2 - f.anchor_x, w // 2 - f.anchor_y
    h, ww = a.shape
    out[oy:oy + h, ox:ox + ww] = a
    return out


def iou(a, b):
    u = (a | b).sum()
    return 1.0 if u == 0 else (a & b).sum() / u


def rgbdiff(f, g):
    if f.rgb.shape != g.rgb.shape or (f.anchor_x, f.anchor_y) != (g.anchor_x, g.anchor_y):
        return None
    m = (f.alpha > 0) & (g.alpha > 0)
    if not m.any():
        return None
    return float(np.abs(f.rgb[m].astype(int) - g.rgb[m].astype(int)).mean())


def boundaries(path, k=18):
    s = smxconv.read_sprite(path)
    ms = [mask(f) for f in s.frames]
    steps = [(iou(ms[i], ms[i + 1]), i + 1) for i in range(len(ms) - 1)]
    low = sorted(steps)[:k]
    print("  %s: %d frames; lowest next-frame IoU at frames %s" % (
        path.name, len(ms), sorted(i for _, i in low)))
    return s, ms


def main():
    print("== Golden bombard: which frame is extra (mod 961/481 vs game 960/480)")
    for stem in ["u_sie_bombard_cannon_idleA_x2", "u_sie_bombard_cannon_walkA_x2", "u_sie_bombard_cannon_attackA_x2"]:
        mod = smxconv.read_sprite(find("2020_04_Greatest_Medieval_Technologies", "official", stem))
        game = smxconv.read_sprite(G / (stem + ".sld"))
        n = len(game.frames)
        same = [iou(mask(mod.frames[i]), mask(game.frames[i])) for i in range(n)]
        last = mask(mod.frames[n])
        print("  %s: mod frames 0..%d vs game: min IoU %.3f; extra frame %d IoU with mod frame 0 %.3f, with frame %d %.3f"
              % (stem, n - 1, min(same), n, iou(last, mask(mod.frames[0])), n - 1, iou(last, mask(mod.frames[n - 1]))))
    print("== Golden bombard decay: frames per direction")
    boundaries(find("2020_04_Greatest_Medieval_Technologies", "official", "u_sie_bombard_cannon_decayA_x2"))
    boundaries(find("2020_04_Greatest_Medieval_Technologies", "zetnus", "u_sie_bombard_cannon_decayA_x2"))
    boundaries(G / "u_sie_bombard_cannon_decayA_x2.sld")
    print("== Snow man-at-arms idle: frames per direction")
    boundaries(find("2020_12_Winter_Festival", "official", "u_inf_manatarms_idleA_x2"), 20)
    boundaries(find("2020_12_Winter_Festival", "zetnus", "u_inf_manatarms_idleA_x2"), 20)
    boundaries(G / "u_inf_manatarms_idleA_x2.sld", 20)
    print("== Winter 2019 p_ball: official SLD against the game's file")
    off = smxconv.read_sprite(find("2019_12_Winter_Celebration", "official", "p_ball_x2"))
    game = smxconv.read_sprite(G / "p_ball_x2.sld")
    d = [rgbdiff(a, b) for a, b in zip(off.frames, game.frames)]
    print("  mean colour difference per frame (None = layout differs):", [None if x is None else round(x, 1) for x in d[:6]], "...")


if __name__ == "__main__":
    main()
