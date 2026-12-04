r"""Review of four installed mods: player colours, minimap colours, terrain grid, civ emblems.

The folder input_data\3_terrain\grid_colours_minimap\mods holds copies of four
enabled mods (identical to the installed ones on 2026-12-02):

- [sempire] 14940_GABES Vibrant Color Palette: the units' player colours
  (resources/_common/palettes/spritecolors.json);
- [sempire] map 21749_Simplified Minimap Colors: the interface's player
  colours (widgetui/UIColors.json) and the minimap's 256 colours
  (widgetui/palette.json);
- [sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia
  (in map-grid/my-mod, its sources in map-grid/resources): terrain textures
  with grid lines every 1, 5 and 10 tiles;
- 3259_Better Civ Emblems (79 emblems, current; nothing measured here).

This script draws every player colour as each file sets it
(player_colours.png) and writes report.txt: what the minimap palette changes,
and which of the game's terrain textures the grid mod does not cover. It reads
the game's files straight from the install and decodes no texture, so it runs
in a second on this PC:

    .venv\Scripts\python.exe scripts\other2_mods_review.py

The texture-by-texture check of the art under the grid lines (all 60 match
today's game files within DXT noise) was a one-off run on super, not part of
this script.
"""
import json
import os
import re
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import genie  # noqa: E402

# ---------------------------------------------------------------- settings
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE")
MODS = PROJECT.parent / "input_data" / "3_terrain" / "grid_colours_minimap" / "mods"
GABES = MODS / "[sempire] 14940_GABES Vibrant Color Palette"
MINIMAP = MODS / "[sempire] map 21749_Simplified Minimap Colors"
GRID = MODS / "map-grid" / "my-mod" / "[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia"
OUTPUT = PROJECT.parent / "output" / "3_terrain" / "grid_colours_minimap" / "review"

# player number, UIColors table, legacy palette (palettes.conf: 55-62, used by SMX/SLP sprites)
PLAYERS = [(1, "Blue", "blue"), (2, "Red", "red"), (3, "Green", "green"), (4, "Yellow", "yellow"),
           (5, "Aqua", "teal"), (6, "Purple", "purple"), (7, "Grey", "grey"), (8, "Orange", "orange")]
UI_KEYS = ["Text", "Icons", "HealthBar", "MiniMap"]
DRIFT = 4          # palette.json: a difference up to this many levels is the game's own drift, not an edit
SKIP_TEXTURES = {"g_kf1"}      # "Very Evil Fog": no ground to draw a grid on
# ---------------------------------------------------------------- end of settings


def team_colours(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))

    def rgb(c):
        f = c["FloatRGBA"]
        return tuple(round(f[k] * 255) for k in "rgb")
    return ({k: rgb(v) for k, v in data["TeamColors"].items()},
            {k: rgb(v) for k, v in data["OutlineColors"].items()})


def ui_colours(path):
    tables = json.loads(path.read_text(encoding="utf-8-sig"))["ColorTables"]
    return {name: {k: tuple(v[:3]) for k, v in t.items()} for name, t in tables.items()}


def pal_top(path):
    """The first (brightest) colour of a JASC palette: the player colour itself."""
    words = path.read_text(encoding="latin-1").split()
    return tuple(int(w) for w in words[3:6])


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def colour_sheet():
    game_team, _ = team_colours(INSTALL / "resources/_common/palettes/spritecolors.json")
    team, outline = team_colours(GABES / "resources/_common/palettes/spritecolors.json")
    ui = ui_colours(MINIMAP / "widgetui/UIColors.json")
    game_ui = ui_colours(INSTALL / "widgetui/UIColors.json")
    columns = [("game: units", lambda p, t, l: game_team[f"Player {p}"]),
               ("GABES: units", lambda p, t, l: team[f"Player {p}"]),
               ("GABES: outline", lambda p, t, l: outline[f"Player {p}"]),
               ("game .pal: SMX units", lambda p, t, l: pal_top(INSTALL / f"resources/_common/palettes/playercolor_{l}.pal"))]
    columns += [(f"UIColors: {k}", (lambda k: lambda p, t, l: ui[t][k])(k)) for k in UI_KEYS]
    sw, sh, left, top = 150, 64, 110, 56
    img = Image.new("RGB", (left + sw * len(columns) + 10, top + sh * len(PLAYERS) + 10), (40, 40, 40))
    d = ImageDraw.Draw(img)
    f, fs = font(15), font(12)
    for c, (title, _) in enumerate(columns):
        x = left + c * sw
        for i, part in enumerate(title.split(": ")):
            d.text((x + 6, 8 + 18 * i), part, fill=(230, 230, 230), font=f)
    rows = []
    for r, (p, table, legacy) in enumerate(PLAYERS):
        y = top + r * sh
        d.text((8, y + 22), f"P{p} {table}", fill=(230, 230, 230), font=f)
        row = []
        for c, (title, get) in enumerate(columns):
            rgb = get(p, table, legacy)
            row.append(rgb)
            x = left + c * sw
            d.rectangle([x + 4, y + 4, x + sw - 4, y + sh - 22], fill=rgb)
            d.text((x + 6, y + sh - 19), "%d %d %d" % rgb, fill=(200, 200, 200), font=fs)
        rows.append((p, table, row))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    img.save(OUTPUT / "player_colours.png")
    lines = ["Player colours (columns as in player_colours.png):", "  " + " | ".join(t for t, _ in columns)]
    lines += [f"  P{p} {t:6} " + " | ".join("%3d %3d %3d" % c for c in row) for p, t, row in rows]
    changed = [f"{t}.{k}" for t in game_ui for k in game_ui[t] if game_ui[t][k] != ui[t][k]]
    lines.append(f"  UIColors entries changed from the game's: {len(changed)}")
    return lines


