r"""The [sempire] interface mod with a larger minimap: copies of v3 with only the layouts changed.

The mod's map panel is one layout for every culture (mappanel.json: the
game's 860 x 413 panel drawn 1.5 times, 1290 x 620 on a 4K screen, its left
140 px off the screen), so a larger minimap is a layout change and holds for
every civ; the Saracens' panel is only where the user looked at it
(screenshots of 2026-12-06). Each entry of VERSIONS makes a whole mod, to be
enabled in place of v3:

* the map panel and everything in it (the four round buttons, the minimap)
  is drawn FACTOR times larger, from the same bottom left corner. The
  culture's picture is stretched, as it is already; the ring and the cross
  on it stay on the minimap's centre;
* what stands to the right of the map panel moves right by as much as the
  panel's visible width grows (SHIFT_RIGHT): the command and selection
  panels, the resource bar, the research progress and the clock;
* what stands over the map panel moves up with it: the chat and events
  (notificationpanel.json, its bottom edge kept at the same height within
  the panel) and the game's notices above it (GameNotificationPanel.json).

* the menu buttons in the bottom left corner (menupanel.json: the row along
  the map panel's bottom and the tech tree button beside its lower left
  round button) grow with the panel too, so they sit on its picture as in
  v3 (added 2026-12-08; before, they stayed put and the round button grew
  into the tech tree one).

The scores in the bottom right corner and the messages stay where they are.

NO_SCORE_BOX lists the versions that are also made without the dark box
behind the scores ("<version> - no score box", asked for on 2026-12-12): the
box is the game's own BlackPanel pieces at 191/255, the one panel of that
corner the mod had left as it was. In scorepanel.json each of the nine
pieces is replaced with one of the game's menu decoration materials
(CLEAR_PIECES), whose pictures in textures/menu/decoration are fully
transparent; the names and scores are then drawn straight on the map.
Setting the box's "drawbox" to false was tried first and changed nothing in
game (2026-12-12). The BlackPanel pieces are shared with the notices, the
objectives and the wonder timer, which is why the pictures themselves are
not made lighter there.

LIGHT_BOXES lists the versions also made with the box kept but lighter
("<version> - score box at 50" and "... at 20", the box's opacity in per
cent; 2026-12-12, the user tried 50 in game, asked for 20, then 10, then 25): the nine pieces
(textures/ingame/panels/npanel_*_4k.png) are added to the mod with their
alpha taken from 191 down to that opacity (50 = the mod's other panels' 128,
25 = 64, 20 = 51, 10 = 26). This
one does lighten the other boxes drawn with the same pieces.
No "%" in the name: the game renamed the installed folder without it.

How much fits: the bottom panels end 1645 px right of the map panel's edge
(BOTTOM_WIDTH), and the score box of a two-player game starts at x 3295
(SCORE_LEFT, measured on the screenshot), so FILL = (3295 - 1645) / 1150 =
1.435 brings the panels up to the score box; 1.5 runs 75 px under its empty
left margin, and (3840 - 1645) / 1150 = 1.909 would reach the screen's edge,
under the scores.

Run it after ui_mod.py, with the project's Python:

    .venv\Scripts\python.exe scripts\ui_mod_minimap.py

It writes OUTPUT/<v3's name> - <version> for each version and prints every
changed value. A folder already there is replaced.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import modinfo, widgetui   # noqa: E402
import ui_mod                           # noqa: E402
from panel_transparency import see_through   # noqa: E402

# ---------------------------------------------------------------- settings
SOURCE = ui_mod.OUTPUT / ui_mod.NAME
MAP_RIGHT = 1150        # the map panel's right edge on the screen (mappanel.json), its visible width
BOTTOM_WIDTH = 1645     # from there to the right end of the command panel and the resource bar
SCORE_LEFT = 3295       # the left edge of the score box, two players (x 1716 of the 2000 px screenshot)
SCREEN_HEIGHT = 2160
FILL = (SCORE_LEFT - BOTTOM_WIDTH) / MAP_RIGHT
VERSIONS = {            # the end of the folder's name and of the title -> the factor
    "minimap x1.11 (1.67x the game)": (5 / 3) / 1.5,
    "minimap x1.17 (1.75x the game)": 1.75 / 1.5,
    "minimap x1.25": 1.25,
    "minimap x1.33 (2x the game)": 4 / 3,    # v3 is 1.5 times the game's panel already
    "minimap x1.5": 1.5,
    "minimap x1.43 up to the scores": FILL,
}
NO_SCORE_BOX = ("minimap x1.17 (1.75x the game)",)     # these also as "<label> - no score box"
LIGHT_BOXES = {         # these also as "<label> - score box at <opacity in per cent>"
    "minimap x1.17 (1.75x the game)": (50, 25, 20, 10),
}
GAME_BOX_ALPHA = 191    # the dark boxes' alpha in the game's pieces
BOX_PIECES = "textures/ingame/panels/npanel_*_4k.png"
CLEAR_PIECES = {        # the score box's piece -> a material of the game's with an empty picture
    "TL": "BackgroundDecorationOrnamentTopLeft", "TC": "BackgroundDecorationTopBar",
    "TR": "BackgroundDecorationOrnamentTopRight", "CL": "BackgroundDecorationLeftBar",
    "CC": "BackgroundDecorationTopBar", "CR": "BackgroundDecorationRightBar",
    "BL": "BackgroundDecorationOrnamentBottomLeft", "BC": "BackgroundDecorationBottomBar",
    "BR": "BackgroundDecorationOrnamentBottomRight",
}
MAP_BUTTONS = ("ButtonFlare", "ButtonPlayer", "ButtonFilter", "ButtonColor")
MENU_BUTTONS = ("Menu", "Diplomacy", "Chat", "Objectives", "Settings", "Techtree")
MENU_ROW_MIDDLE = "Diplomacy"   # the third of the five in the row, right under the tech tree button
MENU_SPREAD = 1.0               # 1.12 was tried on 2026-12-08: the left button came out cropped in game,
                                # also with the panel's edge moved left; the user had it undone
SHIFT_RIGHT = ("commandpanel.json", "resourcepanel.json", "technologyprogresspanel.json",
               "worldtimerpanel.json", "timerpanel.json")
BOX = ("xorigin", "yorigin", "width", "height")


def scale_box(text: str, path: tuple, factor: float, widget: str, notes: list) -> str:
    """The four numbers of a ViewPort or an Image multiplied by factor."""
    old = [widgetui.get_value(text, path + (key,), widget) for key in BOX]
    new = [round(v * factor) for v in old]
    for key, value in zip(BOX, new):
        text = widgetui.set_value(text, path + (key,), value, widget)
    notes.append(f"  {widget or 'the panel'}/{path[-1]}: {old} -> {new}")
    return text


def larger_map_panel(text: str, factor: float) -> tuple:
    notes = []
    text = scale_box(text, ("Collection", "ViewPort"), factor, None, notes)
    text = move(text, "yorigin", SCREEN_HEIGHT, notes)      # aligned BottomRight: the bottom stays on the screen's
    text = scale_box(text, ("ViewPort",), factor, "Background", notes)
    for button in MAP_BUTTONS:
        text = scale_box(text, ("ViewPort",), factor, button, notes)
        radius = widgetui.get_value(text, ("Radius",), button)
        text = widgetui.set_value(text, ("Radius",), round(radius * factor), button)
    # the minimap: its picture placed so that the centre stays where the panel's cross is
    view = [widgetui.get_value(text, ("ViewPort", k), "MapView") for k in BOX]
    image = [widgetui.get_value(text, ("Image", k), "MapView") for k in BOX]
    centre = [view[i] - view[i + 2] / 2 + image[i] + image[i + 2] / 2 for i in (0, 1)]
    text = scale_box(text, ("ViewPort",), factor, "MapView", notes)
    text = scale_box(text, ("Image",), factor, "MapView", notes)
    view = [widgetui.get_value(text, ("ViewPort", k), "MapView") for k in BOX]
    image = [widgetui.get_value(text, ("Image", k), "MapView") for k in BOX]
    for i, key in enumerate(BOX[:2]):
        wanted = centre[i] * factor - (view[i] - view[i + 2] / 2) - image[i + 2] / 2
        text = widgetui.set_value(text, ("Image", key), round(wanted), "MapView")
        got = view[i] - view[i + 2] / 2 + round(wanted) + image[i + 2] / 2
        notes.append(f"  minimap centre {key[0]}: {got:g} in the panel (the cross at {centre[i] * factor:g})")
    return text, notes


def larger_menu(text: str, factor: float) -> tuple:
    """The menu buttons kept where they are on the map panel's picture: the row along its
    bottom and the tech tree button beside the lower left round one. Places and sizes grow
    from the screen's bottom left corner, as the map panel does."""
    notes = []
    box = {k: widgetui.get_value(text, ("Collection", "ViewPort", k)) for k in BOX}
    left, top = box["xorigin"] - box["width"], box["yorigin"]           # aligned TopRight
    new_left, new_top = round(left * factor), SCREEN_HEIGHT - round((SCREEN_HEIGHT - top) * factor)
    text = move(text, "xorigin", new_left + box["width"], notes)
    text = move(text, "yorigin", new_top, notes)
    for button in MENU_BUTTONS:
        text = scale_box(text, ("ViewPort",), factor, button, notes)
        radius = widgetui.get_value(text, ("Radius",), button)
        text = widgetui.set_value(text, ("Radius",), round(radius * factor), button)
    # the row spread out from its middle button, which stays under the tech tree one
    middle = widgetui.get_value(text, ("ViewPort", "xorigin"), MENU_ROW_MIDDLE)
    row_y = widgetui.get_value(text, ("ViewPort", "yorigin"), MENU_ROW_MIDDLE)
    row = sorted((widgetui.get_value(text, ("ViewPort", "xorigin"), b), b) for b in MENU_BUTTONS
                 if widgetui.get_value(text, ("ViewPort", "yorigin"), b) == row_y)   # not the tech tree button
    step = round((row[-1][0] - row[0][0]) / (len(row) - 1) * MENU_SPREAD)            # the same between all
    at = [b for _, b in row].index(MENU_ROW_MIDDLE)
    for i, (x, button) in enumerate(row):
        spread = middle + (i - at) * step
        text = widgetui.set_value(text, ("ViewPort", "xorigin"), spread, button)
        notes.append(f"  {button} spread: x {x} -> {spread}")
    # the game cuts a button off at the panel's left edge (seen in game, 2026-12-08): the panel
    # starts further left by what the row sticks out, and the buttons stand as much further in
    boxes = {b: [widgetui.get_value(text, ("ViewPort", k), b) for k in BOX] for b in MENU_BUTTONS}
    out = max(0, -min(x - (w + 1) // 2 for x, _, w, _ in boxes.values()))
    if out:
        for button, (x, _, _, _) in boxes.items():
            text = widgetui.set_value(text, ("ViewPort", "xorigin"), x + out, button)
        right = widgetui.get_value(text, ("Collection", "ViewPort", "xorigin"))
        text = move(text, "xorigin", right - out, notes)
        notes.append(f"  the panel starts {out} px further left, its buttons stand {out} px further in")
    return text, notes


def move(text: str, key: str, new: int, notes: list) -> str:
    old = widgetui.get_value(text, ("Collection", "ViewPort", key))
    notes.append(f"  {key}: {old} -> {new}")
    return widgetui.set_value(text, ("Collection", "ViewPort", key), new)


def lighter_boxes(out: Path, percent: int) -> list:
    """The game's dark box pieces copied into the mod, as opaque as percent says."""
    alpha = round(255 * percent / 100)
    notes = []
    pieces = sorted(ui_mod.GAME.glob(BOX_PIECES))
    assert len(pieces) == 9, pieces
    for piece in pieces:
        game = Image.open(piece).convert("RGBA")
        assert game.getchannel("A").getextrema()[1] == GAME_BOX_ALPHA, piece
        light = see_through(game, round(alpha * 255 / GAME_BOX_ALPHA))
        target = out / "widgetui" / piece.relative_to(ui_mod.GAME)
        target.parent.mkdir(parents=True, exist_ok=True)
        assert light.getchannel("A").getextrema()[1] == alpha, (piece, alpha)
        light.save(target)
        notes.append(f"  {piece.name}: alpha {game.getchannel('A').getextrema()} -> "
                     f"{light.getchannel('A').getextrema()}")
    return notes


def build(label: str, factor: float, score="game"):
    """score: "game" = the box as the game draws it, "none" = no box, a number = its opacity in per cent."""
    score_box = score != "none"
    if score == "none":
        label += " - no score box"
    elif score != "game":
        label += f" - score box at {score}"
    out = SOURCE.with_name(f"{SOURCE.name} - {label}")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SOURCE, out)
    info = json.loads((out / "info.json").read_text(encoding="utf-8"))
    info.update(Title=f"{info['Title']} - {label}",
                Description=info["Description"] + f" This one: the minimap {factor:.2f} times larger, "
                            "the bottom panels moved right to make room (2026-12-06)."
                            + {"game": "", "none": " No dark box behind the scores (2026-12-12)."}.get(
                                score, " The dark box behind the scores, and the notices' and objectives', "
                                       f"at {score} per cent opacity (2026-12-12)."))
    modinfo.write(out / "info.json", info, compact=True)

    dx = round(MAP_RIGHT * factor) - MAP_RIGHT
    print(f"{out.name}: factor {factor:.4f}, the panels to the right move by {dx}, "
          f"they end at x {MAP_RIGHT + dx + BOTTOM_WIDTH} (score box from {SCORE_LEFT}); "
          f"the map panel is {round(620 * factor)} px high")
    changes = {}
    text, notes = larger_map_panel(ui_mod.read_layout(out / "widgetui" / "mappanel.json"), factor)
    changes["mappanel.json"] = (text, notes)
    changes["menupanel.json"] = larger_menu(ui_mod.read_layout(out / "widgetui" / "menupanel.json"), factor)
    for name in SHIFT_RIGHT:
        notes = []
        text = ui_mod.read_layout(out / "widgetui" / name)
        text = move(text, "xorigin", widgetui.get_value(text, ("Collection", "ViewPort", "xorigin")) + dx, notes)
        changes[name] = (text, notes)
    notes = []                                  # chat and events: bottom left, the bottom edge inside the map panel
    text = ui_mod.read_layout(out / "widgetui" / "notificationpanel.json")
    y = widgetui.get_value(text, ("Collection", "ViewPort", "yorigin"))
    text = move(text, "yorigin", SCREEN_HEIGHT - round((SCREEN_HEIGHT - y) * factor), notes)
    changes["notificationpanel.json"] = (text, notes)
    notes = []                                  # the game's notices: as far above the map panel's top as before
    text = ui_mod.read_layout(out / "widgetui" / "GameNotificationPanel.json")
    y = widgetui.get_value(text, ("Collection", "ViewPort", "yorigin"))
    text = move(text, "yorigin", y - (round(620 * factor) - 620), notes)
    changes["GameNotificationPanel.json"] = (text, notes)
    if not score_box:
        text = ui_mod.read_layout(out / "widgetui" / "scorepanel.json")
        notes = []
        for piece, clear in CLEAR_PIECES.items():
            old = f'"BlackPanel_{piece}"'
            notes.append(f"  {old} -> {clear}, {text.count(old)} states")
            text = text.replace(old, f'"{clear}"')
        assert "BlackPanel" not in text
        changes["scorepanel.json"] = (text, notes)

    for name, (text, notes) in changes.items():
        json.loads(text)
        with open(out / "widgetui" / name, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print(f" {name}:", *notes, sep="\n")
    if score not in ("game", "none"):
        print(f" {BOX_PIECES}:", *lighter_boxes(out, score), sep="\n")


def main():
    for label, factor in VERSIONS.items():
        build(label, factor)
        if label in NO_SCORE_BOX:
            build(label, factor, score="none")
        for percent in LIGHT_BOXES.get(label, ()):
            build(label, factor, score=percent)


if __name__ == "__main__":
    main()
