r"""Side by side: five old interface mods and the game's own files they replace.

The folder input_data\1_interface\small_ui_mods\mods holds five mods from the
game's mods\subscribed: Tooltip Background Remover (2019), [KoBHV] Mouse
Cursor Set and [KoBHV] Knock Out Area Attack Cursor (2020), Improved Control
Group Numbers (2020) and Better Civ Emblems (kept up to date by its author).
This script draws each mod's pictures next to the game's current ones and
writes what it measured to report.txt beside them.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\other_mods_review.py            pictures and report
    .venv\Scripts\python.exe scripts\other_mods_review.py collect    copy the game's files first

`collect` copies the game's files that the mods replace into GAME (the game
is needed only for that step). Pictures go to OUTPUT, numbered.
"""
import io
import shutil
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import sld  # noqa: E402

# ---------------------------------------------------------------- settings
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE")
MODS = PROJECT.parent / "input_data" / "1_interface" / "small_ui_mods" / "mods"
GAME = PROJECT.parent / "input_data" / "1_interface" / "small_ui_mods" / "game"      # what `collect` copies
OUTPUT = PROJECT.parent / "output" / "1_interface" / "small_ui_mods" / "review"

GRASS = (92, 122, 60)
SAND = (214, 196, 150)
PANEL = (38, 34, 30)    # behind the civ emblems, about the score display's colour
MARK = (255, 40, 40)
GAP = 8
CURSOR_SCALE = 2
NUMBER_SCALE = 6        # FHD digits; the UHD ones are drawn at half this
TOOLTIP_OPACITIES = (128, 64)   # proposals: the game's tooltip at these out of 255
SMP_PALETTE = 0         # the palette the game's SMP digits are drawn with here
# -------------------------------------------------------------------------

TOOLTIP = "15311_Tooltip Background Remover"
KNOCKOUT = "17159_[KoBHV] Knock Out Area Attack Cursor"
CURSOR_SET = "17305_[KoBHV] Mouse Cursor Set"
EMBLEMS = "3259_Better Civ Emblems"
NUMBERS = "3526_Improved Control Group Numbers"

CURSORS = Path("resources") / "_common" / "cursors"
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"
LISTBOXES = Path("widgetui") / "textures" / "menu" / "listboxes"
CIVS = Path("widgetui") / "textures" / "menu" / "civs"
COLLECT = {CURSORS: "*.cur", GRAPHICS: "groupnum*.smp", LISTBOXES: "ttlistbox_*.png", CIVS: "*.png"}
NINE = ("tl", "tc", "tr", "cl", "c", "cr", "bl", "bc", "br")

report = []


def say(line=""):
    report.append(line)


def collect():
    for folder, pattern in COLLECT.items():
        (GAME / folder).mkdir(parents=True, exist_ok=True)
        for path in sorted((INSTALL / folder).glob(pattern)):
            shutil.copy2(path, GAME / folder / path.name)
        print(f"{folder}: {len(list((GAME / folder).glob(pattern)))} files")


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def put(canvas, rgba, x, y):
    """Alpha-blend an RGBA array onto the float RGB canvas at (x, y)."""
    h, w = rgba.shape[:2]
    a = rgba[..., 3:4] / 255.0
    canvas[y:y + h, x:x + w] = canvas[y:y + h, x:x + w] * (1 - a) + rgba[..., :3] * a


def to_image(canvas):
    return Image.fromarray(np.clip(canvas + 0.5, 0, 255).astype(np.uint8))


def bigger(rgba, scale):
    return rgba.repeat(scale, axis=0).repeat(scale, axis=1)


def drawn_box(alpha):
    ys, xs = np.nonzero(alpha)
    if not len(xs):
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


# ------------------------------------------------------------------ cursors

