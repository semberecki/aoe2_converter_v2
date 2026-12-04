r"""Revised versions of three old interface mods (reviewed by other_mods_review.py).

- Control Group Numbers v2, from Improved Control Group Numbers (3526): the
  mod's UHD digits with the palette's coloured edge pixels (purple, blue,
  green) turned into the nearest grey or cream the digits already use, and the
  holes in their black edge (empty pixels the ground showed through) filled
  black. For groups 10-20 the game draws the second digit DIGIT_STEP pixels
  after the first - made for its own 6-pixel digits; measured on a screenshot
  of group 11 - so the mod's 18-pixel 1 was mostly hidden under the next
  digit. The 1 is redrawn as narrow as that allows (a stem with a small flag,
  10 pixels with its edge), its right edge under the next digit's edge; the
  other digits keep their size, as the 1 (and the 2 of group 20) is the only
  one ever drawn first. Group 20 still overlaps: its 2 is also group 2.
  Written into both groupnum.smx and groupnum_x2.smx, as the game ships one
  identical file for both.
- Tooltip Background faint, from Tooltip Background Remover (15311): the
  game's own tooltip box (ttlistbox_*_4k.png: black at 217/255 with a gold
  edge at 255) made see-through, the box at BOX_ALPHA and the edge at
  EDGE_ALPHA, instead of the original mod's empty 1x1 pictures. The user's
  choice, after trying the whole box at 128/255, then 1 (which looks just
  like the original), then 32 (box 27, edge 32): the box at 10, the edge
  kept at 32.
- [KoBHV] Mouse Cursor Set v2, from the [KoBHV] Mouse Cursor Set (17305): all
  60 files, with two quirks it copied from the game fixed. convert32x32.cur
  gets its hotspot on the arrow tip, 0,0 like convert48x48.cur and every other
  arrow of the set (it had 15,15, so the small cursor acted 15 pixels below
  and right of its tip). flag32x32.cur becomes a real 32x32 picture: it held
  a 48x48 one, so in 32-pixel mode the flag was half as big again as the
  other cursors. Its hotspot is scaled to stay at the foot of the pole.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\other_mods.py

It needs the game's tooltip pictures that `other_mods_review.py collect`
copies. The mods go to OUTPUT, with before/after pictures of the cursors and
the digits.
"""
import json
import shutil
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mandala import modinfo  # noqa: E402

from other_mods_review import (CURSOR_SET, CURSORS, GAME, GAP, GRAPHICS, GRASS, LISTBOXES, MODS,  # noqa: E402
                               NINE, NUMBERS, bigger, cursor_cell, digits_mod, font, palette, put,
                               read_cur, to_image)

# ---------------------------------------------------------------- settings
OUTPUT = Path(__file__).resolve().parents[2] / "output" / "1_interface" / "small_ui_mods"
BOX_ALPHA = 10          # out of 255: the tooltip box's fill (the game: 217) - the user's choice
EDGE_ALPHA = 32         # out of 255: its gold edge (the game: 255)
NUMBERS_MOD = "[sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers"
TOOLTIP_MOD = "[sempire] Tooltip Background faint - from 15311_Tooltip Background Remover"
CURSOR_MOD = "[sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set"
CONVERT_HOTSPOT = (0, 0)
TINT = 3                # a digit colour is clean if neutral or warm (R >= G >= B) within this
DIGIT_STEP = 7          # pixels from the first digit of 10-20 to the second, as the game draws them
ONE_STEM = 3            # white stem of the narrow 1; with its edge (grey 1, black 2) on both sides
OVERLAP = 2             # how much of the 1's black edge the next digit's black edge covers
# -------------------------------------------------------------------------

