r"""The [sempire] interface mod, v3: cleaned up, the bottom panels fitted together, four emblems added, the minimap marked.

v2 (2026-12-01) was all of this but the command panels and the Chronicles
cultures' selection panels; in the game (2026-12-02) the Vikings' and the
Achaemenids' bottom panels ran into each other, which v3 mends.

INPUT is the mod as installed ("[sempire] ui 100-40 bottom - cropped -mix -
4k": transparent panels, the menu at the bottom, a smaller civ button for
the tech tree). Over the years it collected 1,965 files the game never
reads: backups (widgetui/old, textures-pre-kobhv, textures_org), copies and
trials next to the real files ("— kopia", "-nice", "-old"), reference
folders, files switched off by a changed name (resource-panel-disabled.png).
The game reads a picture only under the path its own
widgetui/materials.json names, so this keeps exactly those, the layout files
the game has under the same name, and info.json.

Then:

* the bottom panels of the cultures in CUT are cut to fit together as the
  mod's own panels of the older cultures do; ANDE, NORD and the five
  Chronicles cultures were never cut. On the screen the map panel covers the
  command panel up to its column MAP_EDGE, and the single-selection panel
  starts at the command panel's column JUNCTION (SCREEN, from the mod's
  layouts). Each culture's panels were whole frames, so there the Vikings'
  roof and the Achaemenids' cornice ran on into the selection panel, with
  two pillars side by side where the panels meet, and the Achaemenids' two
  top bars sat at different heights:

  - the single-selection panel (the frame behind a selected unit's details)
    loses its top bar: every row above CUT[culture], where the frame's
    pillars start, made transparent. The older cultures' are cut at rows 77
    to 85, at 82 most often;
  - the command panel (command-panel_extended.png, the one shown in play)
    keeps only columns MAP_EDGE to BAR_END, and from row CUT[culture] down
    only those left of JUNCTION: the selection panel's pillar is the one
    where they meet, and the command panel's top bar ends at BAR_END as
    the older cultures' do, short of the + button there.

  Nothing else in the panels changes: ANDE stays at 50% opacity and NORD at
  60% as in the mod, and the Chronicles cultures' command panels keep their
  dark inside (the older cultures' show only the culture's ornament);
* the emblems in EMBLEMS (the civ's sign shown when nothing is selected)
  are made from the game's own at the opacity given, as the mod's other
  emblems of the newer civs (alpha a -> round(a * 128 / 255), as
  panel_transparency.py). Danes, Saxons and Varangians had none, so the
  game showed its own at full strength; the Vikings had the old sign
  (a compass), the game now has a dragon's head;
* two layout files are brought up to date with the game's (2026-10-02),
  keeping what the mod changed in them (``mandala.widgetui`` edits the
  text, so the rest of a file stays as it was):

  - commandpanel.json (the bottom panel; the mod's is of December 2023)
    gets the stat icons the game added since: HP loss beside HP
    regeneration, bleed and bypass beside melee and pierce attack
    (NEW_WIDGETS), as the game writes them; the game lays the stat icons
    out itself, in this order. Three values the mod never changed but the
    game did since are taken from the game's file (GAME_VALUES). The mod's
    own changes stay: its panel layout, and the -2 depth of the reload
    time and speed icons;
  - techtreepreviewpanel.json (the civ's overview that the tech tree
    button shows; the mod's is the game's of August 2025) is the game's
    file as it is now: 9 rows instead of 7 (defensive buildings and
    monastery added), and the units and techs of the newer civs (the
    Champi line, the Ibirapema warrior, the Varangian guard, the Hulk...).
    Kept from the mod's: the size of the panel's frame (FROM_GAME), which
    puts it further left on the screen (3890 wide instead of 1790).
  - menupanel.json (the mod's is of May 2023) gets the names the game's
    narration reads for its six buttons, AccessibilityTextOverride, which
    the game added since (NEW_FIELDS). Compared field by field with the
    game's files of May 2023 (the mod's widgetui/old/27_backup_org), these
    and the two files above are all the game added or changed in the
    layouts the mod replaces; everything else the mod has differently is
    its own layout.
* the map panels of all 16 cultures are the ones in MAP_PANELS: the minimap
  marked with a grey ring and two lines crossing at its centre (first drawn
  on the ORIE panel, map-panel-phos.png, carried over to every culture by
  the orbit project). In that drawing the ring sat 5 px left of the
  crossing and 1 px below it; map_panel_ring.py moves it by RING_SHIFT,
  copying its own pixels, so it is centred on the crossing (480.0, 223.5,
  the minimap's centre being 480.7, 223.3 in panel pixels). The map panels
  the mod had before are kept in OLD_MAP_PANELS, which the game does not
  read. map-panel_full.png (used by no layout) stays as it was.
* the black diamond under the minimap is solid in the cultures of
  SOLID_DIAMOND (2026-12-13). The minimap draws nothing where the map is
  unexplored, so the black there is the panel's; in these three panels the
  whole picture is see-through (ANDE 107, NORD 153, PURU 128 of 255), the
  diamond with it, and unexplored map showed the terrain behind. The
  diamond is the black area around the centre of the game's own panel:
  inside it the black gets alpha 255, and the pixels of the ring and the
  lines are taken from DIAMOND_FROM's panel, where they lie on solid black.
  The rest of the panel keeps its opacity.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\ui_mod.py

It writes OUTPUT/<NAME> (the mod folder, which goes as it is into the
game's mods\local), OUTPUT/<NAME>.png (the cut panels, the emblems and the
ORIE map panel, before and after), OUTPUT/<NAME> - bottom panels.png (the
panels of each culture in CUT put together as the layouts place them on a
4K screen, before and after) and OUTPUT/<NAME> - left out.txt (every
file not taken, by folder). A folder already there is replaced.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import widgetui                 # noqa: E402
from mandala import modinfo  # noqa: E402
from map_panel_ring import move_ring         # noqa: E402
from panel_transparency import see_through  # noqa: E402

# ---------------------------------------------------------------- settings
INPUT = PROJECT.parent / "input" / "mods_mine" / "[sempire] ui 100-40 bottom - cropped -mix - 4k"
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\widgetui")
OUTPUT = PROJECT.parent / "output" / "16_ui_mod"
NAME = "[sempire] ui 100-40 bottom - cropped -mix - 4k v3"     # the folder
TITLE = "[sempire] ui 100-40 bottom - cropped -mix 4k v3"      # the name in the game's mod list
DESCRIPTION = ("Transparent panels, menu at the bottom, small civ button for the tech tree. "
               "v2 (2026-12-01): only the files the game reads (237 of 2,202); emblems for the "
               "Danes, Saxons, Varangians and the new Vikings sign; the game's new stat icons "
               "(bleed, bypass, HP loss) and its current civ overview (9 rows, the newer civs' "
               "units); the minimap marked with a ring and a cross at its centre (the earlier "
               "map panels are kept in widgetui/old). v3 (2026-12-02): the bottom panels of the "
               "Nordic, Andean and Chronicles cultures cut to fit together like the others', "
               "so they no longer overlap.")

PANELS = Path("widgetui/textures/ingame/panels")
EMBLEM_DIR = Path("widgetui/textures/ingame/emblems")
MAP_PANELS = PROJECT.parent / "input" / "game" / "16_ui_mod" / "map_panels_orbit"   # map-panel_<CULTURE>.png
RING_SHIFT = (5, -1)    # px right and down: the ring onto the crossing of the lines
OLD_MAP_PANELS = Path("widgetui/old/map-panels-before-orbit")             # <CULTURE>/map-panel.png
SOLID_DIAMOND = ("ANDE", "NORD", "PURU")    # see-through panels whose minimap diamond is made solid black
DIAMOND_FROM = "ASIA"                       # a panel with a solid diamond: the ring and lines come from it
DIAMOND_SEED = (300, 200)                   # x, y of a black pixel inside the diamond, off the ring and lines
CUT = {                 # culture -> the first row of single-selection-panel.png kept, where its pillars start
    "ANDE": 82,
    "NORD": 82,         # the Vikings
    "GREEK": 82,        # Athenians, Spartans; the same selection panel as MEDI's, cut there at 82
    "MACEDONIAN": 82,
    "THRACIAN": 82,
    "PERSIAN": 82,      # the Achaemenids
    "PURU": 82,
}
SCREEN = {              # where the mod's layouts put the bottom panels on a 4K screen: x, y, width, height
    "map": (-140, 1540, 1290, 620),          # mappanel.json: 860 x 413 drawn 1.5 times; above the others
    "command": (1120, 1711, 660, 413),       # commandpanel.json BackgroundLeft; the panel is clipped at x 2795
    "selection": (1616, 1711, 1282, 413),    # BackgroundRight: 3344 wide, aligned right in 3840 (xopen) from 1120
}
CLIP = 1120 + 1675      # the right edge of the command panel's viewport
MAP_EDGE = SCREEN["map"][0] + SCREEN["map"][2] - SCREEN["command"][0]   # 30: columns left of it under the map panel
JUNCTION = SCREEN["selection"][0] - SCREEN["command"][0]                # 496: the selection panel starts here
BAR_END = 530           # the last column of the top bar in the older cultures' command panels
EMBLEMS = {             # civ -> opacity out of 255, made from the game's emblem
    "danes": 128,
    "saxons": 128,
    "varangians": 128,
    "vikings": 128,
}
NEW_WIDGETS = {         # layout -> (a widget the game has and the mod lacks, the widget it follows)
    "commandpanel.json": [
        ("StatIconHpLoss", "StatIconHpRegeneration"),
        ("StatIconDamageBleed", "StatIconDamage"),
        ("StatIconDamageBypass", "StatIconDamageBleed"),
        ("StatIconPierceAttackBleed", "StatIconPierceAttack"),
        ("StatIconPierceAttackBypass", "StatIconPierceAttackBleed"),
    ],
}
GAME_VALUES = {         # layout -> (widget, path): values the game changed and the mod never did
    "commandpanel.json": [
        ("StatIconHpRegeneration", ("ViewPort", "width")),                       # 200 -> 100
        ("StatIconRange", ("ViewPort", "width")),                                # 160 -> 200
        ("StatIconRange", ("ChildWidgets", 0, "Widget", "ViewPort", "width")),   # 110 -> 120
        ("StatIconConvert", ("Image", "xorigin")),                               # 15 -> 30
        ("StatIconConvert", ("Image", "yorigin")),                               # 15 -> 20
        ("StatIconConvert", ("ChildWidgets", 0, "Widget", "ViewPort", "yorigin")),  # 15 -> 20
    ],
}
NEW_FIELDS = {          # layout -> (widget, a key the game added since, the key it follows there)
    "menupanel.json": [                     # what the narration says for the six buttons
        ("Menu", "AccessibilityTextOverride", "ViewPort"),
        ("Diplomacy", "AccessibilityTextOverride", "ViewPort"),
        ("Chat", "AccessibilityTextOverride", "ViewPort"),
        ("Objectives", "AccessibilityTextOverride", "ViewPort"),
        ("Settings", "AccessibilityTextOverride", "ViewPort"),
        ("Techtree", "AccessibilityTextOverride", "ViewPort"),
    ],
}
FROM_GAME = {           # layout taken from the game -> the paths whose values are kept from the mod's
    "techtreepreviewpanel.json": [
        ("Collection", "ViewPort", "width"),
        ("Collection", "ViewPort", "height"),
    ],
}


def game_texture_paths(game: Path) -> set:
    """Every picture the game's materials name, as lower-case paths below widgetui."""
    text = (game / "materials.json").read_text(encoding="utf-8", errors="replace")
    return {m.lower() for m in re.findall(r'"FileName"\s*:\s*"([^"]+)"', text)}


