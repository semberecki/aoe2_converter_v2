r"""Three installed mods brought up to today's game: the terrain grid, GABES's player colours, the minimap colours.

    .venv\Scripts\python.exe scripts\other2_mods.py collect     (on the PC with the game)
    .venv/bin/python scripts/other2_mods.py                     (anywhere, e.g. on super)

`collect` copies the game's files these mods need into GAME, so that they can be
built where the game is not installed. The sources are the copies of the
installed mods in MINE and OTHERS (input\mods_mine, input\mods_others; see
scripts\other2_mods_review.py for what was measured there). Everything goes to
OUTPUT, one folder per mod named as its title, and pictures to OUTPUT/previews.

Ten Five One Grid (17205 + its Dark Snow And Ice add-on 17248, by OxDBAOE2,
merged by [sempire] with its own "green Arabia": dirt, desert, quicksand and
white beach drawn with the mod's grass so the screen is not bright sand).
Every terrain texture covers 10 x 10 tiles whatever its size, and the mod draws
on it a line every tile, a wider one every 5 and a still wider one every 10:
a blue-grey LINE_COLOUR at LINE_ALPHA, LINE_WIDTHS pixels wide on a 2048-pixel
texture (measured on the author's files: the lines are that one colour at that
opacity over every texture). v2:

* the mod's 60 files, byte for byte (the user's swaps included);
* NO_SAND: the textures the game has that the mod lacks or leaves bright sand,
  as copies of one of the mod's files - beaches, cracked and gravel desert and
  savannah get grass as white beach and desert got it; the yellow river's
  water and shallows get the mod's ordinary water and shallows;
* GRIDDED: the textures added to the game since, as the game's pictures with
  the lines drawn on; soft snow and soft and navigable ice then darkened as the
  add-on darkened snow and ice (DARKER: per colour channel, the straight line
  that best turns the plain grid file into the add-on's dark one). Written as
  the mod's own files are: DXT5, one level, no mipmaps;
* not taken: the backup and work folders beside textures/2x, which the game
  does not read.

GABES Vibrant Color Palette (14940, Gabrielino77; cyan made pure by [sempire]).
Since 2023 the game colours its SLD graphics from spritecolors.json, which is
all the mod changes; graphics still in the older SMX/SLP form (Anne HK's dock,
SMX leftovers in other mods) take the player colour from the eight palettes
playercolor_<colour>.pal ("Legacy Unit player colors" in palettes.conf). v2
adds those eight, made from the mod's colours the way the game's are made from
its own: 8 rows of 16 shades going from the colour to black, 32, 64, 128, 191,
223 and 254 grey and a brown (128, 96, 64), in 15 steps (16 for grey, which
stops one step short); the rest of each file, entry 129 among it, stays the
game's. Fed the game's own colours, this gives the game's palettes within 1.
The mod's old variants and its earlier .pal files are left out.

Simplified Minimap Colors (21749, the user's copy with their player colours).
Its palette.json is the game's palette of March 2022 with 25 colours changed
(all land one brown, forests dark green, water lighter blue, farms olive, gold
mines darker gold, ...). The game's file has moved by 1-4 levels in 174 other
colours since; v2 is the game's current file with only the mod's changes
(those more than DRIFT levels off) but its water (MINIMAP_GAME: the game's
darker blues, on which the blue player's light blue shows as well as on the
brown land), and MINIMAP_CHANGES; UIColors.json is the user's, with
UI_CHANGES (the grey player's minimap dots as the user had them, three interface icon
colours as GABES's units). The eleven old copies of UIColors.json are left out.
"""
import io
import json
import re
import shutil
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
MINE = PROJECT.parent / "input" / "mods_mine"         # the user's mods, as they were installed
OTHERS = PROJECT.parent / "input" / "mods_others"     # the mods they were put together from
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE")
GAME = PROJECT.parent / "input" / "game" / "27_grid_colours_minimap"     # what `collect` copies
OUTPUT = PROJECT.parent / "output" / "27_grid_colours_minimap"
DATE = "2026-12-02"

