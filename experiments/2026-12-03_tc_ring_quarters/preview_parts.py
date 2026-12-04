"""Pictures of the town center's four sprites, each alone and all together, as on the ground.

    .venv\\Scripts\\python.exe ..\\experiments\\2026-12-03_tc_ring_quarters\\preview_parts.py VERSION_FOLDER OUT_FOLDER [MAP]

VERSION_FOLDER holds the four SLD files (b_dark_town_center_age1_{main,center,
front,back}_x2.sld), e.g. output/5_buildings_walls/town_center_dark/11_tc-dark-ranges-upper-left-in-main.
Writes <part>.png and all.png to OUT_FOLDER: every picture on the same canvas
around the one anchor all four are drawn at, a quarter of the size, on a
grass colour; shadow darkens the ground, the frame of the sprite is outlined
and the anchor marked. And sheet.png: all of them on one sheet, half that
size again, first of all MAP if given - the parts.png check_ring_parts.py
writes (the rings coloured by the sprite that holds them), which is copied to
OUT_FOLDER too. Runs in some seconds (four files), on this PC or on super.

The previews kept in the version folders (<version>/preview, versions 11 to
14) were made so on super on 2026-12-03, each after check_ring_parts.py for
that version, with OUT_FOLDER <version folder>/preview and MAP out/parts.png.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "mandala"))
from mandala import sld                                 # noqa: E402
from mandala.frame import MASK_EMPTY, MASK_SHADOW       # noqa: E402
from mandala.range_ring import ring_reach               # noqa: E402

FOLDER, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MAP = Path(sys.argv[3]) if len(sys.argv) > 3 else None
PARTS = ["main", "center", "front", "back"]
COLOURS = {"main": (235, 80, 60), "center": (70, 200, 90), "front": (70, 140, 245),
           "back": (245, 195, 50)}
GROUND = np.array((112, 138, 78), np.float32)
SCALE = 4
RX, RY = ring_reach(28, 3, 0)
MARGIN = 24
W, H = 2 * (RX + MARGIN), 2 * (RY + MARGIN)
AX, AY = RX + MARGIN, RY + MARGIN


def lay(canvas, frame):
    """Draw the frame onto the canvas (float RGB), its anchor on the canvas's."""
    x0, y0 = AX - frame.anchor[0], AY - frame.anchor[1]
    region = canvas[y0:y0 + frame.height, x0:x0 + frame.width]
    mask, image = frame.mask, frame.image.astype(np.float32)
    shadow = np.all(mask == MASK_SHADOW, axis=2)
    solid = ~np.all(mask == MASK_EMPTY, axis=2) & ~shadow
    # a shadow pixel is magenta darkened by the shadow's strength: (255 - d, 0, 255 - d)
    strength = 1 - image[..., 0] / 255
    region[shadow] *= (1 - 0.85 * strength[shadow])[:, None]
    region[solid] = image[solid]
    return x0, y0


def finish(canvas, boxes, title):
    small = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).resize(
        (W // SCALE, H // SCALE), Image.BOX)
    draw = ImageDraw.Draw(small)
    for part, (x0, y0, width, height) in boxes:
        draw.rectangle((x0 // SCALE, y0 // SCALE, (x0 + width) // SCALE - 1,
                        (y0 + height) // SCALE - 1), outline=COLOURS[part], width=2)
    ax, ay = AX // SCALE, AY // SCALE
    draw.line((ax - 12, ay, ax + 12, ay), fill=(255, 255, 255))
    draw.line((ax, ay - 12, ax, ay + 12), fill=(255, 255, 255))
    for i, line in enumerate(title):
        draw.text((12, 10 + 16 * i), line, fill=(255, 255, 255))
    return small


frames = {part: sld.slx_frames(FOLDER / f"b_dark_town_center_age1_{part}_x2.sld")[0]
          for part in PARTS}
OUT.mkdir(parents=True, exist_ok=True)
together = np.empty((H, W, 3), np.float32)
together[:] = GROUND
boxes = []
for part in ["back", "main", "center", "front"]:            # the order the game sorts them
    frame = frames[part]
    canvas = np.empty((H, W, 3), np.float32)
    canvas[:] = GROUND
    x0, y0 = lay(canvas, frame)
    lay(together, frame)
    box = (part, (x0, y0, frame.width, frame.height))
    boxes.append(box)
    finish(canvas, [box], [f"{part}: frame {frame.width} x {frame.height}",
                           "outline = its frame, cross = the anchor all four share"]
           ).save(OUT / f"{part}.png")
    print(f"{part}: {frame.width} x {frame.height} -> {OUT / (part + '.png')}")
finish(together, boxes, ["all four together",
                         "frames: main red, center green, front blue, back yellow"]
       ).save(OUT / "all.png")
print(f"all -> {OUT / 'all.png'}")

# everything on one sheet, two pictures a row
panels = []
if MAP is not None:
    Image.open(MAP).save(OUT / "parts.png")
    panels.append(("which sprite holds what: red main, green center, blue front, yellow back, "
                   "white more than one", OUT / "parts.png"))
panels += [(part, OUT / f"{part}.png") for part in PARTS + ["all"]]
width, height, gap, label = W // SCALE // 2, H // SCALE // 2, 4, 22
rows = -(-len(panels) // 2)
sheet = Image.new("RGB", (2 * width + 3 * gap, rows * (height + label + gap) + gap), (20, 20, 20))
draw = ImageDraw.Draw(sheet)
for i, (title, path) in enumerate(panels):
    x, y = gap + (i % 2) * (width + gap), gap + (i // 2) * (height + label + gap)
    draw.text((x + 4, y + 4), f"{FOLDER.resolve().name} - {title}", fill=(255, 255, 255))
    sheet.paste(Image.open(path).convert("RGB").resize((width, height), Image.BOX), (x, y + label))
sheet.save(OUT / "sheet.png")
print(f"sheet -> {OUT / 'sheet.png'}")
