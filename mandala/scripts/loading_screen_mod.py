r"""Mr. Bean Loading Screen (Workshop mod 37430 by MahoganyBird252) on the game's current picture.

    .venv\Scripts\python.exe scripts\loading_screen_mod.py

While a game loads, the game shows wpfg/resources/loading_slash.png (or, by
its own choice, loading_slash_alt.png, the same picture with another face in
the middle): 3313 x 1651 pixels, transparent around the art. The mod (2021)
puts one picture in both files: the game's loading_slash.png with Mr. Bean's
face over the king's, but on a canvas of 3312 x 1648, with the art 12 pixels
to the right and 39 higher (the faint glow above the crown, alpha 16 at most,
cut off at the top). Its king
is also fully opaque where the game's is very slightly see-through (alpha
237-254) and a little off in colour there (up to 18 levels).

Here the mod's picture is laid over the game's at the shift where the two
agree, and the face is where they differ by more than those 18 levels (holes
inside it filled). The result is the game's own picture, transparency
included, with only the face's colours taken from the mod. Written to
OUTPUT/<NAME>, both files the same, as in the mod, with the mod's thumbnail
and its info.json with the new title and a description of the change; a
picture of the game's, the old and the new one in OUTPUT/previews.
"""
import json
import sys
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "2_menus" / "loading_screen" / "37430_Mr. Bean Loading Screen"
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common")
PICTURES = Path("wpfg") / "resources"
FILES = ["loading_slash.png", "loading_slash_alt.png"]
OUTPUT = PROJECT.parent / "output" / "2_menus" / "loading_screen"
NAME = "[sempire] Mr. Bean Loading Screen v2"         # the folder and the title in the game
DESCRIPTION = ("Mr. Bean Loading Screen :))) v2 (2026-12-02): the face put on the game's current "
               "loading picture, at its place and size (the old picture sat 39 pixels too high "
               "and 12 too far right).")
# where the shift is looked for: a part of the art the mod left alone (the face on the left),
# in the game's pixels (left, top, right, bottom), and how far the mod may lie from it
MATCH_BOX = (900, 500, 1300, 1100)
MAX_SHIFT = 60
# colour differences up to this many levels are the mod's king, not the face
KING_DIFFERENCE = 18


# ---------------------------------------------------------------- the work
def load(path):
    picture = Image.open(path)
    return picture, np.asarray(picture.convert("RGBA")).astype(np.int16)


def find_shift(game, mod):
    """(dy, dx) such that mod[y + dy, x + dx] shows game[y, x]."""
    left, top, right, bottom = MATCH_BOX
    part = game[top:bottom:4, left:right:4, :3]
    errors = []
    for dy in range(-MAX_SHIFT, MAX_SHIFT + 1):
        for dx in range(-MAX_SHIFT, MAX_SHIFT + 1):
            if top + dy < 0 or left + dx < 0 or bottom + dy > mod.shape[0] or right + dx > mod.shape[1]:
                continue
            there = mod[top + dy:bottom + dy:4, left + dx:right + dx:4, :3]
            errors.append((np.abs(there - part).mean(), dy, dx))
    errors.sort()
    (error, dy, dx), (next_error, _, _) = errors[0], errors[1]
    if error > 0.5 or next_error < 5:
        raise ValueError(f"no clear shift: best {errors[:3]}")
    return dy, dx