DESCRIPTIONS = {
    NUMBERS_MOD:
        "Bigger, clearer control group numbers above units: white digits with a dark outline. "
        "v2 (2026-12-02), made from Improved Control Group Numbers (3526, HeavenlyChorus): groups 10-19 "
        "are readable - the game puts the second digit only 7 pixels after the first, so the wide 1 was "
        "hidden under it; the 1 is now a narrow stem and fits. The coloured specks along the edges are "
        "gone (the palette had turned them purple, blue and green), the holes in the black outline are "
        "filled, and both files hold the same digits, as in the game. These are the 4K (UHD) digits; with "
        "standard graphics they show twice as big as before. Group 20 still overlaps a little.",
    TOOLTIP_MOD:
        "Tooltips with only a faint trace of the game's dark box: the box at 10/255 instead of 217/255, "
        "its gold edge at 32/255, so the map shows through almost as if there were no box while the "
        "tooltip keeps its outline. Made 2026-12-02 from Tooltip Background Remover (15311, ByTheHoser), "
        "which removed the box completely.",
    CURSOR_MOD:
        "All mouse cursors replaced by the [KoBHV] set (Addy607623): a clear arrow with a small task icon, "
        "easy to see and to aim with. v2 (2026-12-02): the small convert cursor now acts at its arrow tip "
        "(it acted 15 pixels below and to the right), and the small flag cursor is 32 pixels like the "
        "others (it was 48). Use it instead of the subscribed set, with [KoBHV] Knock Out Area Attack "
        "Cursor above it.",
}


def write_info(folder, title):
    info = {"Author": "Unpublished", "CacheStatus": 0, "Description": DESCRIPTIONS[title], "Title": title}
    modinfo.write(folder / "info.json", info, compact=True)


def fresh(title):
    folder = OUTPUT / title
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    return folder


def clean(rgb):
    """Neutral, or warm (cream, brown): R >= G >= B within TINT. Purple, blue and green are not."""
    r, g, b = (int(v) for v in rgb[:3])
    return max(r, g, b) - min(r, g, b) <= 10 or (r >= g - TINT and g >= b - TINT)


def luminance(rgb):
    return 0.299 * int(rgb[0]) + 0.587 * int(rgb[1]) + 0.114 * int(rgb[2])


def enclosed(empty):
    """The empty pixels that the frame's border cannot reach through other empty ones: holes in the edge."""
    h, w = empty.shape
    reached = np.zeros_like(empty)
    stack = [(y, x) for y in range(h) for x in range(w) if empty[y, x] and (y in (0, h - 1) or x in (0, w - 1))]
    for y, x in stack:
        reached[y, x] = True
    while stack:
        y, x = stack.pop()
        for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= yy < h and 0 <= xx < w and empty[yy, xx] and not reached[yy, xx]:
                reached[yy, xx] = True
                stack.append((yy, xx))
    return empty & ~reached


def narrow_one(old, pal, smx):
    """A 1 that fits the game's digit step: a white stem with a small flag, edged like the other digits
    (a dark-grey ring, then 2 pixels of black), as tall as the old 1, its right edge OVERLAP pixels
    into where the next digit's edge begins."""
    h = old.main.height
    used = {int(i) for i in old.main.index[old.main.kind > 0]}

    def nearest(target):
        return min(used, key=lambda i: abs(luminance(pal[i]) - target))

    white, light, grey, black = nearest(255), nearest(188), nearest(60), nearest(0)
    pad = 3                                         # grey 1 + black 2
    left = 1 + pad                                  # one column more on the left for the flag's edge
    w = left + ONE_STEM + pad
    core = np.zeros((h, w), bool)
    core[pad:h - pad, left:left + ONE_STEM] = True
    core[pad + 1:pad + 3, left - 1] = True          # the flag
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.full((h, w), 99.0)
    for y, x in zip(*np.nonzero(core)):
        dist = np.minimum(dist, np.hypot(yy - y, xx - x))
    index = np.zeros((h, w), np.uint16)
    index[dist <= 3.3] = black
    index[(dist > 0) & (dist <= 1.5)] = grey
    index[core] = white
    index[core & (xx == left + ONE_STEM - 1)] = light
    kind = np.where(dist <= 3.3, smx.KIND_NORMAL, smx.KIND_EMPTY).astype(np.uint8)
    # the next digit's frame starts at DIGIT_STEP + (its own left offset); this 1 ends OVERLAP into it
    start = -old.main.hotspot_x
    hotspot_x = -(DIGIT_STEP + start + OVERLAP - w)
    old.main = smx.SmxMainLayer(hotspot_x, old.main.hotspot_y, kind, index)
    return old


