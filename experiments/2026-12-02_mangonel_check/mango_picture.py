"""On super: a picture of the mangonel idle, frame 1 - whole frame, then the unit enlarged:
the game's own | installed in the mod | today's build | where installed and today's differ."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

MIRROR = Path.home() / "intel" / "aoe2-mods-ai" / "new_mandala"
sys.path.insert(0, str(MIRROR / "mandala"))
from mandala import compare, slx    # noqa: E402

S = Path.home() / "intel" / "aoe2-mods-ai" / "new_mandala" / "experiments" / "2026-12-02_mangonel_check" / "slx"
NAME = "u_sie_mangonel_idleA_x2"
GROUND = np.array([96, 112, 72], np.uint8)
MAGENTA = np.array([255, 0, 255], np.uint8)
ZOOM = 3
BOX = (-135, -120, 115, 60)          # left, top, right, bottom from the anchor


def load(key, index=0):
    p = slx.read_project(S / key / NAME / f"{NAME}.slx")
    return p.load(p.entries[index])


def on_ground(frame):
    """The frame as on the map: empty pixels show the ground, shadow pixels darken it."""
    image, mask = frame.image, frame.mask
    out = image.copy()
    empty = (mask == MAGENTA).all(axis=2)
    shadow = (mask == np.array([255, 0, 0], np.uint8)).all(axis=2)
    out[empty] = GROUND
    light = image[..., 0:1].astype(float) / 255          # shadow colour (level, 0, level)
    out[shadow] = (GROUND * light[shadow]).astype(np.uint8)
    return out


def crop(frame, image=None):
    l, t, r, b = BOX
    frame = frame.with_room(-l, -t, r, b, grid=1)
    x, y = frame.anchor
    pic = on_ground(frame) if image is None else image(frame)
    return pic[y + t:y + b, x + l:x + r]


org, game, fresh = load("org"), load("game"), load("fresh")
g2, f2 = compare.on_common_canvas(game, fresh)
diff = compare.differing(g2.image, f2.image)
crops = [crop(org), crop(g2), crop(f2)]
red = np.where(diff[..., None], np.array([255, 40, 40], np.uint8), np.array([30, 30, 30], np.uint8))
from dataclasses import replace
d = crop(replace(g2, image=red.astype(np.uint8), mask=np.full_like(g2.mask, 255)),
         image=lambda fr: fr.image)
panels = [Image.fromarray(c).resize((c.shape[1] * ZOOM, c.shape[0] * ZOOM), Image.NEAREST)
          for c in crops + [d]]
labels = ["the game's own mangonel", "installed in [sempire] manadala mango",
          "today's build (output/4_units_animals/mangonel)", f"red: {int(diff.sum())} pixels differ (installed vs today)"]

whole = Image.fromarray(on_ground(f2))
whole = whole.resize((whole.width // 2, whole.height // 2), Image.LANCZOS)
pw, ph = panels[0].size
W = max(whole.width, 2 * pw + 30)
H = 40 + whole.height + 40 + 2 * (ph + 40)
sheet = Image.new("RGB", (W, H), (245, 245, 245))
draw = ImageDraw.Draw(sheet)
draw.text((10, 12), "idle, frame 1, whole frame at half size: the ring at 7 tiles, the mangonel in the middle "
          "(the ring is identical in all versions)", fill=(0, 0, 0))
sheet.paste(whole, (0, 40))
ax, ay = f2.anchor[0] // 2, f2.anchor[1] // 2 + 40
draw.rectangle([ax + BOX[0] // 2, ay + BOX[1] // 2, ax + BOX[2] // 2, ay + BOX[3] // 2], outline=(255, 255, 0), width=2)
top = 40 + whole.height + 40
for i, (panel, label) in enumerate(zip(panels, labels)):
    x = (i % 2) * (pw + 30)
    y = top + (i // 2) * (ph + 40)
    draw.text((x + 4, y - 18), label + f"  (x{ZOOM})", fill=(0, 0, 0))
    sheet.paste(panel, (x, y))
out = Path.home() / "intel" / "aoe2-mods-ai" / "new_mandala" / "experiments" / "2026-12-02_mangonel_check" / "mangonel_idle_compare.png"
sheet.save(out)
print(out, sheet.size)
