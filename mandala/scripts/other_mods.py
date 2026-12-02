r"""Revised versions of three old interface mods (reviewed by other_mods_review.py).

- Control Group Numbers v2, from Improved Control Group Numbers (3526): the
  mod's UHD digits with the palette's coloured edge pixels (purple, blue,
  green) turned into the nearest grey or cream the digits already use, written
  into both groupnum.smx and groupnum_x2.smx. The game's own groupnum.smp and
  groupnum_x2.smp are one identical file; the mod had two sizes (9x11 and
  20x26), and in groups 10-19 one digit came out smaller - most likely the
  game takes the two digits from different files.
- Tooltip Background half see-through, from Tooltip Background Remover
  (15311): the game's own tooltip box (ttlistbox_*_4k.png: black at 217/255
  with a gold edge) made see-through at OPACITY/255, instead of the original
  mod's empty 1x1 pictures, which left light text over light ground hard to read.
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

from other_mods_review import (CURSOR_SET, CURSORS, GAME, GAP, GRAPHICS, GRASS, LISTBOXES, MODS,  # noqa: E402
                               NINE, NUMBERS, bigger, cursor_cell, digits_mod, font, palette, put,
                               read_cur, to_image)
from panel_transparency import see_through  # noqa: E402

# ---------------------------------------------------------------- settings
OUTPUT = Path(__file__).resolve().parents[2] / "output" / "other_mods"
OPACITY = 128           # out of 255, as the panels of the user's interface mod
NUMBERS_MOD = "[sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers"
TOOLTIP_MOD = "[sempire] Tooltip Background half see-through - from 15311_Tooltip Background Remover"
CURSOR_MOD = "[sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set"
CONVERT_HOTSPOT = (0, 0)
TINT = 3                # a digit colour is clean if neutral or warm (R >= G >= B) within this
# -------------------------------------------------------------------------

DESCRIPTIONS = {
    NUMBERS_MOD:
        "Bigger, clearer control group numbers above units: white digits with a dark outline. "
        "v2 (2026-12-02), made from Improved Control Group Numbers (3526, HeavenlyChorus): the coloured "
        "specks along the edges are gone (the palette had turned them purple, blue and green), and both "
        "files now hold the same digits, as in the game, so in groups 10-19 the 1 should be as big as the "
        "other digit. These are the 4K (UHD) digits; with standard graphics they show twice as big as before.",
    TOOLTIP_MOD:
        "Tooltips keep the game's dark box with its gold edge, but half see-through (128/255 instead of "
        "217/255): the map shows through and light text stays readable over sand and snow. Made 2026-12-02 "
        "from Tooltip Background Remover (15311, ByTheHoser), which removed the box completely.",
    CURSOR_MOD:
        "All mouse cursors replaced by the [KoBHV] set (Addy607623): a clear arrow with a small task icon, "
        "easy to see and to aim with. v2 (2026-12-02): the small convert cursor now acts at its arrow tip "
        "(it acted 15 pixels below and to the right), and the small flag cursor is 32 pixels like the "
        "others (it was 48). Use it instead of the subscribed set, with [KoBHV] Knock Out Area Attack "
        "Cursor above it.",
}


def write_info(folder, title):
    info = {"Author": "Unpublished", "CacheStatus": 0, "Description": DESCRIPTIONS[title], "Title": title}
    (folder / "info.json").write_text(json.dumps(info, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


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


def numbers_mod():
    """Both groupnum files = the UHD digits with every off-colour pixel made a clean colour of like brightness."""
    from mandala import sld
    sld._smxconv()                              # puts the smx-converter on the path
    from smxconv import smx
    source = MODS / NUMBERS / GRAPHICS / "groupnum_x2.smx"
    sprite = smx.read_smx(source)
    pal = palette(sprite.frames[0].palette)
    used = sorted({int(i) for f in sprite.frames for i in f.main.index[f.main.kind > 0]})
    keep = [i for i in used if clean(pal[i])]
    swap = {i: min(keep, key=lambda k: abs(luminance(pal[k]) - luminance(pal[i]))) for i in used if i not in keep}
    changed = 0
    for f in sprite.frames:
        drawn = f.main.kind > 0
        for old, new in swap.items():
            hit = drawn & (f.main.index == old)
            changed += int(hit.sum())
            f.main.index[hit] = new
    folder = fresh(NUMBERS_MOD)
    target = folder / GRAPHICS
    target.mkdir(parents=True)
    for name in ("groupnum.smx", "groupnum_x2.smx"):
        smx.write_smx(target / name, sprite)
    shutil.copy2(MODS / NUMBERS / "thumbnail.png", folder / "thumbnail.png")
    write_info(folder, NUMBERS_MOD)
    total = sum(int((f.main.kind > 0).sum()) for f in sprite.frames)
    return folder, [f"{len(used)} colours, {len(swap)} off-colour ones replaced: {changed} of {total} pixels",
                    f"colours now {len(keep)}; both files hold {len(sprite.frames)} digits of "
                    + ", ".join(f"{f.main.width}x{f.main.height}" for f in sprite.frames)]


def numbers_preview(folder):
    """The mod's digits before (FHD and UHD files) and after, at the size they show; '12' as the game may draw it."""
    rows = [("before: groupnum.smx (FHD file)", digits_mod(MODS / NUMBERS / GRAPHICS / "groupnum.smx"), 2),
            ("before: groupnum_x2.smx (UHD file)", digits_mod(MODS / NUMBERS / GRAPHICS / "groupnum_x2.smx"), 1),
            ("after: both files", digits_mod(folder / GRAPHICS / "groupnum_x2.smx"), 1)]
    scale = 3               # one UHD pixel; an FHD pixel is twice that on the same screen
    step = 40 * scale
    row_h = 36 + 45 * scale
    canvas = np.zeros((GAP + (len(rows) + 1) * row_h, GAP + 10 * step + 20, 3)) + GRASS
    labels = []
    for r, (label, frames, file_scale) in enumerate(rows):
        y0 = GAP + r * row_h + 30
        labels.append(((GAP, y0 - 30), label))
        for i, (rgba, ax, ay) in enumerate(frames):
            s = scale * file_scale
            put(canvas, bigger(rgba, s), GAP + 10 + i * step - ax * s, y0 - ay * s)
    # "12" drawn in UHD with the tens digit taken from the FHD file (a guess at the game's way)
    y0 = GAP + len(rows) * row_h + 30
    labels.append(((GAP, y0 - 30), "'12' if the game takes the 1 from the other file (a guess): before  |  after"))
    old_small, old_big, new = rows[0][1], rows[1][1], rows[2][1]
    for x, one, two in ((GAP + 10, old_small[1], old_big[2]), (GAP + 10 + 4 * step, new[1], new[2])):
        put(canvas, bigger(one[0], scale), x - one[1] * scale, y0 - one[2] * scale)
        x2 = x + (one[0].shape[1] - one[1]) * scale
        put(canvas, bigger(two[0], scale), x2 - two[1] * scale, y0 - two[2] * scale)
    image = to_image(canvas)
    draw = ImageDraw.Draw(image)
    for (x, y), text in labels:
        draw.text((x, y + 4), text, fill=(255, 255, 255), font=font(16))
    path = OUTPUT / "group_numbers_before_after.png"
    image.save(path)
    return path


def tooltip_mod():
    folder = fresh(TOOLTIP_MOD)
    target = folder / LISTBOXES
    target.mkdir(parents=True)
    for k in NINE:
        name = f"ttlistbox_{k}_4k.png"
        see_through(Image.open(GAME / LISTBOXES / name), OPACITY).save(target / name)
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
