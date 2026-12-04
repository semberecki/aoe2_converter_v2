"""Every output file against its sources: game frames exact, mod frames as the mod has them."""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
import smxconv

OUT = ROOT / "new_mandala/output/4_units_animals/villager_event"
SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
G = SRC / "game"
GR = Path("resources/_common/drs/graphics")


def place(f, box):
    l, t, r, b = box
    h, w = f.alpha.shape
    x, y = -l - f.anchor_x, -t - f.anchor_y
    out = {}
    for name in ("alpha", "rgb", "player", "shadow"):
        a = getattr(f, name)
        if a is None:
            a = np.zeros((h, w), np.uint8)
        z = np.zeros((b - t, r - l) + a.shape[2:], a.dtype)
        z[y:y + h, x:x + w] = a
        out[name] = z
    return out


def diff(f, g):
    box = (min(-f.anchor_x, -g.anchor_x), min(-f.anchor_y, -g.anchor_y),
           max(f.alpha.shape[1] - f.anchor_x, g.alpha.shape[1] - g.anchor_x),
           max(f.alpha.shape[0] - f.anchor_y, g.alpha.shape[0] - g.anchor_y))
    a, b = place(f, box), place(g, box)
    both = a["alpha"] & b["alpha"]
    rgb = np.abs(a["rgb"].astype(int) - b["rgb"].astype(int))[both]
    return dict(alpha=int((a["alpha"] ^ b["alpha"]).sum()),
                rgb=float(rgb.mean()) if rgb.size else 0.0,
                rgbmax=int(rgb.max()) if rgb.size else 0,
                player=int(np.abs(a["player"].astype(int) - b["player"].astype(int))[a["alpha"] | b["alpha"]].max(initial=0)),
                shadow=int(np.abs(a["shadow"].astype(int) - b["shadow"].astype(int)).max()))


problems = 0
for mod in sorted(OUT.iterdir()):
    for out in sorted((mod / GR).glob("*.sld")):
        new = smxconv.read_sprite(out).frames
        game_path = G / out.name
        game = smxconv.read_sprite(game_path).frames
        note = ""
        if len(new) != len(game):
            note += f" FRAME COUNT {len(new)} vs game {len(game)}"
        per = len(game) // 16
        if "Boxer" in mod.name:
            smx = smxconv.read_sprite(SRC / mod.name / GR / "smx" / (out.stem + ".smx")).frames
            ds = [diff(a, b) for a, b in zip(new, smx)]
            note += (f" vs mod smx: alpha off {sum(d['alpha'] for d in ds)}, rgb mean {np.mean([d['rgb'] for d in ds]):.2f},"
                     f" player max {max(d['player'] for d in ds)}, shadow max {max(d['shadow'] for d in ds)}")
        elif "death" in out.name:
            same = [diff(new[d * per + k], game[d * per + k]) for d in range(16) for k in range(per - 1)]
            same += [diff(a, b) for a, b in zip(new[16 * per:], game[16 * per:])]
            bad = [d for d in same if d["alpha"] or d["rgbmax"] or d["player"] or d["shadow"]]
            note += f" game frames exact: {len(same) - len(bad)}/{len(same)}"
            if bad:
                problems += 1
            lasts = [new[d * per + per - 1] for d in range(16)]
            note += f"; last frames: {len({(f.alpha.shape, f.anchor_x, f.anchor_y) for f in lasts})} layouts"
        else:
            note += f" decay, per dir {per}"
        print(f"{mod.name[-22:]:22s} {out.name:42s} {len(new):4d}{note}")
print("problems:", problems)
