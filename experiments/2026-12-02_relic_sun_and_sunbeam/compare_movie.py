"""The relic's sun from the user's movie beside 13, 14 and 15, at the movie's zoom and the usual one."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala"))
from mandala import sld  # noqa: E402

MOVIE = ROOT / "input_data/4_units_animals/priests/carry_2022/AoE2DE_s_yL8Tb12RUt.gif"
ICONS = ROOT / "output/4_units_animals/priests/relic_icons"
OUT = ICONS / "15_sunbeam-as-in-game/compare_with_the_relic.png"
ZOOM = 1.483                    # the movie shows x2 sprite pixels this large (the icon's rim: 129 px for 87)
GROUND = (140, 146, 64)         # the movie's grass next to the relic
SHOWN = [("13_sunbeam-slow-walking-slow", 190), ("14_sunbeam-tall", 199), ("15_sunbeam-as-in-game", 199)]
BOX = (230, 250)                # what is shown around a sun's middle, in movie pixels


def sprite_sun(folder, centre):
    """The first walking frame of direction 2 on grass, at the movie's zoom, cut around its sun."""
    frames = sld.read_frames(ICONS / folder / "u_monk_west_carrywalkA_x2.sld")
    f = frames[2 * (len(frames) // 16)]
    sld._smxconv()
    from smxconv import convert
    rgb = np.asarray(f.rgb, np.uint8).copy()
    drawn = np.asarray(f.alpha, bool)
    if f.player is not None:                    # the player's colour, blue, as the game shows it
        tinted = drawn & (f.player > 0)
        rgb[tinted] = convert.tint_blue(f.rgb[tinted], f.player[tinted])
    img = np.where(drawn[..., None], rgb, np.array(GROUND, np.uint8))
    big = Image.fromarray(img).resize((round(f.width * ZOOM), round(f.height * ZOOM)), Image.BILINEAR)
    cx, cy = f.anchor_x * ZOOM, (f.anchor_y - centre) * ZOOM
    w, h = BOX
    canvas = Image.new("RGB", BOX, GROUND)
    canvas.paste(big, (round(w / 2 - cx), round(h / 2 - cy)))
    return canvas


def movie_sun():
    im = Image.open(MOVIE)
    im.seek(0)
    w, h = BOX
    cx, cy = 430.8, 426.4               # the middle of the ellipse through its ray tips
    return im.convert("RGB").crop((round(cx - w / 2), round(cy - h / 2), round(cx + w / 2), round(cy + h / 2)))


def main():
    shots = [("the relic, in the game", movie_sun())] + [(name.split("_", 1)[0] + " " + name.split("_", 1)[1],
                                                           sprite_sun(name, centre)) for name, centre in SHOWN]
    w, h = BOX
    small = [s.resize((round(w * 0.5 / ZOOM), round(h * 0.5 / ZOOM)), Image.LANCZOS) for _, s in shots]
    sw, sh = small[0].size
    sheet = Image.new("RGB", (len(shots) * (w + 8), 18 + h + 8 + sh * 2 + 18), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    for k, ((label, shot), little) in enumerate(zip(shots, small)):
        x = k * (w + 8)
        draw.text((x + 4, 3), label, fill=(255, 255, 255))
        sheet.paste(shot, (x, 18))
        sheet.paste(little.resize((sw * 2, sh * 2), Image.NEAREST), (x + (w - sw * 2) // 2, 18 + h + 8))
    draw.text((4, sheet.height - 15), "above: as zoomed in as the movie; below: the usual zoom, each pixel shown twice as large",
              fill=(200, 200, 200))
    sheet.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