def is_read_by_game(rel: Path, textures: set, game: Path) -> bool:
    """rel is below widgetui: a picture the materials name, or a layout file the game has too."""
    if rel.suffix.lower() == ".json" and len(rel.parts) == 1:
        return (game / rel).exists()
    return rel.as_posix().lower() in textures


def files_under(folder: Path) -> list:
    """Every file under a folder, as paths relative to it, sorted. Some of the old mod's
    backups (widgetui/old/25_backup) lie deeper than the 260 characters Windows opens
    without its long-path prefix: Path.rglob passes them over without a word, this does not."""
    start = str(folder.resolve())
    walked = "\\\\?\\" + start if os.name == "nt" else start
    found = []
    for here, _, names in os.walk(walked):
        found += [Path(os.path.join(here, name)).relative_to(walked) for name in names]
    return sorted(found)


def read_layout(path: Path) -> str:
    with open(path, encoding="utf-8", newline="") as f:      # line ends as they are (CRLF)
        return f.read()


def update_layout(name: str, mod: str, game: str) -> tuple:
    """The mod's layout file brought up to date with the game's, and a line for each change."""
    notes = []
    text = mod
    if name in FROM_GAME:
        text = game
        notes.append("the game's file as it is now")
        for path in FROM_GAME[name]:
            value = widgetui.get_value(mod, path)
            notes.append(f"  kept from the mod: {'/'.join(map(str, path))} = {value} "
                         f"(game {widgetui.get_value(game, path)})")
            text = widgetui.set_value(text, path, value)
    for new, after in NEW_WIDGETS.get(name, []):
        if widgetui.has_widget(text, new):
            notes.append(f"  {new}: there already")
            continue
        text = widgetui.insert_after(text, after, widgetui.widget_block(game, new))
        notes.append(f"  {new} added after {after}")
    for widget, path in GAME_VALUES.get(name, []):
        old, new = widgetui.get_value(text, path, widget), widgetui.get_value(game, path, widget)
        text = widgetui.set_value(text, path, new, widget)
        notes.append(f"  {widget}/{'/'.join(map(str, path))}: {old} -> {new} (the game's)")
    for widget, key, after in NEW_FIELDS.get(name, []):
        value = widgetui.get_value(game, (key,), widget)
        text = widgetui.add_value(text, (key,), value, widget, after=after)
        notes.append(f"  {widget}/{key} = {value!r} added after {after}")
    json.loads(text)                                         # still a valid layout
    return text, notes