def read_dib(blob):
    """A 32-bit cursor image (BITMAPINFOHEADER, then BGRA rows, then the AND mask) -> RGBA."""
    _size, width, height2, _planes, bits = struct.unpack_from("<IiiHH", blob, 0)
    if bits != 32:
        raise ValueError(f"{bits}-bit cursor images are not read here")
    height = height2 // 2
    pixels = np.frombuffer(blob, np.uint8, width * height * 4, 40).reshape(height, width, 4)[::-1]
    rgba = pixels[..., [2, 1, 0, 3]].copy()
    if not rgba[..., 3].any():      # no alpha: the AND mask says what is drawn
        stride = (width + 31) // 32 * 4
        mask = np.frombuffer(blob, np.uint8, stride * height, 40 + width * height * 4)
        bits_ = np.unpackbits(mask.reshape(height, stride), axis=1)[::-1, :width]
        rgba[..., 3] = np.where(bits_ == 0, 255, 0)
    return rgba


def read_cur(path):
    """-> [(rgba, hotspot_x, hotspot_y)] for the images of a .cur file."""
    data = Path(path).read_bytes()
    _reserved, _kind, count = struct.unpack_from("<HHH", data, 0)
    images = []
    for i in range(count):
        _w, _h, _colours, _r, hx, hy, size, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * i)
        blob = data[offset:offset + size]
        if blob[:4] == b"\x89PNG":
            rgba = np.array(Image.open(io.BytesIO(blob)).convert("RGBA"))
        else:
            rgba = read_dib(blob)
        images.append((rgba, hx, hy))
    return images


def cursor_cell(path, cell):
    """The cursor drawn on grass, CURSOR_SCALE times, its hotspot framed in red."""
    canvas = np.zeros((cell, cell, 3)) + GRASS
    if path is None or not path.is_file():
        return canvas
    rgba, hx, hy = read_cur(path)[0]
    put(canvas, bigger(rgba, CURSOR_SCALE)[:cell, :cell], 0, 0)
    s = CURSOR_SCALE
    x0, y0 = hx * s - 1, hy * s - 1
    for x in range(x0, x0 + s + 2):
        for y in (y0, y0 + s + 1):
            if 0 <= x < cell and 0 <= y < cell:
                canvas[y, x] = MARK
    for y in range(y0, y0 + s + 2):
        for x in (x0, x0 + s + 1):
            if 0 <= x < cell and 0 <= y < cell:
                canvas[y, x] = MARK
    return canvas


def describe_cursor(path):
    if not path.is_file():
        return "-"
    rgba, hx, hy = read_cur(path)[0]
    h, w = rgba.shape[:2]
    box = drawn_box(rgba[..., 3] > 0)
    on = 0 <= hy < h and 0 <= hx < w and rgba[hy, hx, 3] > 0
    return f"{w}x{h} hotspot {hx},{hy}{'' if on else ' (on an empty pixel)'} drawn {box}"


