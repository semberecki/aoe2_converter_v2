r"""Which built building SLDs have a damage layer that differs from the game's (2026-12-03).

    .venv/bin/python ../experiments/2026-12-03_mod_audit/damage_masks.py <built folder> <game folder> [...]

Pairs of folders: every SLD of a built folder is compared with the game's file of
the same name. Inside the game's building (where its main layer and its damage
layer are both drawn) it counts the damage pixels that changed and the largest
change, per file over all frames, and also any change to the building's own
colours or player colour (expected: none). Prints one line a file and a total.

Why: the smx-converter re-packs a game damage block when the block is opaque
outside the building (`smxconv/sld.py` `_same_bc1`), which changes damage
colours inside it; the audit (`MODS_AUDIT.md`) found this in the mill mod.
Runs on super: copy the built SLDs and the game's files of the same names into
a subfolder of this folder first, and delete that copy afterwards.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "smx-converter"))
from smxconv import sld as S  # noqa: E402


def compare(pair):
    built, game = pair
    ours, theirs = S.read_sld(str(built)).frames, S.read_sld(str(game)).frames
    changed = largest = inside_total = colours = frames_hit = 0
    for o, g in zip(ours, theirs):
        if g.damage is None:
            continue
        dx, dy = o.anchor_x - g.anchor_x, o.anchor_y - g.anchor_y
        H, W = o.alpha.shape
        h, w = g.alpha.shape
        y0, x0, y1, x1 = max(0, -dy), max(0, -dx), min(h, H - dy), min(w, W - dx)
        go = (slice(y0, y1), slice(x0, x1))
        oo = (slice(y0 + dy, y1 + dy), slice(x0 + dx, x1 + dx))
        inside = g.alpha[go] & g.damage_alpha[go]
        if o.damage is None:
            changed += int(inside.sum())
            frames_hit += 1
            continue
        diff = np.abs(o.damage[oo].astype(int) - g.damage[go].astype(int)).max(axis=2)
        hit = inside & (diff > 0)
        inside_total += int(inside.sum())
        if hit.any():
            frames_hit += 1
            changed += int(hit.sum())
            largest = max(largest, int(diff[inside].max()))
        colours += int(((o.rgb[oo] != g.rgb[go]).any(axis=2) & g.alpha[go]).sum())
    return built.name, len(ours), frames_hit, changed, largest, inside_total, colours


def main(args):
    pairs = []
    for built_dir, game_dir in zip(args[::2], args[1::2]):
        for built in sorted(Path(built_dir).glob("*.sld")):
            game = Path(game_dir) / built.name
            if game.is_file():
                pairs.append((built, game))
            else:
                print(f"{built.name}: no game file of that name, skipped")
    affected = 0
    with ProcessPoolExecutor(max_workers=32) as pool:
        for name, frames, hit, changed, largest, inside, colours in pool.map(compare, pairs):
            mark = "CHANGED" if changed else "same"
            affected += bool(changed)
            print(f"{mark:7} {name}: {hit} of {frames} frames, {changed} damage pixels changed "
                  f"(of {inside}), largest {largest}/255; building colours changed: {colours}")
    print(f"{affected} of {len(pairs)} files have a changed damage layer")


if __name__ == "__main__":
    main(sys.argv[1:])
