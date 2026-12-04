"""Winter 2019: how tall is every tree in DayCrayfish's copy against the official mod's?

For each tree file both have, the height and width of the drawn tree (without
its shadow), averaged over all frames, in the SMX copy ("- modified") and in
the official SLD, and the ratio. 0.50 means half size.

Run on super from new_mandala/mandala:
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/tree_sizes.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
import smxconv  # noqa: E402

W = ROOT / "input_data" / "9_event_mods" / "events" / "2019_12_Winter_Celebration"
G = Path("resources") / "_common" / "drs" / "graphics"
COPY = W / "DayCrayfish9977" / "3522_Winter Celebration Mod - modified" / G
OFFICIAL = W / "official" / "2245_2019 Winter Celebration Mod" / G


def size(path):
    hs, ws = [], []
    for f in smxconv.read_sprite(path).frames:
        rows = np.flatnonzero(f.alpha.any(axis=1))
        cols = np.flatnonzero(f.alpha.any(axis=0))
        if len(rows):
            hs.append(rows[-1] - rows[0] + 1)
            ws.append(cols[-1] - cols[0] + 1)
    return float(np.mean(hs)), float(np.mean(ws)), len(hs)


official = {p.stem.lower(): p for p in OFFICIAL.glob("n_tree_*.sld")}
ratios = []
for path in sorted(COPY.glob("n_tree_*.smx")):
    other = official.get(path.stem.lower())
    if other is None:
        print("%-30s only in the copy" % path.stem)
        continue
    (h1, w1, n1), (h2, w2, n2) = size(path), size(other)
    ratios.append((h1 / h2, w1 / w2))
    print("%-30s copy %6.1f x %6.1f px (%d frames) | official %6.1f x %6.1f (%d) | height ratio %.2f width ratio %.2f"
          % (path.stem, h1, w1, n1, h2, w2, n2, h1 / h2, w1 / w2))
r = np.array(ratios)
print("%d files: height ratio %.3f to %.3f, width ratio %.3f to %.3f" % (len(r), r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()))
