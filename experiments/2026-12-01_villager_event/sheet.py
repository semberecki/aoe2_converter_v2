"""Contact sheet: rows = files, columns = frames, all aligned on the anchor.

usage: sheet.py out.png "frames" file1 [file2 ...]
frames: comma list of frame numbers (0-based), or "d:k1,k2" = direction d, frames k1.. within it
(per-direction count from the first file: (n-1)//16 or n//16)
"""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\Piotr\workspace\aoe2-mods-ai\smx-converter")
import numpy as np
from PIL import Image
import smxconv

BG = np.array([110, 140, 90], float)
PLAYER = np.array([40, 70, 230], float)
SCALE = int(__import__("os").environ.get("SCALE", 2))


def compose(f, box):
    """Frame onto a background of size box=(left, top, right, bottom) around the anchor."""
    h, w = f.alpha.shape
    l, t, r, b = box
    L, T = min(l, -f.anchor_x), min(t, -f.anchor_y)
    R, B = max(r, w - f.anchor_x), max(b, h - f.anchor_y)
    full = _compose(f, (L, T, R, B))
    return full[t - T:b - T, l - L:r - L]


def _compose(f, box):
    l, t, r, b = box
    out = np.tile(BG, (b - t, r - l, 1))
    ox, oy = -l - f.anchor_x, -t - f.anchor_y
    h, w = f.alpha.shape
    region = (slice(oy, oy + h), slice(ox, ox + w))
    if f.shadow is not None:
        s = f.shadow.astype(float)[..., None] / 255
        out[region] = out[region] * (1 - 0.6 * s)
    rgb = f.rgb.astype(float)
    if f.player is not None:
        p = f.player.astype(float)[..., None] / 255
        lum = rgb.mean(axis=2, keepdims=True) / 255
        rgb = rgb * (1 - p) + p * PLAYER * (0.4 + 1.2 * lum)
    a = f.alpha[..., None]
    out[region] = np.where(a, rgb, out[region])
    return np.clip(out, 0, 255).astype(np.uint8)


def crop(f):
    """Bounding box of what is drawn, around the anchor."""
    used = f.alpha.copy()
    if f.shadow is not None:
        used |= f.shadow > 0
    ys, xs = np.nonzero(used)
    if len(xs) == 0:
        return (0, 0, 1, 1)
    return (xs.min() - f.anchor_x, ys.min() - f.anchor_y, xs.max() + 1 - f.anchor_x, ys.max() + 1 - f.anchor_y)


def main():
    out, spec, files = sys.argv[1], sys.argv[2], sys.argv[3:]
    sprites = [smxconv.read_sprite(p) for p in files]
    n = len(sprites[0].frames)
    per = n // 16
    if ":" in spec:
        d, ks = spec.split(":")
        frames = [int(d) * per + int(k) for k in ks.split(",")]
    else:
        frames = [int(k) for k in spec.split(",")]
    rows = []
    for s in sprites:
        per_s = len(s.frames) // 16
        rows.append([s.frames[min(i if per_s == per else (i // per) * per_s + (i % per) * per_s // per, len(s.frames) - 1)] for i in frames])
    boxes = [crop(f) for row in rows for f in row]
    box = (min(b[0] for b in boxes) - 4, min(b[1] for b in boxes) - 4,
           max(b[2] for b in boxes) + 4, max(b[3] for b in boxes) + 4)
    tiles = [[compose(f, box) for f in row] for row in rows]
    sheet = np.concatenate([np.concatenate(r, axis=1) for r in tiles], axis=0)
    img = Image.fromarray(sheet)
    img = img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST)
    img.save(out)
    print(out, img.size, "frames", frames, "per direction", per)


main()
