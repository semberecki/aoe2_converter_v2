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

The menu buttons in the bottom left corner, the scores in the bottom right
one and the messages stay where they are.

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

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import modinfo, widgetui   # noqa: E402
import ui_mod                           # noqa: E402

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
MAP_BUTTONS = ("ButtonFlare", "ButtonPlayer", "ButtonFilter", "ButtonColor")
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


def move(text: str, key: str, new: int, notes: list) -> str:
    old = widgetui.get_value(text, ("Collection", "ViewPort", key))
    notes.append(f"  {key}: {old} -> {new}")
    return widgetui.set_value(text, ("Collection", "ViewPort", key), new)


def build(label: str, factor: float):
    out = SOURCE.with_name(f"{SOURCE.name} - {label}")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SOURCE, out)
    info = json.loads((out / "info.json").read_text(encoding="utf-8"))
    info.update(Title=f"{info['Title']} - {label}",
                Description=info["Description"] + f" This one: the minimap {factor:.2f} times larger, "
                            "the bottom panels moved right to make room (2026-12-06).")
    modinfo.write(out / "info.json", info, compact=True)

    dx = round(MAP_RIGHT * factor) - MAP_RIGHT
    print(f"{out.name}: factor {factor:.4f}, the panels to the right move by {dx}, "
          f"they end at x {MAP_RIGHT + dx + BOTTOM_WIDTH} (score box from {SCORE_LEFT}); "
          f"the map panel is {round(620 * factor)} px high")
    changes = {}
    text, notes = larger_map_panel(ui_mod.read_layout(out / "widgetui" / "mappanel.json"), factor)
    changes["mappanel.json"] = (text, notes)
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

    for name, (text, notes) in changes.items():
        json.loads(text)
        with open(out / "widgetui" / name, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print(f" {name}:", *notes, sep="\n")


def main():
    for label, factor in VERSIONS.items():
        build(label, factor)


if __name__ == "__main__":
    main()
