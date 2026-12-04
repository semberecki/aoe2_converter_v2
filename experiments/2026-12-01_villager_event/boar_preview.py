"""Animated previews of the boar's death and decay: the rebuilt banquet above the official one.

boar_dying.gif       the death at the game's speed (45 frames, 1.1 s), its last frame held (the carcass
                     while it has food), then the decay 10 times faster
boar_dying_slow.gif  the death at a quarter of the game's speed, the held last frame, the decay's start
Four directions side by side, x2 files drawn twice as large, on grass with their shadows.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import smxconv

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
OUT = ROOT / "new_mandala/output/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
ROWS = [("rebuilt: the game's dying boar, the platter at the end",
         OUT / "[sempire] sld 94070_Villager Event - Boar Banquet" / GR),
        ("official 60287: the platter from the moment it is killed",
         SRC / "60287_[Villager] Boar Banquet" / GR)]
DIRECTIONS = [0, 4, 8, 12]
DEATH, DECAY = 45, 30                    # frames a direction
DEATH_MS, DECAY_MS = 24.4, 1000          # a frame, from the game's data
BG = np.array([110, 140, 90], float)
LABEL_H, PAD = 26, 8
SCALE = 2                                # sprites drawn this many times as large


def load(folder, name):
    return smxconv.read_sprite(folder / f"{name}_x2.sld").frames


def box_of(fs):
    """The box, around the anchor, that holds everything drawn in these frames."""
    l = t = 10 ** 6
    r = b = -10 ** 6
    for f in fs:
        used = f.alpha | (f.shadow > 0 if f.shadow is not None else False)
        ys, xs = np.nonzero(used)
        if len(xs):
            l, t = min(l, xs.min() - f.anchor_x), min(t, ys.min() - f.anchor_y)
            r, b = max(r, xs.max() + 1 - f.anchor_x), max(b, ys.max() + 1 - f.anchor_y)
    return l - PAD, t - PAD, r + PAD, b + PAD


def draw(f, box):
    l, t, r, b = box
    out = np.tile(BG, (b - t, r - l, 1))
    h, w = f.alpha.shape
    y0, x0 = -f.anchor_y - t, -f.anchor_x - l          # where the frame's corner lies in the box
    ys, xs = slice(max(0, -y0), min(h, b - t - y0)), slice(max(0, -x0), min(w, r - l - x0))
    oy, ox = slice(ys.start + y0, ys.stop + y0), slice(xs.start + x0, xs.stop + x0)
    if f.shadow is not None:
        out[oy, ox] *= 1 - 0.6 * f.shadow[ys, xs].astype(float)[..., None] / 255
    a = f.alpha[ys, xs]
    out[oy, ox][a] = f.rgb[ys, xs][a]
    return out


rows = []
for label, folder in ROWS:
    rows.append((label, load(folder, "a_hunt_boar_deathA"), load(folder, "a_hunt_boar_decayA")))
boxes = []
for d in DIRECTIONS:
    fs = [f for _l, death, decay in rows for f in death[d * DEATH:(d + 1) * DEATH] + decay[d * DECAY:(d + 1) * DECAY]]
    boxes.append(box_of(fs))
cell_h = max(b[3] - b[1] for b in boxes)
boxes = [(l, t, r, t + cell_h) for l, t, r, _b in boxes]      # every cell as tall as the tallest
cell_w = [b[2] - b[0] for b in boxes]
font = ImageFont.load_default(size=15)


def picture(k_death, k_decay, caption):
    """One GIF frame: every row and direction at death frame k_death, or decay frame k_decay."""
    width = sum(cell_w) * SCALE
    img = Image.new("RGB", (width, LABEL_H + len(rows) * (cell_h * SCALE + LABEL_H)), "white")
    d = ImageDraw.Draw(img)
    d.text((6, 5), caption, fill="black", font=font)
    for i, (label, death, decay) in enumerate(rows):
        top = LABEL_H + i * (cell_h * SCALE + LABEL_H)
        d.text((6, top + 5), label, fill="black", font=font)
        x = 0
        for j, dirn in enumerate(DIRECTIONS):
            f = death[dirn * DEATH + k_death] if k_decay is None else decay[dirn * DECAY + k_decay]
            cell = draw(f, boxes[j])
            cell = Image.fromarray(np.clip(cell, 0, 255).astype(np.uint8))
            img.paste(cell.resize((cell.width * SCALE, cell.height * SCALE), Image.NEAREST), (x, top + LABEL_H))
            x += cell_w[j] * SCALE
    return img


def death_delays(scale):
    """Frame delays in ms; GIF counts in 10 ms, so 24.4 ms alternates between 20 and 30."""
    out, t, shown = [], 0.0, 0
    for k in range(DEATH):
        t += DEATH_MS * scale
        ms = int(round(t / 10) * 10) - shown
        out.append(max(ms, 20))
        shown += out[-1]
    return out


def save(path, frames, delays):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=delays, loop=0, optimize=False)
    print(f"{path.name}: {len(frames)} frames, {sum(delays) / 1000:.1f} s, {path.stat().st_size / 1e6:.1f} MB")


# at the game's speed
frames, delays = [picture(0, None, "the boar is killed")], [600]
for k, ms in enumerate(death_delays(1)):
    frames.append(picture(k, None, f"dying: frame {k + 1} of {DEATH} (the game's speed, 1.1 s)"))
    delays.append(ms)
frames.append(picture(DEATH - 1, None, "the carcass: the death's last frame, while it has food (held 2 s here)"))
delays.append(2000)
for k in range(DECAY):
    frames.append(picture(None, k, f"food gone, decay: frame {k + 1} of {DECAY} (10 times faster than the game's 30 s)"))
    delays.append(DECAY_MS // 10)
delays[-1] = 800
save(OUT / "previews" / "boar_dying.gif", frames, delays)

# the death slowed down
frames, delays = [picture(0, None, "the boar is killed")], [600]
for k, ms in enumerate(death_delays(4)):
    frames.append(picture(k, None, f"dying: frame {k + 1} of {DEATH} (a quarter of the game's speed)"))
    delays.append(ms)
frames.append(picture(DEATH - 1, None, "the carcass: the death's last frame, while it has food (held 2 s here)"))
delays.append(2000)
for k in range(3):
    frames.append(picture(None, k, f"food gone, decay: frame {k + 1} of {DECAY}"))
    delays.append(500)
delays[-1] = 1200
save(OUT / "previews" / "boar_dying_slow.gif", frames, delays)