def numbers_mod():
    """Both groupnum files = the UHD digits, off-colour pixels made clean, edge holes filled, a narrow 1."""
    from mandala import sld
    sld._smxconv()                              # puts the smx-converter on the path
    from smxconv import smx
    source = MODS / NUMBERS / GRAPHICS / "groupnum_x2.smx"
    sprite = smx.read_smx(source)
    pal = palette(sprite.frames[0].palette)
    used = sorted({int(i) for f in sprite.frames for i in f.main.index[f.main.kind > 0]})
    keep = [i for i in used if clean(pal[i])]
    swap = {i: min(keep, key=lambda k: abs(luminance(pal[k]) - luminance(pal[i]))) for i in used if i not in keep}
    black = min(keep, key=lambda i: luminance(pal[i]))
    changed = filled = 0
    for f in sprite.frames:
        drawn = f.main.kind > 0
        for old, new in swap.items():
            hit = drawn & (f.main.index == old)
            changed += int(hit.sum())
            f.main.index[hit] = new
        holes = enclosed(~drawn)
        filled += int(holes.sum())
        f.main.kind[holes] = smx.KIND_NORMAL
        f.main.index[holes] = black
    total = sum(int((f.main.kind > 0).sum()) for f in sprite.frames)
    old_width = sprite.frames[1].main.width
    narrow_one(sprite.frames[1], pal, smx)
    folder = fresh(NUMBERS_MOD)
    target = folder / GRAPHICS
    target.mkdir(parents=True)
    for name in ("groupnum.smx", "groupnum_x2.smx"):
        smx.write_smx(target / name, sprite)
    shutil.copy2(MODS / NUMBERS / "thumbnail.png", folder / "thumbnail.png")
    write_info(folder, NUMBERS_MOD)
    one = sprite.frames[1].main
    return folder, [f"{len(used)} colours, {len(swap)} off-colour ones replaced: {changed} of {total} pixels; "
                    f"{filled} holes in the edges filled black",
                    f"the 1: {old_width} -> {one.width} pixels wide, hotspot {one.hotspot_x},{one.hotspot_y}",
                    f"both files hold {len(sprite.frames)} digits of "
                    + ", ".join(f"{f.main.width}x{f.main.height}" for f in sprite.frames)]


def draw_number(canvas, frames, number, x, y, scale):
    """A group number as the game draws it: one digit, or two with the second DIGIT_STEP pixels on."""
    digits = [int(c) for c in str(number)]
    for k, d in enumerate(digits):
        rgba, ax, ay = frames[d]
        put(canvas, bigger(rgba, scale), x + (k * DIGIT_STEP - ax) * scale, y - ay * scale)


def numbers_preview(folder):
    """Groups 1-20 with the old mod's UHD digits and with the new ones, spaced as the game spaces them."""
    rows = [("before (old mod, UHD file)", digits_mod(MODS / NUMBERS / GRAPHICS / "groupnum_x2.smx")),
            ("after", digits_mod(folder / GRAPHICS / "groupnum_x2.smx"))]
    scale = 3
    step = 46 * scale
    line_h = 40 * scale
    canvas = np.zeros((GAP + len(rows) * (30 + 2 * line_h), GAP + 11 * step, 3)) + GRASS
    labels = []
    for r, (label, frames) in enumerate(rows):
        top = GAP + r * (30 + 2 * line_h)
        labels.append(((GAP, top), label))
        for line, numbers in enumerate((range(1, 10), range(10, 21))):
            for i, n in enumerate(numbers):
                draw_number(canvas, frames, n, GAP + i * step, top + 30 + line * line_h, scale)
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for (x, y), text in labels:
        draw.text((x, y + 4), text, fill=(255, 255, 255), font=font(16))
    path = OUTPUT / "group_numbers_before_after.png"
    image.save(path)
    return path


def faint(img, fill, box, edge):
    """The game's alpha mapped: its box's fill alpha -> box, 255 (the edge) -> edge, in between in a line."""
    rgba = np.array(img.convert("RGBA"))
    a = rgba[..., 3].astype(float)
    share = np.clip((a - fill) / (255 - fill), 0, 1)
    new = np.rint(box + share * (edge - box)).astype(np.uint8)
    new[a == 0] = 0
    rgba[..., 3] = new
    return Image.fromarray(rgba)


def tooltip_mod():
    folder = fresh(TOOLTIP_MOD)
    target = folder / LISTBOXES
    target.mkdir(parents=True)
    fill = int(np.array(Image.open(GAME / LISTBOXES / "ttlistbox_c_4k.png").convert("RGBA"))[..., 3].max())
    for k in NINE:
        name = f"ttlistbox_{k}_4k.png"
        faint(Image.open(GAME / LISTBOXES / name), fill, BOX_ALPHA, EDGE_ALPHA).save(target / name)
    write_info(folder, TOOLTIP_MOD)
    return folder


