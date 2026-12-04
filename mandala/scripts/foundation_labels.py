r"""Building foundations with a sign (Anne HK's labels): the game's SLD files + the old mod's signs.

The old mod "[sempire] Building Foundation Label (with Player Color) - farms"
(the game's mods\local) holds Anne HK's foundations of 2021, made SLD from her
SMX files: every foundation with a sign at its front corner - the building's
icon on the player's colour - and the castle with a banner of its own instead.
Those SMX files carry the foundations of their time in palette colours. This
script starts from the game's own foundations instead, the SLD files of today,
and lays onto each frame only the sign, cut out of the old file (see
mandala.label). Everything else of the game's file - foundation, player colour,
shadow, damage mask - comes back exactly as it is, byte for byte.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\foundation_labels.py               every foundation, the mod, a preview
    .venv\Scripts\python.exe scripts\foundation_labels.py house castle  only those (no mod, no preview)
    .venv\Scripts\python.exe scripts\foundation_labels.py collect       copy the inputs first
    .venv\Scripts\python.exe scripts\foundation_labels.py mod           only put the results into the mod
    .venv\Scripts\python.exe scripts\foundation_labels.py pictures      only draw the two pictures again

`collect` copies into INPUT:

    org/            the game's x2 SLD files of these foundations
    old/            the old mod's SLD files, the files that are replaced
    old/anne_orgs/  Anne's x2 SMX files, which the old mod's SLD files were made from
    old/mod/        the old mod's info.json and thumbnail.png

A run writes OUTPUT/<name>.sld for every foundation (and the frames as SLX
projects: OUTPUT/<name>/ with the sign, OUTPUT/org/<name>/ without), then all
of them into OUTPUT/mod/<MOD_NAME>, a folder that goes as it is into the
game's mods\local, and two pictures of every foundation's last stage:
OUTPUT/preview.png, the old mod's on the left, the new one on the right, and
OUTPUT/differences.png, the two and a third that marks where they differ.
"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import Labels, find_label, run, sld         # noqa: E402
from mandala import modinfo  # noqa: E402
from mandala.frame import MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW  # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
OLD_MOD = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods\local"
               r"\[sempire] Building Foundation Label (with Player Color) - farms")
INPUT = PROJECT.parent / "input_data" / "5_buildings_walls" / "foundations"
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "foundations"
MOD_NAME = "[sempire] Building Foundation Label (with Player Color) - farms"

FOUNDATIONS = [
    # (file written, the game's file it is made from, where its sign is taken from: in INPUT/old)
    ("b_misc_foundation_archery_range_x2", "b_misc_foundation_archery_range_x2", "anne_orgs/b_misc_foundation_archery_range_x2.smx"),
    ("b_misc_foundation_barracks_x2", "b_misc_foundation_barracks_x2", "anne_orgs/b_misc_foundation_barracks_x2.smx"),
    ("b_misc_foundation_blacksmith_x2", "b_misc_foundation_blacksmith_x2", "anne_orgs/b_misc_foundation_blacksmith_x2.smx"),
    # the castle: the banner the old mod had instead of Anne's sign, taken from
    # the old mod's own file (there is no SMX of it), and Anne's sign as a spare
    # file that the game does not load, as in the old mod
    ("b_misc_foundation_castle_x2", "b_misc_foundation_castle_x2", "b_misc_foundation_castle_x2.sld"),
    ("b_misc_foundation_castle_x2_non_daut", "b_misc_foundation_castle_x2", "anne_orgs/b_misc_foundation_castle_x2.smx"),
    ("b_misc_foundation_dock_x2", "b_misc_foundation_dock_x2", "anne_orgs/b_misc_foundation_dock_x2.smx"),
    ("b_misc_foundation_donjon_x2", "b_misc_foundation_donjon_x2", "anne_orgs/b_misc_foundation_donjon_x2.smx"),
    ("b_misc_foundation_house_x2", "b_misc_foundation_house_x2", "anne_orgs/b_misc_foundation_house_x2.smx"),
    ("b_misc_foundation_krepost_x2", "b_misc_foundation_krepost_x2", "anne_orgs/b_misc_foundation_krepost_x2.smx"),
    ("b_misc_foundation_lumber_camp_x2", "b_misc_foundation_lumber_camp_x2", "anne_orgs/b_misc_foundation_lumber_camp_x2.smx"),
    ("b_misc_foundation_market_x2", "b_misc_foundation_market_x2", "anne_orgs/b_misc_foundation_market_x2.smx"),
    ("b_misc_foundation_mining_camp_x2", "b_misc_foundation_mining_camp_x2", "anne_orgs/b_misc_foundation_mining_camp_x2.smx"),
    ("b_misc_foundation_monastery_x2", "b_misc_foundation_monastery_x2", "anne_orgs/b_misc_foundation_monastery_x2.smx"),
    ("b_misc_foundation_outpost_x2", "b_misc_foundation_outpost_x2", "anne_orgs/b_misc_foundation_outpost_x2.smx"),
    ("b_misc_foundation_siege_workshop_x2", "b_misc_foundation_siege_workshop_x2", "anne_orgs/b_misc_foundation_siege_workshop_x2.smx"),
    ("b_misc_foundation_stable_1_x2", "b_misc_foundation_stable_1_x2", "anne_orgs/b_misc_foundation_stable_1_x2.smx"),
    ("b_misc_foundation_stable_2_x2", "b_misc_foundation_stable_2_x2", "anne_orgs/b_misc_foundation_stable_2_x2.smx"),
    ("b_misc_foundation_tower_x2", "b_misc_foundation_tower_x2", "anne_orgs/b_misc_foundation_tower_x2.smx"),
    ("b_misc_foundation_university_1_x2", "b_misc_foundation_university_1_x2", "anne_orgs/b_misc_foundation_university_1_x2.smx"),
    ("b_misc_foundation_university_2_x2", "b_misc_foundation_university_2_x2", "anne_orgs/b_misc_foundation_university_2_x2.smx"),
    ("b_misc_foundation_wonder_x2", "b_misc_foundation_wonder_x2", "anne_orgs/b_misc_foundation_wonder_x2.smx"),
]

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = 1             # processes to share a file's frames out between; a foundation has
                        # three, which other processes would take longer to start than to do
COLOUR_OFF = 30         # differences.png: a channel this much off is a different colour

# differences.png: what each pixel shown by the old or the new frame is
SAME = (70, 70, 70)             # the same, every channel within COLOUR_OFF
OFF = (255, 220, 0)             # the same kind of pixel, the colour more off (the old palette)
OTHER = (255, 40, 40)           # in one only, or player colour against a plain pixel
SHADOW = (0, 220, 220)          # shadow in one, not in the other
SIGN = (60, 110, 255)           # the sign, taken from the old mod
# -------------------------------------------------------------------------

GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"


def collect():
    """Copy the game's files, the old mod's files and Anne's SMX files into INPUT."""
    old_graphics = OLD_MOD / GRAPHICS
    (INPUT / "org").mkdir(parents=True, exist_ok=True)
    (INPUT / "old" / "anne_orgs").mkdir(parents=True, exist_ok=True)
    (INPUT / "old" / "mod").mkdir(parents=True, exist_ok=True)
    copied = 0
    for name, game, sign in FOUNDATIONS:
        for source, target in ((GAME / f"{game}.sld", INPUT / "org" / f"{game}.sld"),
                               (old_graphics / f"{name}.sld", INPUT / "old" / f"{name}.sld"),
                               (old_graphics / sign, INPUT / "old" / sign)):
            if source.is_file() and not target.exists():
                shutil.copy2(source, target)
                copied += 1
    for extra in ("info.json", "thumbnail.png"):
        if (OLD_MOD / extra).is_file():
            shutil.copy2(OLD_MOD / extra, INPUT / "old" / "mod" / extra)
    print(f"{copied} files copied into {INPUT}")


