"""5 against 5 without its beam of light, two pictures each, full and half size."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala/scripts"))
sys.path.insert(0, str(ROOT / "mandala"))
import relic_icon_propositions as r  # noqa: E402

GRASS = np.array([92, 122, 60], np.float32)


def tile(p, label):
    img = np.where((p.front | p.back)[..., None], p.colour, GRASS).astype(np.uint8)
    img = img[200 - 95:200 + 180, 120 - 95:120 + 95]
    im = Image.fromarray(img)
    half = im.resize((im.width // 2, im.height // 2), Image.BOX)
    out = Image.new("RGB", (im.width + half.width + 6, im.height + 14), (0, 0, 0))
    out.paste(im, (0, 14)); out.paste(half, (im.width + 6, 14))
    ImageDraw.Draw(out).text((2, 1), label, fill=(255, 255, 255))
    return out


def main():
    frames = r.mod_frames()
    tiles = []
    for step in (0, 13):
        rgb, op = r.placed(frames[step * len(frames) // 60])
        tiles.append(tile(r.picture(rgb, op, r.glow_and_beam(op), rim=r.RIM), f"5, picture {step + 1}"))
        tiles.append(tile(r.picture(rgb, op, r.glow(op), r.GLOW_GOLD, rim=r.RIM), "no beam"))
        tiles.append(tile(r.picture(rgb, op, r.glow(op), r.GLOW_GOLD, rim=r.RIM, solid=0.9), "no beam, solid 0.9"))
    w, h = tiles[0].size
    sheet = Image.new("RGB", (3 * (w + 4), 2 * (h + 4)))
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % 3) * (w + 4), (k // 3) * (h + 4)))
    sheet.save(Path.home() / "intel/aoe2-mods-ai/new_mandala/experiments/2026-12-02_relic_sun_and_sunbeam/nobeam.png")


if __name__ == "__main__":
    main()