def cursors():
    game_dir, set_dir = GAME / CURSORS, MODS / CURSOR_SET / CURSORS
    names = sorted({p.name[:-len("32x32.cur")] for p in game_dir.glob("*32x32.cur")})
    cell = 48 * CURSOR_SCALE
    label_h, per_row = 18, 3
    block_w = 4 * (cell + GAP) + 3 * GAP
    rows = (len(names) + per_row - 1) // per_row
    head = 26
    width = per_row * block_w + GAP
    height = head + rows * (label_h + cell + GAP) + GAP
    canvas = np.zeros((height, width, 3)) + (24, 24, 24)
    texts = [((GAP, 4), "each: game 32, KoBHV set 32 | game 48, KoBHV set 48 (2x; red frame = hotspot)")]
    say("== [KoBHV] Mouse Cursor Set: game -> mod")
    same = 0
    for i, name in enumerate(names):
        x = GAP + (i % per_row) * block_w
        y = head + (i // per_row) * (label_h + cell + GAP)
        texts.append(((x, y), name))
        for j, (folder, size) in enumerate(((game_dir, 32), (set_dir, 32), (game_dir, 48), (set_dir, 48))):
            cx = x + j * (cell + GAP) + (GAP if j >= 2 else 0)
            canvas[y + label_h:y + label_h + cell, cx:cx + cell] = cursor_cell(folder / f"{name}{size}x{size}.cur", cell)
        for size in (32, 48):
            file = f"{name}{size}x{size}.cur"
            g, m = game_dir / file, set_dir / file
            if m.is_file() and g.read_bytes() == m.read_bytes():
                same += 1
            say(f"  {file:30} game {describe_cursor(g)}")
            say(f"  {'':30} mod  {describe_cursor(m)}")
    for folder, who in ((game_dir, "game"), (set_dir, "mod")):
        odd = []
        for name in names:
            small, large = read_cur(folder / f"{name}32x32.cur")[0], read_cur(folder / f"{name}48x48.cur")[0]
            if small[0].shape[0] != 32:
                odd.append(f"{name}32x32 is {small[0].shape[1]}x{small[0].shape[0]}")
            scale = large[0].shape[0] / small[0].shape[0]
            if abs(small[1] * scale - large[1]) > 2 or abs(small[2] * scale - large[2]) > 2:
                odd.append(f"{name}: hotspot {small[1]},{small[2]} (32) but {large[1]},{large[2]} (48)")
        say(f"  {who}: {'; '.join(odd) or 'sizes and hotspots consistent'}")
    missing = [p.name for p in game_dir.glob("*.cur") if not (set_dir / p.name).is_file()]
    extra = [p.name for p in set_dir.glob("*.cur") if not (game_dir / p.name).is_file()]
    say(f"  game cursors not in the set: {missing or 'none'}; set files the game has not: {extra or 'none'};"
        f" files identical to the game's: {same}")
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for (x, y), text in texts:
        draw.text((x, y + 2), text, fill=(235, 235, 235), font=font(13))
    return [save(image, "1_cursors.png")]


def area_attack():
    """The area-attack cursor in all three versions, at its real size."""
    files = [("game 32", GAME / CURSORS / "area_attack32x32.cur"),
             ("game 48", GAME / CURSORS / "area_attack48x48.cur"),
             ("KoBHV set 32", MODS / CURSOR_SET / CURSORS / "area_attack32x32.cur"),
             ("KoBHV set 48", MODS / CURSOR_SET / CURSORS / "area_attack48x48.cur"),
             ("Knock Out 32", MODS / KNOCKOUT / CURSORS / "area_attack32x32.cur"),
             ("Knock Out 48", MODS / KNOCKOUT / CURSORS / "area_attack48x48.cur")]
    scale = 2
    cell = 128 * scale
    canvas = np.zeros((cell + 2 * GAP + 20, len(files) * (cell + GAP) + GAP, 3)) + (24, 24, 24)
    say("== [KoBHV] Knock Out Area Attack Cursor")
    labels = []
    for i, (label, path) in enumerate(files):
        x, y = GAP + i * (cell + GAP), GAP + 20
        canvas[y:y + cell, x:x + cell] = GRASS
        rgba, hx, hy = read_cur(path)[0]
        put(canvas, bigger(rgba, scale), x, y)
        canvas[y + hy * scale:y + hy * scale + scale, x:x + cell] = canvas[y + hy * scale:y + hy * scale + scale, x:x + cell] * 0.5 + np.array(MARK) * 0.5
        canvas[y:y + cell, x + hx * scale:x + hx * scale + scale] = canvas[y:y + cell, x + hx * scale:x + hx * scale + scale] * 0.5 + np.array(MARK) * 0.5
        labels.append(((x, GAP), label))
        say(f"  {label:13} {describe_cursor(path)}")
        if "Knock" in label:
            box = drawn_box(rgba[..., 3] > 0)
            say(f"  {'':13} centre of what is drawn {(box[0] + box[2]) / 2 - 0.5:.1f},{(box[1] + box[3]) / 2 - 0.5:.1f}")
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for (x, y), text in labels:
        draw.text((x, y), text, fill=(235, 235, 235), font=font(14))
    return [save(image, "2_area_attack.png")]


# ------------------------------------------------------------ group numbers

def read_smp(path):
    """Frames of an SMP$ file (main layer only) -> [(index10, drawn, hotspot_x, hotspot_y)].

    Each pixel is four bytes: palette index, palette section (index += 256 *
    section), and two damage bytes, as in openage's description of the format.
    """
    data = Path(path).read_bytes()
    if data[:4] != b"SMP$":
        raise ValueError(f"{path}: not an SMP file")
    n_frames = struct.unpack_from("<I", data, 8)[0]
    offsets = struct.unpack_from(f"<{n_frames}I", data, 0x40)
    frames = []
    for base in offsets:
        n_layers = struct.unpack_from("<I", data, base + 28)[0]
        for layer in range(n_layers):
            w, h, hx, hy, kind, outline, commands, _flags = struct.unpack_from("<iiiiIIII", data, base + 32 + 32 * layer)
            if kind != 2:
                continue
            index = np.zeros((h, w), np.uint16)
            drawn = np.zeros((h, w), bool)
            for row in range(h):
                left, right = struct.unpack_from("<HH", data, base + outline + 4 * row)
                if left == 0xFFFF:
                    continue
                pos = base + struct.unpack_from("<I", data, base + commands + 4 * row)[0]
                x = left
                while x < w - right:
                    cmd = data[pos]
                    pos += 1
                    op, count = cmd & 3, (cmd >> 2) + 1
                    if op == 3:
                        break
                    if op == 0:
                        x += count
                        continue
                    for _ in range(count):
                        index[row, x] = data[pos] + 256 * data[pos + 1]
                        drawn[row, x] = True
                        pos += 4
                        x += 1
            frames.append((index, drawn, hx, hy))
    return frames


def palette(number):
    sld._smxconv()                  # puts smxconv on the path
    from smxconv import palette as pal
    table = pal.load_conf(pal.BUILTIN_DIR)
    return pal.load_pal(table[number])


def digits_game(path):
    pal = palette(SMP_PALETTE)
    out = []
    for index, drawn, hx, hy in read_smp(path):
        rgba = pal[np.minimum(index, len(pal) - 1)].copy()
        rgba[..., 3] = np.where(drawn, 255, 0)
        out.append((rgba, hx, hy))
    return out


def digits_mod(path):
    out = []
    for f in sld.read_sprite_frames(path):
        rgba = np.dstack([f.rgb, f.alpha.astype(np.uint8) * 255 if f.alpha.dtype == bool else f.alpha])
        out.append((rgba.astype(np.uint8), f.anchor_x, f.anchor_y))
    return out




def group_numbers():
    rows = [("game groupnum.smp (FHD)", digits_game(GAME / GRAPHICS / "groupnum.smp"), NUMBER_SCALE),
            ("mod groupnum.smx (FHD)", digits_mod(MODS / NUMBERS / GRAPHICS / "groupnum.smx"), NUMBER_SCALE),
            ("game groupnum_x2.smp (UHD)", digits_game(GAME / GRAPHICS / "groupnum_x2.smp"), NUMBER_SCALE // 2),
            ("mod groupnum_x2.smx (UHD)", digits_mod(MODS / NUMBERS / GRAPHICS / "groupnum_x2.smx"), NUMBER_SCALE // 2)]
    say("== Improved Control Group Numbers (anchor = the point the game places; frames 0-9)")
    step = 30 * NUMBER_SCALE
    row_h = 24 + 34 * NUMBER_SCALE
    canvas = np.zeros((GAP + len(rows) * row_h, GAP + 10 * step + 40, 3)) + GRASS
    labels = []
    for r, (label, frames, scale) in enumerate(rows):
        y_anchor = GAP + r * row_h + 24 + 6 * NUMBER_SCALE
        labels.append(((GAP, GAP + r * row_h), label))
        say(f"  {label}: " + ", ".join(f"{d.shape[1]}x{d.shape[0]} at {ax},{ay}" for d, ax, ay in frames))
        pixels = np.concatenate([d[d[..., 3] > 0][:, :3].astype(int) for d, _ax, _ay in frames])
        purple = (pixels[:, 0] > pixels[:, 1] + 25) & (pixels[:, 2] > pixels[:, 1] + 25)
        say(f"    {len(pixels)} pixels, {len({tuple(p) for p in pixels})} colours, "
            f"{purple.sum()} purple-ish ({purple.mean():.0%})")
        for i, (rgba, ax, ay) in enumerate(frames):
            x_anchor = GAP + 20 + i * step
            x, y = x_anchor - ax * scale, y_anchor - ay * scale
            put(canvas, bigger(rgba, scale), x, y)
            canvas[y_anchor - 1:y_anchor + 2, x_anchor - 1:x_anchor + 2] = MARK
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for (x, y), text in labels:
        draw.text((x, y), text, fill=(255, 255, 255), font=font(16))
    draw.text((GAP + 360, GAP), f"FHD at {NUMBER_SCALE}x, UHD at {NUMBER_SCALE // 2}x (same size on screen); red = anchor",
              fill=(255, 255, 255), font=font(16))
    return [save(image, "3_group_numbers.png")]


# ----------------------------------------------------------------- tooltips

def nine_slice(folder, w, h, opacity=255):
    """The tooltip box from its nine pieces: corners as they are, edges and centre stretched."""
    piece = {k: Image.open(folder / f"ttlistbox_{k}_4k.png").convert("RGBA") for k in NINE}
    cw, ch = piece["tl"].size
    box = Image.new("RGBA", (w, h))
    places = {"tl": (0, 0, cw, ch), "tc": (cw, 0, w - cw, ch), "tr": (w - cw, 0, w, ch),
              "cl": (0, ch, cw, h - ch), "c": (cw, ch, w - cw, h - ch), "cr": (w - cw, ch, w, h - ch),
              "bl": (0, h - ch, cw, h), "bc": (cw, h - ch, w - cw, h), "br": (w - cw, h - ch, w, h)}
    for k, (x0, y0, x1, y1) in places.items():
        if x1 > x0 and y1 > y0:
            box.alpha_composite(piece[k].resize((x1 - x0, y1 - y0), Image.NEAREST), (x0, y0))
    rgba = np.array(box)
    rgba[..., 3] = (rgba[..., 3].astype(np.uint32) * opacity + 127) // 255
    return rgba


def tooltips():
    game, mod = GAME / LISTBOXES, MODS / TOOLTIP / LISTBOXES
    say("== Tooltip Background Remover")
    for k in NINE:
        g = np.array(Image.open(game / f"ttlistbox_{k}_4k.png").convert("RGBA"))
        m = np.array(Image.open(mod / f"ttlistbox_{k}_4k.png").convert("RGBA"))
        say(f"  ttlistbox_{k}_4k.png  game {g.shape[1]}x{g.shape[0]} alpha {g[..., 3].min()}-{g[..., 3].max()}"
            f"  mod {m.shape[1]}x{m.shape[0]} alpha {m[..., 3].min()}-{m[..., 3].max()}")
    variants = [("game (alpha 217 = 85%)", game, 255), ("mod (nothing)", mod, 255)]
    variants += [(f"game at {o}/255 more see-through", game, o) for o in TOOLTIP_OPACITIES]
    w, h = 460, 150
    rng = np.random.default_rng(1)
    canvas_h = GAP + len(variants) * (h + 2 * GAP + 20)
    canvas_w = 2 * (w + 3 * GAP) + GAP
    noise = rng.normal(0, 9, (canvas_h // 4 + 1, canvas_w // 4 + 1, 1)).repeat(4, 0).repeat(4, 1)[:canvas_h, :canvas_w]
    canvas = np.zeros((canvas_h, canvas_w, 3))
    canvas[:, :canvas_w // 2] = GRASS
    canvas[:, canvas_w // 2:] = SAND
    canvas += noise
    lines = ["Villager (Male)", "Gathers resources, builds and repairs.", "Cost: 50 Food", "Hit points 25   Attack 3"]
    places = []
    for r, (label, folder, opacity) in enumerate(variants):
        y = GAP + r * (h + 2 * GAP + 20) + 20
        box = nine_slice(folder, w, h, opacity)
        for c in range(2):
            x = GAP + c * (w + 3 * GAP) + (GAP if c else 0)
            put(canvas, box, x, y)
            places.append((x, y, label if c == 0 else None))
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for x, y, label in places:
        if label:
            draw.text((x, y - 20), label, fill=(255, 255, 255), font=font(15), stroke_width=2, stroke_fill=(0, 0, 0))
        for i, line in enumerate(lines):
            draw.text((x + 18, y + 16 + 30 * i), line, fill=(255, 255, 255) if i else (255, 214, 90), font=font(20))
    return [save(image, "4_tooltips.png")]


# ------------------------------------------------------------------ emblems

def emblems():
    game, mod = GAME / CIVS, MODS / EMBLEMS / CIVS
    names = sorted(p.stem for p in game.glob("*.png"))
    say("== Better Civ Emblems: the emblem's drawn box (alpha > 16), game -> mod")
    say(f"  game emblems {len(names)}, mod emblems {len(list(mod.glob('*.png')))}; "
        f"missing in the mod: {[n for n in names if not (mod / f'{n}.png').is_file()] or 'none'}; "
        f"not in the game: {[p.stem for p in mod.glob('*.png') if not (game / p.name).is_file()] or 'none'}")
    size, per_row = 104, 8
    cell_w = 2 * size + 4 + 3 * GAP
    rows = (len(names) + per_row - 1) // per_row
    canvas = np.zeros((GAP + rows * (size + 22 + GAP), GAP + per_row * cell_w, 3)) + (20, 20, 20)
    labels = []
    for i, name in enumerate(names):
        g = np.array(Image.open(game / f"{name}.png").convert("RGBA"))
        m = np.array(Image.open(mod / f"{name}.png").convert("RGBA"))
        bg, bm = drawn_box(g[..., 3] > 16), drawn_box(m[..., 3] > 16)
        wg, hg, wm, hm = bg[2] - bg[0], bg[3] - bg[1], bm[2] - bm[0], bm[3] - bm[1]
        say(f"  {name:14} {wg:3}x{hg:<3} -> {wm:3}x{hm:<3}  ({wm / wg:.2f} x {hm / hg:.2f})")
        x = GAP + (i % per_row) * cell_w
        y = GAP + (i // per_row) * (size + 22 + GAP)
        labels.append(((x, y), f"{name}  {wm / wg:.2f}x"))
        y += 20
        canvas[y:y + size, x:x + size] = PANEL
        put(canvas, g, x, y)
        canvas[y:y + size, x + size + 4:x + 2 * size + 4] = PANEL
        put(canvas, m, x + size + 4, y)
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for (x, y), text in labels:
        draw.text((x, y + 2), text, fill=(230, 230, 230), font=font(13))
    return [save(image, "5_civ_emblems.png")]


def save(image, name):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / name
    image.save(path)
    return path


def main():
    written = []
    for sheet in (cursors, area_attack, group_numbers, tooltips, emblems):
        written += sheet()
        say()
    (OUTPUT / "report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    for path in written + [OUTPUT / "report.txt"]:
        print(path)


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        main()