def labelled(name, game, sign, output=OUTPUT):
    """One foundation: its signs found in the old file, laid onto the game's file."""
    source = INPUT / "org" / f"{game}.sld"
    labels = [find_label(base, old) for base, old in
              zip(sld.slx_frames(source), sld.slx_frames(INPUT / "old" / sign))]
    print(f"{name}: sign of " + ", ".join(f"{label.pixels}" for label in labels) + " pixels")
    return run(source, output, [Labels(tuple(labels))], to_sld=True, overwrite=OVERWRITE,
               png=PNG, log=print, workers=WORKERS, name=name)


def make_mod(output=OUTPUT):
    """Copy every result, with the old mod's info.json and thumbnail, into OUTPUT/mod/<MOD_NAME>."""
    mod = output / "mod" / MOD_NAME
    graphics = mod / GRAPHICS
    graphics.mkdir(parents=True, exist_ok=True)
    for name, _game, _sign in FOUNDATIONS:
        shutil.copy2(output / f"{name}.sld", graphics / f"{name}.sld")
    for extra in ("info.json", "thumbnail.png"):
        if (INPUT / "old" / "mod" / extra).is_file():
            shutil.copy2(INPUT / "old" / "mod" / extra, mod / extra)
    if not (mod / "info.json").is_file():
        modinfo.write(mod / "info.json", {"Author": "Anne HK", "CacheStatus": 0,
                                                   "Description": "No Description",
                                                   "Title": MOD_NAME})
    print(f"mod: {mod}")