GRID = MINE / "[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia"
GRID_PLAIN = OTHERS / "17205_0xDB Ten Five One Grid"
GRID_DARK = OTHERS / "17248_0xDB Ten Five One Grid - Dark Snow And Ice (addonpatch)"
GRID_V2 = "[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2"
# texture -> the mod's texture it becomes a copy of. Already so in the mod (the user's "green Arabia"):
# g_des, g_pal, g_qs <- g_gr6; g_ds3, g_ds4, g_bc3 <- g_gr3; g_ds2 <- g_r01.
NO_SAND = {
    "g_bch": "g_gr3",          # Beach, Beach (Non-Navigable)
    "g_bc2": "g_gr3",          # Beach, Vegetation
    "g_bc4": "g_gr3",          # Beach, White Vegetation
    "g_gr5": "g_gr3",          # Savannah, Acacia Forest
    "g_pal1": "g_gr6",         # Desert, Cracked
    "g_ds5": "g_gr6",          # Desert, Gravel
    "g_sh5": "g_sha",          # Shallows, Yellow
    "g_wt_yellow": "g_wtr",    # Water, Yellow Shallow
    "g_wt_yellow2": "g_wt2",   # Water, Yellow Deep
}
# texture added to the game since the mod -> None, or the add-on texture whose darkening it gets
GRIDDED = {
    "g_gr8": None, "g_gr9": None,                     # Grass Flowers 1, 2
    "g_pc1": None, "g_pc2": None, "g_pc3": None,      # Pasture Cnst1-3
    "g_pm1": None, "g_pm2": None,                     # Pasture1, 2
    "g_wt6": None,                                    # Water, Weeds
    "g_sn2": "g_sno",                                 # Snow Soft (Light, Deep)
    "g_ic2": "g_ice", "g_ic3": "g_ice",               # Ice Navigable, Ice Soft
}
NOT_GROUND = {"g_kf1"}         # "Very Evil Fog"; o_* are obsolete or moddable placeholders
TILES = 10                     # tiles across one texture
LINE_COLOUR = (56, 60, 175)
LINE_ALPHA = 0.25
LINE_WIDTHS = (16, 8, 4)       # pixels on a 2048 texture: every 10, every 5, every tile
CHECKED = ("g_grs", "g_des", "g_wt2")   # the author's lines compared with ours on these

GABES = MINE / "[sempire] 14940_GABES Vibrant Color Palette"
GABES_V2 = "[sempire] 14940_GABES Vibrant Color Palette v2"
# palette file colour -> the player whose colour spritecolors.json gives
PLAYER_OF = {"blue": 1, "red": 2, "green": 3, "yellow": 4, "teal": 5, "purple": 6, "grey": 7, "orange": 8}
SHADE_TARGETS = [(0, 0, 0), (32, 32, 32), (64, 64, 64), (128, 128, 128), (191, 191, 191), (223, 223, 223),
                 (254, 254, 254), (128, 96, 64)]

MINIMAP = MINE / "[sempire] map 21749_Simplified Minimap Colors"
MINIMAP_MOD = "[sempire] map 21749_Simplified Minimap Colors v10"
DRIFT = 4                      # palette.json: up to this many levels off the game's is the game's own drift
# palette indices that keep the game's colour, not the mod's: the water (1 deep, 3 medium, 4 azure, 19 shallow and
# all other water). The mod's lighter water left the blue player's light blue dots nearly invisible on it.
MINIMAP_GAME = (1, 3, 4, 19)
MINIMAP_CHANGES = {            # palette index -> (r, g, b), on top of the mod's own
    # the blue player's own entry (the game's: pure blue; the dat's player colours point at it) as
    # UIColors' MiniMap, not the old mod's dark blue (0, 8, 230) - v3, 2026-12-03, after the audit
    242: (60, 120, 255),        # = UIColors Blue.MiniMap (the user's light blue of 2026-11-11)
    129: (189, 189, 189),       # the grey player's, as in the user's old mod (v5, 2026-12-16)
    131: (145, 145, 145),       # stone (only the stone mine and unit 839, rocks, use it): the game's own grey, the
    # user's pick (v10) after trying black (v5: looked like unexplored map), 70, 80, 90 (v6-v8: as bright as the
    # land and forest, hard to see) and pale pink (255, 170, 185) (v9: as bright as gold, looked like it)
}
UI_CHANGES = {                 # (colour table, key) -> (r, g, b, a)
    ("Grey", "MiniMap"): (215, 215, 215, 255),    # v5: the user's old mod's own light grey, their pick (2026-12-16)
    # over 30 (v2, v3: hard to see), 200 (v4), 50 and 80
    ("Blue", "Icons"): (0, 51, 255, 255),         # GABES's unit colours (spritecolors.json TeamColors)
    ("Yellow", "Icons"): (255, 217, 0, 255),
    ("Purple", "Icons"): (189, 19, 247, 255),
}                              # the minimap's yellow stays pure (255, 255, 0): golden would meet the gold mines

