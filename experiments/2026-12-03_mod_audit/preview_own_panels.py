r"""Preview: the Macedonian and Thracian panels of ui v3 (copies of the Greek ones) against
panels made from the game's own Macedonian and Thracian art (2026-12-03).

    cd new_mandala\mandala
    .venv\Scripts\python.exe ..\experiments\2026-12-03_mod_audit\preview_own_panels.py

The proposal, as the mod made its Greek panels (checked: the mod's Greek command
and selection panels are exactly the game's at 128/255):
- command-panel_collapsed / _extended, single-selection-panel = the game's art at
  128/255 (`see_through`), the extended and selection panel cut as `ui_mod.CUT`;
- map-panel = v3's (the Greek one with the minimap ring and cross), every pixel
  that is plain Greek art at 128/255 there replaced by the culture's art at 128/255.
Writes output/1_interface/ui_mod/macedonian_thracian_panels_preview.png (before = v3, after = the
proposal) and nothing else.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[2] / "mandala"
sys.path.insert(0, str(PROJECT / "scripts"))
import ui_mod as u  # noqa: E402
from panel_transparency import see_through  # noqa: E402

OPACITY = 128
GAME_PANELS = u.GAME / "textures" / "ingame" / "panels"
V3 = u.OUTPUT / u.NAME / u.PANELS


def game(culture, name):
    return see_through(Image.open(GAME_PANELS / culture / name), OPACITY)


def proposal(culture):
    collapsed = game(culture, "command-panel_collapsed.png")
    extended = u.fit_command_panel(game(culture, "command-panel_extended.png"), u.CUT[culture])
    selection = u.cut_top(game(culture, "single-selection-panel.png"), u.CUT[culture])
    v3_map = np.asarray(Image.open(V3 / culture / "map-panel.png").convert("RGBA"))
    greek = np.asarray(game("GREEK", "map-panel.png").convert("RGBA"))
    own = np.asarray(game(culture, "map-panel.png").convert("RGBA"))
    marks = (v3_map != greek).any(axis=2)          # the mod's own: minimap, ring, cross
    map_panel = Image.fromarray(np.where(marks[..., None], v3_map, own))
    return collapsed, extended, selection, map_panel, int(marks.sum())


def main():
    pairs = []
    for culture in ("MACEDONIAN", "THRACIAN"):
        now = [Image.open(V3 / culture / n).convert("RGBA") for n in
               ("command-panel_extended.png", "single-selection-panel.png", "map-panel.png")]
        collapsed, extended, selection, map_panel, kept = proposal(culture)
        print(f"{culture}: {kept} map panel pixels kept from v3 (minimap, ring, cross)")
        pairs.append((f"{culture} bottom panels (now = Greek art)",
                      u.bottom_panels(now[2], now[0], now[1]), u.bottom_panels(map_panel, extended, selection)))
        pairs.append((f"{culture} map panel", now[2], map_panel))
    target = u.OUTPUT / "macedonian_thracian_panels_preview.png"
    u.preview(pairs, target)
    print(f"written: {target}")


if __name__ == "__main__":
    main()
