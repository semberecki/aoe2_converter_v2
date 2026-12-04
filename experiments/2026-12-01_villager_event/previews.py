"""Preview sheets: the game / the 2024 SLD / the rebuilt mod, aligned on the anchor."""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
from PIL import Image, ImageDraw
import smxconv

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
OUT = ROOT / "new_mandala/output/4_units_animals/villager_event"
GAME = SRC / "game"
GR = "resources/_common/drs/graphics"
STEW = "[sempire] sld 94072_Villager Event - Herdable Stew"
BANQUET = "[sempire] sld 94070_Villager Event - Boar Banquet"
BOXERS = "[sempire] sld 94071_Villager Event - Boxer Villagers"
BG = np.array([110, 140, 90], float)
PLAYER = np.array([40, 70, 230], float)
cache = {}


def frames(path):
    if path not in cache:
        cache[path] = smxconv.read_sprite(path).frames if path.exists() else None
    return cache[path]


def used_box(f):
    used = f.alpha | (f.shadow > 0 if f.shadow is not None else False)
    ys, xs = np.nonzero(used)
    if not len(xs):
        return (0, 0, 1, 1)
    return (xs.min() - f.anchor_x, ys.min() - f.anchor_y, xs.max() + 1 - f.anchor_x, ys.max() + 1 - f.anchor_y)


def draw(f, box):
    l, t, r, b = box
    out = np.tile(BG, (b - t, r - l, 1))
    if f is None:
        return out
    h, w = f.alpha.shape
    L, T = min(l, -f.anchor_x), min(t, -f.anchor_y)
    R, B = max(r, w - f.anchor_x), max(b, h - f.anchor_y)
    big = np.tile(BG, (B - T, R - L, 1))
    sl = (slice(-T - f.anchor_y, -T - f.anchor_y + h), slice(-L - f.anchor_x, -L - f.anchor_x + w))
    if f.shadow is not None:
        big[sl] *= 1 - 0.6 * f.shadow.astype(float)[..., None] / 255
    rgb = f.rgb.astype(float)
    if f.player is not None:
        p = f.player.astype(float)[..., None] / 255
        rgb = rgb * (1 - p) + p * PLAYER * (0.4 + 1.2 * rgb.mean(2, keepdims=True) / 255)
    big[sl] = np.where(f.alpha[..., None], rgb, big[sl])
    return big[t - T:b - T, l - L:r - L]


def sheet(rows, scale, title):
    """rows: [(label, [frame or None, ...])]"""
    boxes = [used_box(f) for _l, fs in rows for f in fs if f is not None]
    box = (min(b[0] for b in boxes) - 4, min(b[1] for b in boxes) - 4,
           max(b[2] for b in boxes) + 4, max(b[3] for b in boxes) + 4)
    pics = [np.concatenate([draw(f, box) for f in fs], axis=1) for _l, fs in rows]
    width = max(p.shape[1] for p in pics)
    pics = [np.pad(p, ((0, 0), (0, width - p.shape[1]), (0, 0)), constant_values=255) for p in pics]
    img = Image.fromarray(np.clip(np.concatenate(pics, 0), 0, 255).astype(np.uint8))
    img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    label_w = 150
    canvas = Image.new("RGB", (img.width + label_w, img.height + 24), "white")
    canvas.paste(img, (label_w, 24))
    d = ImageDraw.Draw(canvas)
    d.text((6, 6), title, fill="black")
    row_h = img.height // len(rows)
    for i, (label, _fs) in enumerate(rows):
        d.text((6, 24 + i * row_h + row_h // 2 - 6), label, fill="black")
    return canvas


def pick(path, direction, ks):
    fs = frames(path)
    if fs is None:
        return [None] * len(ks)
    per = len(fs) // 16
    return [fs[direction * per + (k if k >= 0 else per + k)] for k in ks]


def save(img, name):
    (OUT / "previews").mkdir(exist_ok=True)
    img.save(OUT / "previews" / name)
    print(name, img.size)


D = 4  # direction shown
# 1. the stew on a mod animal: death frames and the start of the decay
for animal, pdeath in (("cow_brown", 45), ("sheep", 30)):
    ks = [0, pdeath // 3, 2 * pdeath // 3, -3, -2, -1]
    rows = []
    for label, base in (("game", GAME), ("2024 SLD", SRC / STEW / GR), ("rebuilt", OUT / STEW / GR)):
        rows.append((label, pick(base / f"a_herd_{animal}_deathA_x2.sld", D, ks)
                     + pick(base / f"a_herd_{animal}_decayA_x2.sld", D, [0, 15])))
    save(sheet(rows, 2, f"{animal}: death frames {ks} of direction {D}, then decay frames 0 and 15"),
         f"stew_{animal}.png")

# 2. the animals the mod did not have
rows = []
for animal, death in (("argali", "death"), ("capybara", "deathA"), ("chicken_white", "deathA"),
                      ("llama_white", "deathA")):
    decay = death.replace("death", "decay")
    rows.append((animal, pick(GAME / f"a_herd_{animal}_{death}_x2.sld", D, [-2])
                 + pick(OUT / STEW / GR / f"a_herd_{animal}_{death}_x2.sld", D, [-3, -2, -1])
                 + pick(OUT / STEW / GR / f"a_herd_{animal}_{decay}_x2.sld", D, [0, 20])))
save(sheet(rows, 2, f"new herdables, direction {D}: game's last-but-one | rebuilt: 3 last death frames | decay 0 and 20"),
     "stew_new_animals.png")

# 3. the platter: boar, tapir (2024: the boar's dying), javelina
rows = []
for animal in ("boar", "tapir", "javelina"):
    for label, base in (("2024 SLD", SRC / BANQUET / GR), ("rebuilt", OUT / BANQUET / GR)):
        if label == "2024 SLD" and animal == "javelina":
            continue
        rows.append((f"{animal} {label}", pick(base / f"a_hunt_{animal}_deathA_x2.sld", D, [10, -3, -2, -1])
                     + pick(base / f"a_hunt_{animal}_decayA_x2.sld", D, [0, 15])))
save(sheet(rows, 2, f"banquet, direction {D}: death frames 10, last three | decay 0 and 15"), "banquet.png")

# 4. the boxers, zoomed: the 2024 SLD against the fresh conversion
for sex in ("male", "female"):
    name = f"u_vil_{sex}_villager_attackA_x2.sld"
    ks = [0, 8, 16, 24, 32]
    rows = [(label, pick(base / name, D, ks)) for label, base in
            (("2024 SLD", SRC / BOXERS / GR), ("rebuilt", OUT / BOXERS / GR))]
    rows.insert(0, ("game (knife)", pick(GAME / name, D, ks)))
    save(sheet(rows, 3, f"{sex} villager attack, direction {D}, frames {ks}"), f"boxer_{sex}.png")