INFO = {
    GRID_V2: {
        "Author": "OxDBAOE2; rebuilt by [sempire]",
        "Description": "Lines on the ground every tile, wider every 5 and 10 tiles, to judge distances (0xDB Ten "
                       "Five One Grid, 17205, with its Dark Snow And Ice add-on, 17248, by OxDBAOE2); dirt, desert, "
                       "quicksand and white beach drawn as grass, not bright sand. v2 (" + DATE + "): the lines also "
                       "on the terrains added since (pastures, grass with flowers, weedy water, soft snow and soft "
                       "and navigable ice in the dark style); beaches, cracked and gravel desert and savannah drawn "
                       "as grass and the yellow river as ordinary water, so no ground stays bright sand; backups "
                       "left out.",
        "thumbnail": "thumbnail.png",
    },
    GABES_V2: {
        "Author": "Gabrielino77; rebuilt by [sempire]",
        "Description": "Vibrant, more saturated player colours: light royal blue, red, lime green, golden yellow, "
                       "cyan, deep purple, charcoal black, orange (GABES Vibrant Color Palette, 14940, by "
                       "Gabrielino77; cyan made pure). v2 (" + DATE + "): the player colour palettes of graphics "
                       "still in the older SMX form (e.g. Anne HK's dock) made from the same colours, so they show "
                       "them too; unused files left out.",
        "thumbnail": "thumbnail.jpg",
    },
    MINIMAP_MOD: {
        "Author": "Unpublished",
        "Description": "The minimap in few colours - all land one brown, forests dark green, farms olive, gold "
                       "mines darker gold - with player colours to suit vibrant player colours (Simplified Minimap "
                       "Colors, 21749). v2 (" + DATE + "): the minimap palette is the game's current one with only "
                       "this mod's changes; water in the game's darker blues, so blue units show on it; the grey "
                       "player charcoal on the minimap, like its units, not like relics; the blue, yellow and purple "
                       "interface icons in the units' colours; old copies left out. v3 (2026-12-03): the blue and "
                       "grey players' own minimap palette entries in the same light blue and charcoal (the old "
                       "mod's dark blue and light grey had stayed there). v4 (2026-12-16): the grey player light grey (200) instead "
                       "of charcoal, which was hard to see on the map. v5 (2026-12-16): the grey player "
                       "as in the mod before v2, light grey (215 and 189); stone mines black. "
                       "v6 (2026-12-16): stone mines dark grey (70), not to look like unexplored map. "
                       "v7 (2026-12-16): stone mines a little lighter (80). v8 (2026-12-16): lighter again (90). v9 (2026-12-17): "
                       "stone mines pale pink, as the dark greys were hard to see. "
                       "v10 (2026-12-17): stone mines the game's own grey (145) again; the pink looked like gold.",
        "thumbnail": "thumbnail.jpg",
    },
}
# -------------------------------------------------------------------------

TEXTURES = Path("resources") / "_common" / "terrain" / "textures" / "2x"
PALETTES = Path("resources") / "_common" / "palettes"
WIDGETUI = Path("widgetui")
DDS_HEADER = 128