def write_cur(path, rgba, hotspot):
    """A one-image .cur file: 32-bit BMP with alpha, AND mask set where nothing is drawn."""
    h, w = rgba.shape[:2]
    pixels = rgba[::-1][..., [2, 1, 0, 3]].tobytes()
    stride = (w + 31) // 32 * 4
    mask_bits = np.packbits((rgba[::-1, :, 3] == 0).astype(np.uint8), axis=1)
    mask = np.zeros((h, stride), np.uint8)
    mask[:, :mask_bits.shape[1]] = mask_bits
    header = struct.pack("<IiiHHIIiiII", 40, w, 2 * h, 1, 32, 0, len(pixels) + mask.size, 0, 0, 0, 0)
    image = header + pixels + mask.tobytes()
    head = struct.pack("<HHH", 0, 2, 1) + struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0, *hotspot, len(image), 22)
    path.write_bytes(head + image)


def shrink(rgba, size):
    """Scale a picture down with premultiplied alpha, so edges keep their colour."""
    return np.array(Image.fromarray(rgba).convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA"))


def cursor_mod():
    source = MODS / CURSOR_SET
    folder = OUTPUT / CURSOR_MOD
    if folder.exists():
        shutil.rmtree(folder)
    shutil.copytree(source / CURSORS, folder / CURSORS)
    shutil.copy2(source / "thumbnail.jpg", folder / "thumbnail.jpg")
    notes = []

    # convert32: the same file with the hotspot moved to the tip
    data = bytearray((source / CURSORS / "convert32x32.cur").read_bytes())
    old = struct.unpack_from("<HH", data, 10)
    struct.pack_into("<HH", data, 10, *CONVERT_HOTSPOT)
    (folder / CURSORS / "convert32x32.cur").write_bytes(bytes(data))
    notes.append(f"convert32x32.cur hotspot {old} -> {CONVERT_HOTSPOT}")

    # flag32: the 48x48 picture it held, scaled to 32x32
    rgba, hx, hy = read_cur(source / CURSORS / "flag32x32.cur")[0]
    small = shrink(rgba, 32)
    scale = 32 / rgba.shape[0]
    hotspot = (round((hx + 0.5) * scale - 0.5), round((hy + 0.5) * scale - 0.5))
    write_cur(folder / CURSORS / "flag32x32.cur", small, hotspot)
    notes.append(f"flag32x32.cur {rgba.shape[1]}x{rgba.shape[0]} hotspot {hx},{hy} -> 32x32 hotspot {hotspot}"
                 f" (alpha there {small[hotspot[1], hotspot[0], 3]}, before {rgba[hy, hx, 3]})")

    write_info(folder, CURSOR_MOD)
    return folder, notes


def preview(cursor_folder):
    """Before and after: the two changed cursors, 2x, red frame on the hotspot."""
    cells = [("convert32 before", MODS / CURSOR_SET / CURSORS / "convert32x32.cur"),
             ("convert32 after", cursor_folder / CURSORS / "convert32x32.cur"),
             ("flag32 before", MODS / CURSOR_SET / CURSORS / "flag32x32.cur"),
             ("flag32 after", cursor_folder / CURSORS / "flag32x32.cur"),
             ("flag48 (unchanged)", MODS / CURSOR_SET / CURSORS / "flag48x48.cur"),
             ("default32 (for size)", MODS / CURSOR_SET / CURSORS / "default32x32.cur")]
    cell = 96
    canvas = np.zeros((cell + 2 * GAP + 20, len(cells) * (cell + 3 * GAP) + GAP, 3)) + (24, 24, 24)
    for i, (_label, path) in enumerate(cells):
        x = GAP + i * (cell + 3 * GAP)
        canvas[GAP + 20:GAP + 20 + cell, x:x + cell] = cursor_cell(path, cell)
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for i, (label, _path) in enumerate(cells):
        draw.text((GAP + i * (cell + 3 * GAP), GAP), label, fill=(235, 235, 235), font=font(12))
    path = OUTPUT / "cursors_before_after.png"
    image.save(path)
    return path


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    folder, notes = numbers_mod()
    print(folder)
    for note in notes:
        print("  " + note)
    print(numbers_preview(folder))
    print(tooltip_mod())
    folder, notes = cursor_mod()
    print(folder)
    for note in notes:
        print("  " + note)
    print(preview(folder))


if __name__ == "__main__":
    main()
