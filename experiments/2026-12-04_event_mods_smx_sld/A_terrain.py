"""Batch A: Winter 2019 terrain textures, official against DayCrayfish9977's copy.

One row per texture: a 512 px crop of the official, of the copy, and the
mean colour difference. Writes data/sheets/A/w19_terrain.png.

Run on super from new_mandala/mandala:
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/A_terrain.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EV = HERE.parents[1] / "input_data" / "9_event_mods" / "events" / "2019_12_Winter_Celebration"
T = "resources/_common/terrain/textures/2x"
OFF = EV / "official" / "2245_2019 Winter Celebration Mod" / T
OTH = EV / "DayCrayfish9977" / "3522_Winter Celebration Mod - without extras" / T
NAMES = ["g_grs", "g_gr2", "g_des", "g_snd", "g_ice", "g_sno", "g_for", "g_rd1"]
C = 256

rows = []
for n in NAMES:
    a = np.asarray(Image.open(OFF / (n + ".dds")).convert("RGB"), np.float32)
    b = np.asarray(Image.open(OTH / (n + ".dds")).convert("RGB"), np.float32)
    diff = np.abs(a - b).mean() if a.shape == b.shape else -1
    print("%-6s %s %s mean diff %.1f  official mean %s copy mean %s" % (
        n, a.shape, b.shape, diff, a.reshape(-1, 3).mean(0).round(), b.reshape(-1, 3).mean(0).round()))
    rows.append((n, a[:C, :C], b[:C, :C], diff))

sheet = Image.new("RGB", (2 * C + 30, len(rows) * (C + 16)), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for i, (n, a, b, diff) in enumerate(rows):
    y = i * (C + 16)
    d.text((4, y + 2), "%s  official | DayCrayfish  (mean diff %.1f)" % (n, diff), fill=(255, 255, 255))
    sheet.paste(Image.fromarray(a.astype(np.uint8)), (0, y + 14))
    sheet.paste(Image.fromarray(b.astype(np.uint8)), (C + 30, y + 14))
sheet.save(HERE / "data" / "sheets" / "A" / "w19_terrain.png")
