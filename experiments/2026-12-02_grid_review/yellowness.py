"""Mean colour, brightness and yellowness of every game terrain texture (super)."""
import colorsys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

GAME = Path.home() / "intel/aoe2-mods-ai/new_mandala/input_data/grid_review/game/2x"
SWAPPED = {"g_des", "g_pal", "g_qs", "g_ds3", "g_ds4", "g_bc3", "g_ds2"}


def measure(p):
    im = Image.open(p)
    im.load()
    a = np.asarray(im.convert("RGB")).reshape(-1, 3).astype(np.float64)
    m = a.mean(0)
    h, l, s = colorsys.rgb_to_hls(*(m / 255))
    luma = 0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]
    yellow = (m[0] + m[1]) / 2 - m[2]          # how far red+green stand above blue
    return p.stem, m.round().astype(int).tolist(), round(luma), round(yellow), round(h * 360), round(s, 2)


if __name__ == "__main__":
    with ProcessPoolExecutor(32) as ex:
        rows = list(ex.map(measure, sorted(GAME.glob("*.dds"))))
    rows.sort(key=lambda r: -r[2])
    print(f"{'texture':18} {'mean rgb':18} luma yellow hue sat")
    for r in rows:
        mark = "  SWAPPED" if r[0] in SWAPPED else ""
        print(f"{r[0]:18} {str(r[1]):18} {r[2]:4} {r[3]:6} {r[4]:3} {r[5]}{mark}")
