"""First pictures of 14 and 15 with a few settings, beside the relic's sun from the movie."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala/scripts"))
sys.path.insert(0, str(ROOT / "mandala"))
import relic_icon_propositions as r  # noqa: E402

GROUND = np.array([140, 146, 64], np.float32)        # the movie's grass near the relic


def tile(p, label):
    drawn = p.front | p.back
    img = np.where(drawn[..., None], p.colour, GROUND).astype(np.uint8)
    img = img[200 - 75:200 + 75, 120 - 70:120 + 70]
    im = Image.fromarray(img)
    half = im.resize((im.width // 2, im.height // 2), Image.BOX).resize(im.size, Image.NEAREST)
    both = Image.new("RGB", (im.width * 2 + 4, im.height + 14), (0, 0, 0))
    both.paste(im, (0, 14)); both.paste(half, (im.width + 4, 14))
    ImageDraw.Draw(both).text((2, 1), label, fill=(255, 255, 255))
    return both


def main():
    rgb, op = r.at(r.HALF, r.TALL)
    rgb0, op0 = r.at(r.HALF)
    tiles = [tile(r.picture(rgb0, op0, r.glow_and_beam(op0), rim=r.RIM), "13 (round)"),
             tile(r.picture(rgb, op, r.glow_and_beam(op, r.TALL), rim=r.RIM, tall=r.TALL), "14 tall")]
    for rays, rim in ((205, 2), (205, 3), (215, 2), (195, 2)):
        p = r.picture(rgb, op, r.HALO_SHARE * r.glow_and_beam(op, r.TALL), r.HALO, rim=rim, tall=r.TALL, rays=rays)
        tiles.append(tile(p, f"15 rays {rays} rim {rim}"))
    movie = Image.open(ROOT / "input_data/4_units_animals/priests/carry_2022/AoE2DE_s_yL8Tb12RUt.gif")
    movie.seek(0)
    # the relic's sun, brought to sprite pixels (the movie shows them 1.483 times as large) and
    # then to the icons' size (they draw the mod's frame 1.1 times as large as the game does)
    crop = movie.convert("RGB").crop((431 - 104, 426 - 111, 431 + 104, 426 + 111))
    k = 1.1 / 1.483
    crop = crop.resize((round(crop.width * k), round(crop.height * k)), Image.LANCZOS)
    t = Image.new("RGB", (140, 150), tuple(GROUND.astype(int)))
    t.paste(crop, ((140 - crop.width) // 2, (150 - crop.height) // 2))
    tiles.insert(0, tile_from_image(t, "game, relic"))
    sheet = Image.new("RGB", (max(t.width for t in tiles), sum(t.height + 4 for t in tiles)))
    y = 0
    for t in tiles:
        sheet.paste(t, (0, y)); y += t.height + 4
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    sheet.save(Path.home() / "intel/aoe2-mods-ai/new_mandala/experiments/2026-12-02_relic_sun_and_sunbeam/looks.png")


def tile_from_image(im, label):
    half = im.resize((im.width // 2, im.height // 2), Image.BOX).resize(im.size, Image.NEAREST)
    both = Image.new("RGB", (im.width * 2 + 4, im.height + 14), (0, 0, 0))
    both.paste(im, (0, 14)); both.paste(half, (im.width + 4, 14))
    ImageDraw.Draw(both).text((2, 1), label, fill=(255, 255, 255))
    return both


if __name__ == "__main__":
    main()