def fill_holes(mask):
    """The mask with every area it encloses added."""
    # a copy: an image made from an array may share its memory, and then filling it does nothing
    outside = Image.fromarray(np.pad(~mask, 1, constant_values=True).astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(outside, (0, 0), 128)
    return (np.asarray(outside) != 128)[1:-1, 1:-1]


def build():
    game_picture, game = load(INSTALL / PICTURES / FILES[0])
    _, mod = load(SOURCE / "resources" / "_common" / PICTURES / FILES[0])
    for name in FILES[1:]:
        if (SOURCE / "resources" / "_common" / PICTURES / name).read_bytes() != \
                (SOURCE / "resources" / "_common" / PICTURES / FILES[0]).read_bytes():
            raise ValueError(f"the mod's {name} is another picture")
    dy, dx = find_shift(game, mod)

    # the mod over the game: the part of the game's canvas the mod covers
    top, left = max(0, -dy), max(0, -dx)
    bottom, right = min(game.shape[0], mod.shape[0] - dy), min(game.shape[1], mod.shape[1] - dx)
    laid = np.zeros_like(game)
    laid[top:bottom, left:right] = mod[top + dy:bottom + dy, left + dx:right + dx]
    covered = np.zeros(game.shape[:2], bool)
    covered[top:bottom, left:right] = True

    difference = np.abs(laid[..., :3] - game[..., :3]).max(-1)
    visible = (game[..., 3] > 0) & covered
    face = fill_holes(visible & (difference > KING_DIFFERENCE))
    if (face & ~covered).any() or (face & (game[..., 3] == 0)).any():
        raise ValueError("the face reaches past the mod's picture or the game's art")
    result = game.copy()
    result[face, :3] = laid[face, :3]

    # what the game's art loses in the mod: rows and columns outside what it covers
    lost = int(((game[..., 3] > 0) & ~covered).sum())
    rows, columns = np.where(face)
    report = {
        "the mod's art lies this far up and right": (-dy, dx),
        "game pixels of the art the mod cuts off": lost,
        "face pixels": int(face.sum()),
        "face box (left, top, right, bottom)": (int(columns.min()), int(rows.min()),
                                                int(columns.max()), int(rows.max())),
        "pixels changed from the game's": int((np.abs(result - game).max(-1) > 0).sum()),
    }

    target = OUTPUT / NAME
    if target.exists():
        shutil.rmtree(target)
    (target / "resources" / "_common" / PICTURES).mkdir(parents=True)
    picture = Image.fromarray(result.astype(np.uint8))          # RGBA: four channels
    keep = {key: game_picture.info[key] for key in ("icc_profile", "dpi") if key in game_picture.info}
    written = target / "resources" / "_common" / PICTURES / FILES[0]
    picture.save(written, compress_level=9, **keep)
    for name in FILES[1:]:
        shutil.copyfile(written, written.with_name(name))
    shutil.copyfile(SOURCE / "thumbnail.png", target / "thumbnail.png")
    info = json.loads((SOURCE / "info.json").read_text(encoding="utf-8"))
    info["Title"] = NAME
    info["Description"] = DESCRIPTION
    modinfo.write(target / "info.json", info, compact=True)
    return target, report


def preview(target):
    """The game's picture, the old mod's and the new one, side by side; below, the crown's top."""
    game = Image.open(INSTALL / PICTURES / FILES[0]).convert("RGBA")
    old = Image.open(SOURCE / "resources" / "_common" / PICTURES / FILES[0]).convert("RGBA")
    new = Image.open(target / "resources" / "_common" / PICTURES / FILES[0]).convert("RGBA")
    width = 620
    scale = width / game.width
    crop = (1300, 0, 2000, 420)                 # the crown, in the game's pixels
    tiles = []
    for title, picture in (("game", game), ("old mod", old), ("new", new)):
        canvas = Image.new("RGBA", game.size, (34, 52, 78, 255))
        draw = ImageDraw.Draw(canvas)
        for y in range(0, game.height, 64):
            for x in range(0, game.width, 64):
                if (x // 64 + y // 64) % 2:
                    draw.rectangle([x, y, x + 63, y + 63], fill=(50, 70, 98, 255))
        # each picture as the game stretches it over the same place
        canvas.alpha_composite(picture.resize(game.size, Image.LANCZOS))
        whole = canvas.convert("RGB").resize((width, round(game.height * scale)), Image.LANCZOS)
        crown = canvas.convert("RGB").crop(crop).resize((width, round(width * (crop[3] - crop[1])
                                                                       / (crop[2] - crop[0]))))
        tiles.append((title, whole, crown))
    head = 22
    height = head + tiles[0][1].height + 8 + tiles[0][2].height
    sheet = Image.new("RGB", (len(tiles) * (width + 8) - 8, height), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    for index, (title, whole, crown) in enumerate(tiles):
        x = index * (width + 8)
        draw.text((x + 6, 5), title, fill=(255, 255, 255))
        sheet.paste(whole, (x, head))
        sheet.paste(crown, (x, head + whole.height + 8))
    (OUTPUT / "previews").mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "previews" / "mr_bean_loading.png"
    sheet.save(path)
    return path


def main():
    target, report = build()
    for key, value in report.items():
        print(f"{key}: {value}")
    files = sorted(f.relative_to(target).as_posix() for f in target.rglob("*") if f.is_file())
    print(f"{target}: {len(files)} files")
    for name in files:
        print("   ", name, (target / name).stat().st_size)
    print(preview(target))


if __name__ == "__main__":
    main()