def cut_top(img: Image.Image, first_kept: int) -> Image.Image:
    """Rows above first_kept made fully transparent (and black)."""
    rgba = np.array(img.convert("RGBA"))
    rgba[:first_kept] = 0
    return Image.fromarray(rgba)


def fit_command_panel(img: Image.Image, frame_row: int) -> Image.Image:
    """Only columns MAP_EDGE to BAR_END kept, and from frame_row down only those left of JUNCTION."""
    rgba = np.array(img.convert("RGBA"))
    rgba[:, :MAP_EDGE] = 0
    rgba[:, BAR_END + 1:] = 0
    rgba[frame_row:, JUNCTION:] = 0
    return Image.fromarray(rgba)


def region(ok: np.ndarray, seed: tuple) -> np.ndarray:
    """The pixels of ok joined to seed (x, y) by their sides."""
    grown = np.zeros_like(ok)
    grown[seed[1], seed[0]] = ok[seed[1], seed[0]]
    if not grown.any():
        raise ValueError(f"the pixel at {seed} is not in the area")
    while True:
        more = grown.copy()
        more[1:] |= grown[:-1]
        more[:-1] |= grown[1:]
        more[:, 1:] |= grown[:, :-1]
        more[:, :-1] |= grown[:, 1:]
        more &= ok
        if (more == grown).all():
            return grown
        grown = more