def palette_json():
    game = json.loads((INSTALL / "widgetui/palette.json").read_text(encoding="utf-8-sig"))["Palette"]
    mod = json.loads((MINIMAP / "widgetui/palette.json").read_text(encoding="utf-8-sig"))["Palette"]
    same = drift = 0
    edits = []
    for i, (a, b) in enumerate(zip(game, mod)):
        ga, mb = tuple(a[k] for k in "rgb"), tuple(b[k] for k in "rgb")
        d = max(abs(x - y) for x, y in zip(ga, mb))
        if d == 0:
            same += 1
        elif d <= DRIFT:
            drift += 1
        else:
            edits.append(f"    {i:3}: game {ga} -> mod {mb}")
    return ([f"Minimap palette.json ({len(game)} colours): {same} as the game's, {drift} off by 1-{DRIFT} "
             f"(the mod's 2022 copy of the game's file), {len(edits)} real changes:"] + edits)


def dds_head(path):
    h = path.read_bytes()[:148]
    height, width, _, _, mips = struct.unpack_from("<IIIII", h, 12)
    fourcc = h[84:88].decode("latin-1")
    if fourcc == "DX10":
        fourcc = f"DX10/{struct.unpack_from('<I', h, 128)[0]}"
    elif not struct.unpack_from("<I", h, 80)[0] & 4:
        fourcc = "RGBA"
    return f"{width}x{height} {fourcc} {mips} mip"


def terrains_of(data, texture):
    """The names of the dat's terrains drawn with this texture (name text comes right before the file name)."""
    names = []
    tex = texture.encode()
    for m in re.finditer(b"`\n" + struct.pack("<H", len(tex)) + re.escape(tex) + b"(?![a-z0-9_])", data):
        q = data.rfind(b"`\n", 0, m.start())
        n, = struct.unpack_from("<H", data, q + 2)
        if q + 4 + n == m.start():
            names.append(data[q + 4:m.start()].decode("latin-1").strip())
    return [n for n in dict.fromkeys(names) if n]


def grid_coverage():
    game_dir = INSTALL / "resources/_common/terrain/textures/2x"
    mod_dir = GRID / "resources/_common/terrain/textures/2x"
    game = {p.stem: p for p in game_dir.glob("*.dds")}
    mod = {p.stem: p for p in mod_dir.glob("*.dds")}
    data = genie.load(INSTALL / "resources/_common/dat/empires2_x2_p1.dat")
    lines = [f"Grid mod: {len(mod)} textures in 2x/, the game has {len(game)} (no 1x/ any more)."]
    missing = [t for t in sorted(game) if t not in mod and not t.startswith("o_") and t not in SKIP_TEXTURES]
    lines.append(f"  Game textures without grid lines ({len(missing)}):")
    for t in missing:
        lines.append(f"    {t:16} {dds_head(game[t]):24} {', '.join(terrains_of(data, t))}")
    lines.append(f"  Left out on purpose: {', '.join(sorted(SKIP_TEXTURES))}; o_* (obsolete or moddable placeholders).")
    extra = [t for t in sorted(mod) if t not in game]
    if extra:
        lines.append(f"  In the mod but not in the game: {', '.join(extra)}")
    formats = sorted({dds_head(p) for p in mod.values()})
    lines.append(f"  The mod's formats: {'; '.join(formats)}")
    lines.append(f"  The game's formats: {'; '.join(sorted({dds_head(p) for p in game.values()}))}")
    other = [p for p in (GRID / "resources/_common/terrain/textures").iterdir() if p.is_dir() and p.name != "2x"]
    for p in other:
        # \\?\ lets Windows walk paths longer than 260 characters (arabia_wip's subfolder is)
        sizes = [os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk("\\\\?\\" + str(p.resolve()))
                 for f in fs if f.lower().endswith(".dds")]
        lines.append(f"  Not read by the game: textures/{p.name} ({len(sizes)} files, {sum(sizes) / 2**20:.0f} MB)")
    return lines


def main():
    lines = colour_sheet() + [""] + palette_json() + [""] + grid_coverage()
    (OUTPUT / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nwritten: {OUTPUT}")


if __name__ == "__main__":
    main()