def collect():
    """Copy into GAME the game's textures GRIDDED draws on, its player palettes and its minimap palette."""
    files = [TEXTURES / f"{t}.dds" for t in list(GRIDDED) + list(NO_SAND) + list(CHECKED)]
    files += [PALETTES / f"playercolor_{c}.pal" for c in PLAYER_OF]
    files += [WIDGETUI / "palette.json", WIDGETUI / "UIColors.json"]
    copied = 0
    for rel in files:
        path, target = INSTALL / rel, GAME / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.stat().st_size != path.stat().st_size:
            shutil.copy2(path, target)
            copied += 1
    print(f"{copied} of {len(files)} files copied to {GAME}")


def new_mod(name: str, source: Path) -> Path:
    """An empty OUTPUT/name with its info.json (title = name) and the source's thumbnail."""
    folder = OUTPUT / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    info = INFO[name]
    content = {"Author": info["Author"], "CacheStatus": 0, "Description": info["Description"], "Title": name}
    modinfo.write(folder / "info.json", content, compact=True)
    shutil.copy2(source / info["thumbnail"], folder / info["thumbnail"])
    return folder


# ---------------------------------------------------------------- grid

def load_rgb(path: Path) -> np.ndarray:
    image = Image.open(path)
    image.load()
    return np.asarray(image.convert("RGB")).astype(np.float64)


def line_cover(size: int) -> np.ndarray:
    """For each pixel column (and row) of a texture `size` wide: how much of it a line covers, 0..1."""
    x = np.arange(size, dtype=np.float64)
    cover = np.zeros(size)
    for k in range(TILES):
        width = LINE_WIDTHS[0 if k == 0 else 1 if 2 * k == TILES else 2] * size / 2048
        centre = k * size / TILES
        for wrap in (-size, 0, size):                    # the line at 0 is half at each edge
            lo, hi = centre + wrap - width / 2, centre + wrap + width / 2
            cover = np.maximum(cover, np.clip(np.minimum(x + 1, hi) - np.maximum(x, lo), 0, 1))
    return cover


def with_grid(rgb: np.ndarray) -> np.ndarray:
    cover = line_cover(rgb.shape[0])
    alpha = LINE_ALPHA * np.maximum(cover[None, :], cover[:, None])[..., None]
    return rgb * (1 - alpha) + np.array(LINE_COLOUR, np.float64) * alpha


def darkening(texture: str):
    """Per channel (s, t) with dark ~ s * plain + t, from the plain grid file and the add-on's dark one."""
    plain = load_rgb(GRID_PLAIN / TEXTURES / f"{texture}.dds")
    dark = load_rgb(GRID_DARK / TEXTURES / f"{texture}.dds")
    fits = []
    for ch in range(3):
        x, y = plain[..., ch].ravel(), dark[..., ch].ravel()
        (s, t), *_ = np.linalg.lstsq(np.stack([x, np.ones_like(x)], 1), y, rcond=None)
        fits.append((float(s), float(t), float(np.abs(s * x + t - y).mean())))
    return fits


def dxt5(rgb: np.ndarray, header: bytes) -> bytes:
    """The texture as DXT5, one level, under `header` (a mod file's of the same size and kind)."""
    buffer = io.BytesIO()
    Image.fromarray(np.clip(np.round(rgb), 0, 255).astype(np.uint8)).save(buffer, "DDS", pixel_format="DXT5")
    data = buffer.getvalue()
    height, width = struct.unpack_from("<II", header, 12)
    if (height, width) != rgb.shape[:2] or len(data) != DDS_HEADER + height * width:
        raise ValueError("unexpected DXT5 output")
    return header + data[DDS_HEADER:]