def solid_diamond(panel: Image.Image, game: Image.Image, reference: Image.Image) -> tuple:
    """The minimap's diamond of a see-through map panel made solid black.

    The diamond is the opaque black area around DIAMOND_SEED in the game's own panel. In it
    the panel's black gets alpha 255; the other pixels (the ring and the lines, with their
    soft edges) are copied from reference, a panel where they lie on a solid diamond."""
    rgba = np.array(panel.convert("RGBA"))
    own = np.array(game.convert("RGBA"))
    ref = np.array(reference.convert("RGBA"))
    if not rgba.shape == own.shape == ref.shape:
        raise ValueError(f"sizes differ: {rgba.shape}, {own.shape}, {ref.shape}")
    diamond = region((own[..., :3].sum(2) == 0) & (own[..., 3] == 255), DIAMOND_SEED)
    black = (rgba[..., :3].sum(2) == 0) & diamond
    marks = diamond & ~black
    ref_black = (ref[..., :3].sum(2) == 0) & (ref[..., 3] == 255)
    if (ref[..., 3][marks] != 255).any():
        raise ValueError("the reference panel is not solid under the ring and the lines")
    report = {"diamond": int(diamond.sum()), "black": int(black.sum()), "marks": int(marks.sum()),
              "alpha_before": sorted(set(rgba[..., 3][black].tolist())),
              "marks_black_in_reference": int((marks & ref_black).sum()),
              "black_marked_in_reference": int((black & ~ref_black & (ref[..., 3] == 255)).sum())}
    rgba[..., 3][black] = 255
    rgba[marks] = ref[marks]
    return Image.fromarray(rgba), report


