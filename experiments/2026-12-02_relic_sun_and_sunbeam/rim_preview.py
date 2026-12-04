"""A preview of thicker player-colour rims on v2's sun, drawn over the Saracen monk's frames
without making SLD files. Runs on super; writes into output/4_units_animals/priests/priest_sunbeam_mod/rim_preview."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala"))
sys.path.insert(0, str(ROOT / "mandala/scripts"))
from mandala import sld  # noqa: E402
import animal_previews  # noqa: E402
import priest_sunbeam_mod as mod  # noqa: E402
import relic_icon_propositions as propositions  # noqa: E402

VARIANTS = [(f"round, {w} px", w, True) for w in (6, 7, 8, 9, 10, 11, 12)]     # (label, RIM, ROUND)
OUT = mod.OUTPUT / "rim_preview"
SOURCES = [("Saracen monk standing", ROOT / "input_data/4_units_animals/priests/game/u_monk_orie_carryidleA_x2.sld", 0.05),
           ("Saracen monk walking", ROOT / "input_data/4_units_animals/priests/game/u_monk_orie_carrywalkA_x2.sld", 0.0142)]
SIZE = (300, 440)                # a picture: the anchor at (150, 400)
ANCHOR = (150, 400)
GRASS = np.array(animal_previews.GRASS, np.uint8)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)


def drawn(frame, icon, middle):
    """A frame on grass with the icon drawn as the mod draws it: the sun and rim over the unit,
    the glow only where the frame is empty; player colour shown blue."""
    out = np.broadcast_to(GRASS, (SIZE[1], SIZE[0], 3)).copy()
    unit = np.zeros((SIZE[1], SIZE[0]), bool)
    x0, y0 = ANCHOR[0] - frame.anchor_x, ANCHOR[1] - frame.anchor_y
    image = animal_previews.on_grass(frame)
    h, w = image.shape[:2]
    out[y0:y0 + h, x0:x0 + w] = image
    unit[y0:y0 + h, x0:x0 + w] = np.asarray(frame.alpha, bool)
    mx, my = middle
    ih, iw = icon.front.shape
    top, left = ANCHOR[1] - propositions.CENTRE - my, ANCHOR[0] - mx
    part = (slice(top, top + ih), slice(left, left + iw))
    show = icon.front | (icon.back & ~unit[part])
    region = out[part]
    region[show] = icon.colour[show]
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stills = {}
    for name, rim, round_ in VARIANTS:
        mod.RIM, mod.ROUND = rim, round_
        mod.sunbeam.cache_clear()
        pictures, middle = mod.sunbeam(60)
        for label, path, seconds in SOURCES:
            frames = sld.read_frames(path)
            each = len(frames) // 16
            one = frames[2 * each:3 * each]
            shots = [drawn(f, pictures[i * len(pictures) // each], middle) for i, f in enumerate(one)]
            stills[(name, label)] = shots[0]
            # the GIF: one direction at the game's speed, the usual zoom and full size
            every = 2 if seconds < 0.02 else 1
            gif = []
            for shot in shots[::every]:
                full = Image.fromarray(shot)
                half = full.resize((SIZE[0] // 2, SIZE[1] // 2), Image.BOX)
                both = Image.new("RGB", (SIZE[0] + SIZE[0] // 2 + 8, SIZE[1]), tuple(GRASS))
                both.paste(half, (0, SIZE[1] // 2))
                both.paste(full, (SIZE[0] // 2 + 8, 0))
                gif.append(both)
            kind = "standing" if "standing" in label else "walking"
            gif[0].save(OUT / f"rim{rim}{'_round' if round_ else ''}_{kind}.gif", save_all=True, append_images=gif[1:],
                        duration=round(seconds * every * 1000), loop=0)
    # today's sun (output/4_units_animals/priests/icons, unit_icons.py) on the same monk, for comparison
    today = sld.read_frames(ROOT / "output/4_units_animals/priests/icons/u_monk_orie_carryidleA_x2.sld")
    frame = today[2 * (len(today) // 16)]
    base = np.broadcast_to(GRASS, (SIZE[1], SIZE[0], 3)).copy()
    image = animal_previews.on_grass(frame)
    x0, y0 = ANCHOR[0] - frame.anchor_x, ANCHOR[1] - frame.anchor_y
    base[y0:y0 + image.shape[0], x0:x0 + image.shape[1]] = image
    columns = [(name, stills[(name, "Saracen monk standing")]) for name, _, _ in VARIANTS] + [
        ("today's sun (before the mod)", base)]
    # the sheet: each width, the sun close up at full size, the standing monk at full size and
    # at the usual zoom
    cell_w, cell_h = 300, 300
    sheet = Image.new("RGB", (len(columns) * (cell_w + 8), 28 + cell_h + 8 + 230 + 8 + 120), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    for k, (label, picture) in enumerate(columns):
        x = k * (cell_w + 8)
        shot = Image.fromarray(picture)
        draw.text((x + 6, 6), label, fill=(255, 255, 255), font=FONT)
        sun = shot.crop((ANCHOR[0] - 75, ANCHOR[1] - 190 - 75, ANCHOR[0] + 75, ANCHOR[1] - 190 + 75))
        sheet.paste(sun.resize((cell_w, cell_h), Image.NEAREST), (x, 28))
        sheet.paste(shot.crop((40, 150, 260, 380)), (x + 40, 28 + cell_h + 8))
        half = shot.resize((SIZE[0] // 2, SIZE[1] // 2), Image.BOX).crop((20, 75, 130, 195))
        sheet.paste(half, (x + 95, 28 + cell_h + 8 + 230 + 8))
    sheet.save(OUT / "round_widths_6_to_12.png")
    print(OUT, sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
