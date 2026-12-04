"""Batch C: read the official u_inf_pikeman_decayA_x1.sld (Festive Spearman Line)
that our reader refuses, by widening the canvases of the frames whose shadow
box runs past it (C_sld_headers.py --fix), then compare it with the SMX copy,
the official x2 and the game, and draw frames around the odd ones.

Run on super from new_mandala/mandala:
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/C_pikeman_decay_x1.py
Writes data/sheets/C/pikeman_decayA_x1_fixed.png; the patched copy lives in
data/C_tmp and is deleted at the end.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
sys.path.insert(0, str(HERE))
import smxconv  # noqa: E402
from C_analyse import box, pair  # noqa: E402
from sheet import draw  # noqa: E402

EV = ROOT / "input_data/9_event_mods/events/2022_02_Venetian_Ball"
OFF = EV / "official/52159_[Carnival2022] Festive Spearman Line/resources/_common/drs/graphics"
SMX = EV / "zetnus/54755_Carnival2022 - Festive Spearman Line/resources/_common/drs/graphics"
TMP = HERE / "data/C_tmp"
TMP.mkdir(exist_ok=True)
fixed = TMP / "u_inf_pikeman_decayA_x1_fixed.sld"
subprocess.run([sys.executable, str(HERE / "C_sld_headers.py"), str(OFF / "u_inf_pikeman_decayA_x1.sld"),
                "--fix", str(fixed)], check=True)
off = smxconv.read_sprite(fixed)
smx = smxconv.read_sprite(SMX / "u_inf_pikeman_decayA_x1.smx")
game = smxconv.read_sprite(HERE / "data/game/u_inf_pikeman_decayA_x1.sld")
x2 = smxconv.read_sprite(OFF / "u_inf_pikeman_decayA_x2.sld")
print("frames: official", len(off.frames), "smx", len(smx.frames), "game", len(game.frames))
ious = [pair(off.frames[i], smx.frames[i]) for i in range(len(off.frames))]
iou = np.array([a for a, _ in ious]); col = np.array([c for _, c in ious])
print(f"official vs SMX: IoU mean {iou.mean():.3f} min {iou.min():.3f} at {iou.argmin()}, colour mean {col.mean():.1f}")
print("frames 118-128 IoU:", " ".join(f"{i}:{iou[i]:.3f}" for i in range(118, 129)))
gi = np.array([pair(off.frames[i], game.frames[i])[0] for i in range(len(off.frames))])
print(f"official vs game: IoU mean {gi.mean():.3f}")
# the shadow pixels that fall in the 2 columns past x=150 of the original canvas
for i in range(120, 127):
    f = off.frames[i]
    extra = 0 if f.shadow is None else int((f.shadow[:, 150:] > 0).sum())
    print(f"frame {i}: canvas now {f.width}x{f.height}, shadow pixels beyond column 150: {extra}; picture box official {box(f)} smx {box(smx.frames[i])} game {box(game.frames[i])} official x2 {box(x2.frames[i])}")

cols = [118, 120, 122, 124, 126, 128]
rows = [("official x1 (canvas widened to read it)", off), ("zetnus SMX x1", smx), ("the game today x1", game)]
bounds = (-50, -50, 100, 40)
cw, ch, gap, lab = (bounds[2] - bounds[0]) * 2, (bounds[3] - bounds[1]) * 2, 8, 14
sheet = Image.new("RGB", (gap + len(cols) * (cw + gap), gap + len(rows) * (lab + ch + lab + gap)), (40, 40, 40))
pen = ImageDraw.Draw(sheet)
y = gap
for label, s in rows:
    pen.text((gap, y), f"{label} - {len(s.frames)} frames", fill=(255, 255, 255))
    y += lab
    x = gap
    for c in cols:
        sheet.paste(draw(s.frames[c], bounds, 2), (x, y))
        pen.text((x + 2, y + ch + 1), f"frame {c}", fill=(200, 200, 200))
        x += cw + gap
    y += ch + lab + gap
out = HERE / "data/sheets/C/pikeman_decayA_x1_fixed.png"
sheet.save(out)
print(out)
fixed.unlink()
TMP.rmdir()