def bottom_panels(map_panel: Image.Image, command: Image.Image, selection: Image.Image) -> Image.Image:
    """The three panels as SCREEN places them, over grass green: the part of the screen around the command panel."""
    x0, y0, x1, y1 = 1050, 1690, CLIP + 10, 2124
    screen = Image.new("RGBA", (x1 - x0, y1 - y0), (96, 128, 64, 255))
    x, y, w, h = SCREEN["selection"]
    layer = Image.new("RGBA", screen.size, (0, 0, 0, 0))
    layer.paste(selection.convert("RGBA").resize((w, h), Image.LANCZOS), (x - x0, y - y0))
    layer.paste((0, 0, 0, 0), (CLIP - x0, 0, x1 - x0, y1 - y0))
    screen.alpha_composite(layer)
    x, y, w, h = SCREEN["command"]
    screen.alpha_composite(command.convert("RGBA"), (x - x0, y - y0))
    x, y, w, h = SCREEN["map"]
    big = map_panel.convert("RGBA").resize((w, h), Image.LANCZOS)
    screen.alpha_composite(big.crop((x0 - x, 0, w, h)), (0, y - y0))
    return screen


def on_checker(img: Image.Image) -> Image.Image:
    """The picture over a green checkerboard, so its transparency shows."""
    yy, xx = np.mgrid[:img.height, :img.width]
    bg = np.zeros((img.height, img.width, 4), np.uint8)
    bg[..., 1] = np.where((yy // 16 + xx // 16) % 2 == 0, 150, 110)
    bg[..., 3] = 255
    return Image.alpha_composite(Image.fromarray(bg), img.convert("RGBA"))


def preview(pairs, path: Path, width: int = 1368):
    """Rows of (label, before, after), side by side, written as one picture."""
    rows = []
    for label, before, after in pairs:
        scale = width / 2 / before.width
        size = (round(before.width * scale), round(before.height * scale))
        row = Image.new("RGB", (width + 10, size[1] + 24), (30, 30, 30))
        for i, (img, what) in enumerate(((before, "before"), (after, "after"))):
            row.paste(on_checker(img).resize(size, Image.LANCZOS).convert("RGB"), (i * (size[0] + 10), 24))
            ImageDraw.Draw(row).text((i * (size[0] + 10) + 4, 6), f"{label} - {what}", fill=(255, 255, 0))
        rows.append(row)
    sheet = Image.new("RGB", (width + 10, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.save(path)


def main():
    out = OUTPUT / NAME
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    textures = game_texture_paths(GAME)
    kept, left_out = [], []
    for rel in files_under(INPUT / "widgetui"):
        f = INPUT / "widgetui" / rel
        if is_read_by_game(rel, textures, GAME):
            target = out / "widgetui" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)
            kept.append(rel)
        else:
            left_out.append(rel)

    info = json.loads((INPUT / "info.json").read_text(encoding="utf-8"))
    info.update(Title=TITLE, Description=DESCRIPTION)
    modinfo.write(out / "info.json", info, compact=True)
    print(f"{len(kept)} files kept, {len(left_out)} left out")

    pairs, uncut = [], {}
    for culture, first_kept in CUT.items():
        folder = out / PANELS / culture
        selection = Image.open(folder / "single-selection-panel.png").convert("RGBA")
        command = Image.open(folder / "command-panel_extended.png").convert("RGBA")
        uncut[culture] = (command, selection)
        for name, before, after, what in (
                ("single-selection-panel.png", selection, cut_top(selection, first_kept),
                 f"rows 0-{first_kept - 1} cleared"),
                ("command-panel_extended.png", command, fit_command_panel(command, first_kept),
                 f"columns {MAP_EDGE}-{BAR_END} kept, from row {first_kept} only {MAP_EDGE}-{JUNCTION - 1}")):
            after.save(folder / name)
            removed = int(np.count_nonzero(np.asarray(before)[..., 3]) - np.count_nonzero(np.asarray(after)[..., 3]))
            print(f"{culture}/{name}: {what}, {removed} pixels")
        pairs.append((f"{culture} single-selection panel", selection, Image.open(folder / "single-selection-panel.png")))

    for civ, opacity in EMBLEMS.items():
        path = out / EMBLEM_DIR / f"{civ}.png"
        game = Image.open(GAME / "textures/ingame/emblems" / f"{civ}.png")
        before = Image.open(path).convert("RGBA") if path.exists() else game.convert("RGBA")
        note = "replaced" if path.exists() else "new (the game's own was shown)"
        after = see_through(game, opacity)
        after.save(path)
        print(f"emblems/{civ}.png at {opacity}/255: {note}")
        pairs.append((f"{civ} emblem", before, after))

    solid, _ = move_ring(Image.open(MAP_PANELS / f"map-panel_{DIAMOND_FROM}.png"), RING_SHIFT)
    for source in sorted(MAP_PANELS.glob("map-panel_*.png")):
        culture = source.stem.split("_", 1)[1]
        path = out / PANELS / culture / "map-panel.png"
        if not path.exists():
            raise FileNotFoundError(f"{culture}: the mod has no map panel to replace")
        old = out / OLD_MAP_PANELS / culture / "map-panel.png"
        old.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, old)
        after, report = move_ring(Image.open(source), RING_SHIFT)
        if culture in SOLID_DIAMOND:
            after, filled = solid_diamond(after, Image.open(GAME / "textures/ingame/panels" / culture / "map-panel.png"),
                                          solid)
            print(f"{culture}/map-panel.png: the minimap's diamond solid: {filled}")
            pairs.append((f"{culture} map panel, solid diamond", move_ring(Image.open(source), RING_SHIFT)[0], after))
        after.save(path)
        print(f"{culture}/map-panel.png: from {MAP_PANELS.name}, ring moved by {RING_SHIFT} "
              f"({report['changed']} pixels; lines under the ring {report['hidden_line_pixels']}, "
              f"step misses {report['step_misses']}); the earlier one in {OLD_MAP_PANELS.as_posix()}")
        if culture == "ORIE":
            pairs.append(("ORIE map panel", Image.open(old).convert("RGBA"), after))

    preview(pairs, OUTPUT / f"{NAME}.png")
    together = []
    for culture, (command, selection) in uncut.items():
        folder = out / PANELS / culture
        map_panel = Image.open(folder / "map-panel.png")
        together.append((f"{culture} bottom panels", bottom_panels(map_panel, command, selection),
                         bottom_panels(map_panel, Image.open(folder / "command-panel_extended.png"),
                                       Image.open(folder / "single-selection-panel.png"))))
    preview(together, OUTPUT / f"{NAME} - bottom panels.png")

    for name in sorted(set(NEW_WIDGETS) | set(GAME_VALUES) | set(FROM_GAME) | set(NEW_FIELDS)):
        path = out / "widgetui" / name
        text, notes = update_layout(name, read_layout(path), read_layout(GAME / name))
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print(f"{name}:", *notes, sep="\n")

    by_folder = {}
    for rel in left_out:
        by_folder.setdefault(rel.parent.as_posix(), []).append(rel.name)
    lines = [f"Files of {INPUT.name} that the game does not read, left out of {NAME}:", ""]
    for folder, names in by_folder.items():
        lines.append(f"widgetui/{folder}/  ({len(names)})")
        lines += [f"    {n}" for n in names]
    (OUTPUT / f"{NAME} - left out.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written to {OUTPUT}")


if __name__ == "__main__":
    main()