def window(frame, left, top, right, bottom, picture=None, empty=(255, 0, 255)):
    """A frame's picture (or another of its pictures) cut or grown to so many
    pixels around its anchor, ``empty`` where the frame has none."""
    picture = frame.image if picture is None else picture
    out = np.full((top + bottom, left + right, 3), empty, np.uint8)
    x, y = left - frame.anchor[0], top - frame.anchor[1]        # the frame's corner in out
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(out.shape[1], x + frame.width), min(out.shape[0], y + frame.height)
    out[y0:y1, x0:x1] = picture[y0 - y:y1 - y, x0 - x:x1 - x]
    return out


NOTHING, PLAIN, PLAYER, SHADE = range(4)


def kinds(frame, around):
    """What each pixel of the frame's window is: NOTHING, PLAIN, PLAYER (colour) or SHADE."""
    mask = window(frame, *around, picture=frame.mask, empty=MASK_EMPTY)
    out = np.full(mask.shape[:2], NOTHING, np.uint8)
    for kind, colour in ((PLAIN, MASK_NORMAL), (PLAYER, MASK_PLAYER), (SHADE, MASK_SHADOW)):
        out[(mask == colour).all(axis=2)] = kind
    return out


def preview(output=OUTPUT, scale=2, stage=-1, across=2):
    """OUTPUT/preview.png: every foundation's last stage, the old mod's on the left, the new on the right.

    Each is shown within the old mod's picture (the game's files have a few
    stray shadow pixels far out, which would make it large and empty).
    """
    cells = []
    for name, _game, _sign in FOUNDATIONS:
        old = sld.slx_frames(INPUT / "old" / f"{name}.sld")[stage]
        new = sld.slx_frames(output / f"{name}.sld")[stage]
        around = (old.anchor[0], old.anchor[1], old.width - old.anchor[0],
                  old.height - old.anchor[1])
        gap = np.full((old.height, 8, 3), 255, np.uint8)
        cells.append(np.concatenate([window(old, *around), gap, window(new, *around)], axis=1))
    width = max(cell.shape[1] for cell in cells) + 24
    height = max(cell.shape[0] for cell in cells) + 24
    rows = []
    for start in range(0, len(cells), across):
        row = [np.pad(cell, ((0, height - cell.shape[0]), (0, width - cell.shape[1]), (0, 0)),
                      constant_values=255) for cell in cells[start:start + across]]
        row += [np.full((height, width, 3), 255, np.uint8)] * (across - len(row))
        rows.append(np.concatenate(row, axis=1))
    sheet = Image.fromarray(np.concatenate(rows, axis=0))
    sheet = sheet.resize((sheet.width // scale, sheet.height // scale), Image.LANCZOS)
    sheet.save(output / "preview.png")
    print(f"preview: {output / 'preview.png'}")


def text_strip(width, height, parts, size):
    """A white strip with a line of text on it; parts are text, or a colour drawn as a box."""
    strip = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(strip)
    font = ImageFont.load_default(size)
    x = 10
    for part in parts:
        if isinstance(part, str):
            draw.text((x, (height - size) // 2), part, fill=(0, 0, 0), font=font)
            x += int(draw.textlength(part, font=font)) + 30
        else:
            draw.rectangle((x, (height - size) // 2, x + size, (height + size) // 2),
                           fill=part, outline=(0, 0, 0))
            x += size + 10
    return np.asarray(strip)


def where_they_differ(old, new, label):
    """The old frame | the new | a picture of where they differ, within the old one's picture.

    The third colours every pixel that the old or the new frame shows: SAME,
    OFF, OTHER, SHADOW, or SIGN for the label's pixels (see the settings).
    Returns the three side by side and a line saying how many there are of each.
    """
    around = (old.anchor[0], old.anchor[1], old.width - old.anchor[0], old.height - old.anchor[1])
    old_kind, new_kind = kinds(old, around), kinds(new, around)
    off = np.abs(window(old, *around).astype(int) - window(new, *around).astype(int)).max(axis=2)
    shown = (old_kind != NOTHING) | (new_kind != NOTHING)
    other = old_kind != new_kind
    marked = np.zeros(off.shape + (3,), np.uint8)
    marked[shown] = SAME
    marked[shown & ~other & (off > COLOUR_OFF)] = OFF
    marked[other] = OTHER
    marked[other & ((old_kind == SHADE) | (new_kind == SHADE))] = SHADOW
    # the label's pixels, from the anchor, which is at around[0], around[1]
    ys, xs = np.nonzero(label.take)
    ys, xs = ys + around[1] + label.offset[1], xs + around[0] + label.offset[0]
    inside = (ys >= 0) & (ys < off.shape[0]) & (xs >= 0) & (xs < off.shape[1])
    marked[ys[inside], xs[inside]] = SIGN
    counts = {colour: int((marked == colour).all(axis=2).sum())
              for colour in (OFF, OTHER, SHADOW, SIGN)}
    line = (f"{int(shown.sum())} pixels, {counts[OFF]} colour off, {counts[OTHER]} other, "
            f"{counts[SHADOW]} shadow, {counts[SIGN]} label")
    gap = np.full((old.height, 8, 3), 255, np.uint8)
    return np.concatenate([window(old, *around), gap, window(new, *around), gap, marked],
                          axis=1), line


def sheet_of(rows, path, scale, what="the sign"):
    """Rows of where_they_differ (each with its title) under a key, saved as one picture."""
    key = ["old mod | new mod | where they differ:",
           SAME, f"the same (within {COLOUR_OFF})", OFF, "colour off (old palette)",
           OTHER, "in one only, or player colour vs plain", SHADOW, "shadow in one only",
           SIGN, what]
    width = max(max(row.shape[1] for row in rows), 2400)
    rows = [text_strip(width, 80, key, 30)] + rows
    sheet = np.concatenate([np.pad(row, ((0, 16), (0, width - row.shape[1]), (0, 0)),
                                   constant_values=255) for row in rows], axis=0)
    picture = Image.fromarray(sheet)
    if scale != 1:
        size = (int(picture.width * scale), int(picture.height * scale))
        picture = picture.resize(size, Image.LANCZOS if scale < 1 else Image.NEAREST)
    picture.save(path)


def differences(output=OUTPUT, scale=0.5, stage=-1):
    """OUTPUT/differences.png: every foundation's last stage, old | new | where they differ.

    See where_they_differ; the sign is found anew, as for the run. The damage
    masks are not compared.
    """
    rows = []
    for name, game, sign in FOUNDATIONS:
        old = sld.slx_frames(INPUT / "old" / f"{name}.sld")[stage]
        new = sld.slx_frames(output / f"{name}.sld")[stage]
        label = find_label(sld.slx_frames(INPUT / "org" / f"{game}.sld")[stage],
                           sld.slx_frames(INPUT / "old" / sign)[stage])
        cell, line = where_they_differ(old, new, label)
        print(f"{name}: {line}")
        title = text_strip(cell.shape[1], 48, [name.replace("b_misc_foundation_", "")], 32)
        rows.append(np.concatenate([title, cell], axis=0))
    sheet_of(rows, output / "differences.png", scale)
    print(f"differences: {output / 'differences.png'}")


def main(names=None, output=OUTPUT):
    started = time.perf_counter()
    chosen = [f for f in FOUNDATIONS
              if not names or any(n in f[0] for n in names)]
    if not chosen:
        raise SystemExit(f"none of the foundations is called {' or '.join(names)}")
    for name, game, sign in chosen:
        result = labelled(name, game, sign, output)
        print(f"  -> {result.sld}")
    if not names:
        make_mod(output)
        preview(output)
        differences(output)
    print(f"{len(chosen)} foundations in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["collect"]:
        collect()
    elif arguments == ["mod"]:
        make_mod()
    elif arguments == ["pictures"]:
        preview()
        differences()
    else:
        main(arguments or None)