def grid_v2():
    folder = new_mod(GRID_V2, GRID)
    out = folder / TEXTURES
    out.mkdir(parents=True)
    mod = GRID / TEXTURES
    kept = sorted(p.name for p in mod.glob("*.dds"))
    for name in kept:
        shutil.copy2(mod / name, out / name)
    for texture, like in NO_SAND.items():
        shutil.copy2(mod / f"{like}.dds", out / f"{texture}.dds")
    headers = {}
    for p in (mod / n for n in kept):                     # a working header for each size
        size = struct.unpack_from("<I", p.read_bytes()[:20], 12)[0]
        headers.setdefault(size, p.read_bytes()[:DDS_HEADER])
    for texture, dark_like in GRIDDED.items():
        rgb = with_grid(load_rgb(GAME / TEXTURES / f"{texture}.dds"))
        note = ""
        if dark_like:
            fits = darkening(dark_like)
            for ch, (s, t, _) in enumerate(fits):
                rgb[..., ch] = s * rgb[..., ch] + t
            note = f"  darkened as {dark_like}: " + ", ".join(f"{s:.2f}x{t:+.0f} (+-{e:.1f})" for s, t, e in fits)
        (out / f"{texture}.dds").write_bytes(dxt5(rgb, headers[rgb.shape[0]]))
        print(f"  {texture}: game picture + grid{note}")
    written = {p.stem for p in out.glob("*.dds")}
    print(f"{GRID_V2}: {len(kept)} kept, {len(NO_SAND)} as copies, {len(GRIDDED)} gridded -> {len(written)} textures")
    return written


def check_grid():
    """How close our lines come to the author's on textures he drew them on (mean |difference| on line pixels)."""
    for texture in CHECKED:
        game, author = load_rgb(GAME / TEXTURES / f"{texture}.dds"), load_rgb(GRID_PLAIN / TEXTURES / f"{texture}.dds")
        cover = line_cover(game.shape[0]) > 0
        on_line = cover[None, :] | cover[:, None]
        ours = with_grid(game)
        print(f"  check {texture}: ours vs author's on the lines {np.abs(ours - author)[on_line].mean():.1f}, "
              f"game vs author's away from them {np.abs(game - author)[~on_line].mean():.1f}")


# ---------------------------------------------------------------- GABES

def read_pal(path: Path):
    text = path.read_text(encoding="latin-1")
    newline = "\r\n" if "\r\n" in text else "\n"
    words = text.split()
    count = int(words[2])
    colours = np.array(words[3:3 + 3 * count], int).reshape(count, 3)
    return words[:3], colours, newline


def write_pal(path: Path, head, colours, newline):
    lines = list(head) + [f"{r} {g} {b}" for r, g, b in colours]
    path.write_bytes((newline.join(lines) + newline).encode("latin-1"))


def shades(base, steps):
    """Entries 0-127 of a player palette: 8 rows of 16, from `base` towards each of SHADE_TARGETS."""
    base = np.array(base, np.float64)
    j = np.arange(16)[:, None]
    return np.concatenate([np.round(base + (np.array(t) - base) * j / steps) for t in SHADE_TARGETS]).astype(int)


def team_colours(path: Path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))["TeamColors"]
    return {int(k.split()[1]): tuple(round(v["FloatRGBA"][c] * 255) for c in "rgb")
            for k, v in data.items() if k.startswith("Player")}


def gabes_v2():
    folder = new_mod(GABES_V2, GABES)
    out = folder / PALETTES
    out.mkdir(parents=True)
    shutil.copy2(GABES / PALETTES / "spritecolors.json", out / "spritecolors.json")
    colours = team_colours(GABES / PALETTES / "spritecolors.json")
    rows = []
    for name, player in PLAYER_OF.items():
        head, game, newline = read_pal(GAME / PALETTES / f"playercolor_{name}.pal")
        steps = min((15, 16), key=lambda s: np.abs(shades(game[0], s) - game[:128]).max())
        error = np.abs(shades(game[0], steps) - game[:128]).max()
        if error > 1:
            raise ValueError(f"playercolor_{name}.pal does not follow the shading rule (off by {error})")
        new = game.copy()
        new[:128] = shades(colours[player], steps)
        write_pal(out / f"playercolor_{name}.pal", head, new, newline)
        rows.append((name, game, new))
        print(f"  playercolor_{name}.pal: {tuple(map(int, game[0]))} -> {tuple(map(int, new[0]))} ({steps} steps; the rule gives "
              f"the game's file within {error})")
    print(f"{GABES_V2}: spritecolors.json + {len(rows)} palettes")
    return rows


# ---------------------------------------------------------------- minimap

