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

`collect` copies into INPUT:

    org/            the game's x2 SLD files of these foundations
    old/            the old mod's SLD files, the files that are replaced
    old/anne_orgs/  Anne's x2 SMX files, which the old mod's SLD files were made from
    old/mod/        the old mod's info.json and thumbnail.png

A run writes OUTPUT/<name>.sld for every foundation (and the frames as SLX
projects: OUTPUT/<name>/ with the sign, OUTPUT/org/<name>/ without), then all
of them into OUTPUT/mod/<MOD_NAME>, a folder that goes as it is into the
game's mods\local, and OUTPUT/preview.png: every foundation's last stage, the
old mod's on the left, the new one on the right.
"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import Labels, find_label, run, sld         # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
OLD_MOD = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods\local"
               r"\[sempire] Building Foundation Label (with Player Color) - farms")
INPUT = PROJECT.parent / "input_data" / "foundations"
OUTPUT = PROJECT.parent / "output" / "foundations"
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
        (mod / "info.json").write_text(json.dumps({"Author": "Anne HK", "CacheStatus": 0,
                                                   "Description": "No Description",
                                                   "Title": MOD_NAME}))
    print(f"mod: {mod}")


def window(frame, left, top, right, bottom):
    """A frame's picture cut or grown to so many pixels around its anchor, on magenta."""
    out = np.full((top + bottom, left + right, 3), (255, 0, 255), np.uint8)
    x, y = left - frame.anchor[0], top - frame.anchor[1]        # the frame's corner in out
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(out.shape[1], x + frame.width), min(out.shape[0], y + frame.height)
    out[y0:y1, x0:x1] = frame.image[y0 - y:y1 - y, x0 - x:x1 - x]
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
    print(f"{len(chosen)} foundations in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["collect"]:
        collect()
    elif arguments == ["mod"]:
        make_mod()
    else:
        main(arguments or None)
