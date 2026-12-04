"""Per texture and channel: on the solid core of the 5-tile and 10-tile lines, fit author = s*game + t."""
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala/input_data"
GAME = ROOT / "grid_review/game/2x"
ORIG = ROOT / "3_terrain/grid_colours_minimap/mods/map-grid/resources/17205_0xDB Ten Five One Grid/resources/_common/terrain/textures/2x"
def load(p):
    im = Image.open(p); im.load(); return np.asarray(im.convert("RGB")).astype(np.float64)
for name in ["g_grs", "g_gr3", "g_des", "g_rck", "g_wt2", "g_sno", "g_sha", "g_fm1", "g_for", "g_pal"]:
    g, o = load(GAME / f"{name}.dds"), load(ORIG / f"{name}.dds")
    n = g.shape[0]; s = n / 2048
    def cols(c, half):
        return np.arange(int(np.ceil(c - half)) , int(np.floor(c + half)))
    mid = cols(n / 2, 3 * s)                          # 5-tile line core, 6 px of 8
    thick = np.r_[np.arange(0, int(6 * s)), np.arange(n - int(6 * s), n)]
    away = np.ones(n, bool)
    for k in range(10):
        c = k * n / 10
        away[max(0, int(c - 12 * s)):int(c + 12 * s)] = False
    away[n - int(12 * s):] = False
    res = []
    for label, cc in (("mid", mid), ("thick", thick)):
        rows = np.where(away)[0]
        G = g[np.ix_(rows, cc)].reshape(-1, 3); O = o[np.ix_(rows, cc)].reshape(-1, 3)
        fits = []
        for ch in range(3):
            A = np.stack([G[:, ch], np.ones(len(G))], 1)
            (sl, t), *_ = np.linalg.lstsq(A, O[:, ch], rcond=None)
            a = 1 - sl
            fits.append((round(sl, 3), round(t / a) if a > 0.05 else None))
        res.append((label, fits))
    print(name, res)