def minimap_v2():
    folder = new_mod(MINIMAP_MOD, MINIMAP)
    out = folder / WIDGETUI
    out.mkdir(parents=True)
    game = json.loads((GAME / WIDGETUI / "palette.json").read_text(encoding="utf-8-sig"))
    mod = json.loads((MINIMAP / WIDGETUI / "palette.json").read_text(encoding="utf-8-sig"))
    palette = [dict(entry) for entry in game["Palette"]]
    kept = 0
    for i, (g, m) in enumerate(zip(game["Palette"], mod["Palette"])):
        if i not in MINIMAP_GAME and max(abs(g[c] - m[c]) for c in "rgb") > DRIFT:
            palette[i].update({c: m[c] for c in "rgb"})
            kept += 1
    for i, (r, g, b) in MINIMAP_CHANGES.items():
        palette[i].update({"r": r, "g": g, "b": b})
    (out / "palette.json").write_text(json.dumps({"Palette": palette}, indent=2) + "\n", encoding="utf-8")
    ui_text = (MINIMAP / WIDGETUI / "UIColors.json").read_text(encoding="utf-8-sig")
    for (table, key), value in UI_CHANGES.items():
        pattern = re.compile(r'("%s"\s*:\s*\{[^}]*?"%s"\s*:\s*)\[[^\]]*\]' % (table, key), re.S)
        ui_text, n = pattern.subn(lambda m: m.group(1) + "[ " + ", ".join(map(str, value)) + " ]", ui_text)
        if n != 1:
            raise ValueError(f"UIColors.json: {table}.{key} not found once")
    json.loads(ui_text)
    (out / "UIColors.json").write_text(ui_text, encoding="utf-8")
    print(f"{MINIMAP_MOD}: palette.json = the game's with {kept} of the mod's changes (not {MINIMAP_GAME}) and "
          f"{len(MINIMAP_CHANGES)} more; "
          f"UIColors.json with {len(UI_CHANGES)} changes")


# ---------------------------------------------------------------- previews

def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def preview_textures(pairs, path: Path, crop=512):
    """Rows of (label, game texture, v2 texture): the top-left `crop` pixels of each, scaled to one size."""
    cell, pad = 256, 6
    sheet = Image.new("RGB", (2 * cell + 3 * pad + 200, len(pairs) * (cell + pad) + pad), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    for row, (label, before, after) in enumerate(pairs):
        y = pad + row * (cell + pad)
        for col, p in enumerate((before, after)):
            image = Image.open(p).convert("RGB")
            part = image.crop((0, 0, image.width * crop // 2048, image.height * crop // 2048)).resize((cell, cell))
            sheet.paste(part, (pad + col * (cell + pad), y))
        draw.text((2 * cell + 3 * pad, y + 8), label, fill=(230, 230, 230), font=font(15))
    sheet.save(path)


def preview_palettes(rows, path: Path):
    scale = 4
    sheet = Image.new("RGB", (128 * scale + 100, len(rows) * 2 * (2 * scale + 4) + 10), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    y = 5
    for name, game, new in rows:
        for label, colours in (("game", game), ("v2", new)):
            for i, c in enumerate(colours[:128]):
                draw.rectangle([90 + i * scale, y, 90 + (i + 1) * scale - 1, y + 2 * scale], fill=tuple(int(v) for v in c))
            draw.text((5, y - 2), f"{name} {label}", fill=(220, 220, 220), font=font(11))
            y += 2 * scale + 4
    sheet.save(path)


def main():
    if sys.argv[1:] == ["collect"]:
        collect()
        return
    OUTPUT.mkdir(parents=True, exist_ok=True)
    previews = OUTPUT / "previews"
    previews.mkdir(exist_ok=True)
    written = grid_v2()
    check_grid()
    v2 = OUTPUT / GRID_V2 / TEXTURES
    preview_textures([(t, GAME / TEXTURES / f"{t}.dds", v2 / f"{t}.dds") for t in GRIDDED], previews / "grid_new.png")
    preview_textures([(f"{t} <- {like}", GAME / TEXTURES / f"{t}.dds", v2 / f"{t}.dds") for t, like in NO_SAND.items()],
                     previews / "grid_no_sand.png")
    rows = gabes_v2()
    preview_palettes(rows, previews / "player_palettes.png")
    minimap_v2()
    print(f"written: {OUTPUT}")


if __name__ == "__main__":
    main()
