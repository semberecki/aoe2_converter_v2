r"""RoomOnFire's Short Walls, rebuilt from the game's own SLD files.

The mod "604137_[RoomOnFire] - Short Walls" (a copy in INPUT_MOD) lowers the
stone and fortified walls of the 13 regular architecture styles: 260 SLD
files, x1 and x2, the wall, its construction and its three damage stages. In
every column of a frame the wall above a band of plain wall moves down, the
foot stays; broken and sloped parts are squeezed instead. Its shadows are cast
anew for the lower wall.

What its SLD files do not do well (2026-11-30):

* the picture is packed anew. The part that moved, moved by 54 rows or 62
  or 27 - not whole blocks of 4 - so its pixels went into other blocks: its
  colours are off the game's by 4-5 on average (of 255), the player colour
  has a third of its steps left. Of all its blocks, 14% come out as the
  game's (where nothing moved);
* under every wall the ground is filled with shadow 255 (the game's shadows
  never pass about 211), blurred by up to four pixels all round. An unbroken
  wall hides it; beside a wall under construction, through the gaps of a
  damaged one and inside a tower being built it shows as a dark rectangle.

This script makes the same walls from the game's files (mandala.rowmap): it
finds, column by column, which of the game's rows the mod's frame shows,
rounds every part that moved as a whole to whole blocks (the wall comes out
up to 2 pixels lower or higher than the mod drew it, see ROUNDING below), and
takes the pixels, their player colour and, where they moved by whole blocks,
their blocks byte for byte from the game's file. The shadow is the mod's,
without the filling: where that showed, the shadow of the ground around it is
carried over smoothly (none where no ground reaches). The Norse straight wall
(frame 4) keeps the mod's anchor: the game draws it 16 pixels higher than the
other styles do theirs (8 at x1), and the mod set that right.

There are two versions (VARIANTS), each a mod of its own name that keeps the
original's folder name in it, with a description of what was done and
RoomOnFire's thumbnail. Both replace the same files; one is turned on.

    blocks   MOD_NAME: rounded to whole blocks, as above
    height   MOD_NAME_HEIGHT: every part at RoomOnFire's height; what moved by
             anything but whole blocks is packed anew, from the game's pixels

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\short_walls.py            both versions: files, mod folders, reports, previews
    .venv\Scripts\python.exe scripts\short_walls.py height     one version only (or blocks)
    .venv\Scripts\python.exe scripts\short_walls.py collect    copy the game's files first
    .venv\Scripts\python.exe scripts\short_walls.py mod        only the mod folders, from what was written
    .venv\Scripts\python.exe scripts\short_walls.py b_west_wall_stone_x2.sld ...   only these

`collect` copies the game's 260 files the mod replaces into INPUT/org. A run
of a version writes OUTPUT/<its folder>/<name>.sld (sld, sld_height), then
OUTPUT/mod/<its name> (a folder that goes as it is into the game's
mods\local), OUTPUT/report<suffix>.txt and OUTPUT/preview<suffix>.png (the
game | the mod | the new, for the files in PREVIEW).

ROUNDING: a part that moved by a number of rows that is not a multiple of 4
is moved to the nearest one; halfway, an x1 sprite takes the smaller shift
(26 -> 24) and an x2 sprite twice what its x1 counterpart took (54 = 2 x 27
-> 2 x 28 = 56), so that both sizes stay alike.
"""
import json
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import rowmap, sld        # noqa: E402
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
ORIGINAL = "604137_[RoomOnFire] - Short Walls"     # the mod rebuilt: its folder, 604137 its number
INPUT_MOD = PROJECT.parent / "input_data" / "5_buildings_walls" / "short_walls" / "mods" / ORIGINAL
INPUT = PROJECT.parent / "input_data" / "5_buildings_walls" / "short_walls"
OUTPUT = PROJECT.parent / "output" / "5_buildings_walls" / "short_walls"

# the new mod: its folder and its title in the game's list of mods
MOD_NAME = f"[sempire] Short Walls (proper SLD) - from {ORIGINAL}"
AUTHOR = "RoomOnFire; rebuilt by [sempire]"
DESCRIPTION = (
    "Lower stone and fortified walls for all 13 regular architecture styles, standard and UHD, "
    "with the walls under construction and the damaged ones: the original mod "
    "\"[RoomOnFire] - Short Walls\" (604137, by RoomOnFire), rebuilt from the game's own "
    "graphics (2026-11-30).\n"
    "\n"
    "What is different from the original:\n"
    "- Sharper: every pixel and its player colour are the game's own. The parts that are "
    "lowered move by whole 4 x 4 blocks of the SLD files, so 78% of the blocks are the game's "
    "byte for byte; the original packed them anew (colours 2.5 off the game's on average, "
    "player colour in coarser steps). The walls are within 2 pixels of the original's height.\n"
    "- No dark rectangles: the original fills the ground under every wall with full shadow, "
    "seen beside walls under construction, through the gaps of damaged walls and inside towers "
    "being built. Now the ground there has the shadow of the ground around it.\n"
    "- Unchanged: the shadows cast anew for the lower walls, the Norse straight wall set as low "
    "as the others, and the thumbnail are RoomOnFire's.\n"
    "\n"
    "Another version, \"[sempire] Short Walls (proper SLD, RoomOnFire height)\", keeps every wall "
    "at the original's height. Both replace the same files: turn on one of them.\n"
    "\n"
    "Original by RoomOnFire - all their mods: search [RoomOnFire]. Graphics only."
)
# the second version: every part at RoomOnFire's height, not rounded to whole blocks
MOD_NAME_HEIGHT = f"[sempire] Short Walls (proper SLD, RoomOnFire height) - from {ORIGINAL}"
DESCRIPTION_HEIGHT = (
    "Lower stone and fortified walls for all 13 regular architecture styles, standard and UHD, "
    "with the walls under construction and the damaged ones: the original mod "
    "\"[RoomOnFire] - Short Walls\" (604137, by RoomOnFire), rebuilt from the game's own "
    "graphics (2026-11-30), every wall at the original's height.\n"
    "\n"
    "What is different from the original:\n"
    "- Truer colours: every pixel and its player colour are the game's own, packed once from "
    "the game's pixels; where nothing moved, or a part moved by whole 4 x 4 blocks of the SLD "
    "files, the blocks are the game's byte for byte (47% of them). Colours 2.2 off the game's "
    "on average (the original 2.5), the player colour almost exact (the original in coarser "
    "steps).\n"
    "- No dark rectangles: the original fills the ground under every wall with full shadow, "
    "seen beside walls under construction, through the gaps of damaged walls and inside towers "
    "being built. Now the ground there has the shadow of the ground around it.\n"
    "- Unchanged: the heights, the shadows cast anew for the lower walls, the Norse straight "
    "wall set as low as the others, and the thumbnail are RoomOnFire's.\n"
    "\n"
    "Another version, \"[sempire] Short Walls (proper SLD)\", moves the lowered parts by whole "
    "blocks instead (sharper still, walls within 2 pixels of this height). Both replace the "
    "same files: turn on one of them.\n"
    "\n"
    "Original by RoomOnFire - all their mods: search [RoomOnFire]. Graphics only."
)

# blocks: rounded to whole blocks (the first version); height: at RoomOnFire's height.
# folder: where in OUTPUT the SLD files go; suffix: of report.txt and preview.png
VARIANTS = {
    "blocks": dict(name=MOD_NAME, description=DESCRIPTION, whole_blocks=True,
                   folder="sld", suffix=""),
    "height": dict(name=MOD_NAME_HEIGHT, description=DESCRIPTION_HEIGHT, whole_blocks=False,
                   folder="sld_height", suffix="_height"),
}

WORKERS = 12           # files done at the same time, one process each
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
PREVIEW = [             # preview.png: these files, every frame
    "b_west_wall_stone_x2.sld",
    "b_nors_wall_stone_x2.sld",
    "b_asia_wall_fortified_x2.sld",
    "b_afri_wall_fortified_destr_75_x2.sld",
    "b_ceas_wall_stone_destr_75_x2.sld",
    "b_slav_wall_fortified_constr_x2.sld",
]
# -------------------------------------------------------------------------

GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"


def mod_files():
    """The names of the mod's SLD files (stops if the mod's copy is not there: a run on an empty
    list would crash, and the `mod` step would replace the built mod with an empty one)."""
    names = sorted(path.name for path in (INPUT_MOD / GRAPHICS).glob("*.sld"))
    if not names:
        raise SystemExit(f"no SLD files in {INPUT_MOD / GRAPHICS}: is INPUT_MOD right?")
    return names


def collect():
    """Copy the game's files that the mod replaces into INPUT/org."""
    (INPUT / "org").mkdir(parents=True, exist_ok=True)
    copied = 0
    for name in mod_files():
        target = INPUT / "org" / name
        if not target.exists():
            shutil.copy2(GAME / name, target)
            copied += 1
    print(f"{copied} files copied into {INPUT / 'org'}")


def one(name, variant="blocks", output=OUTPUT):
    """Rebuild one file; returns its name and what rowmap.rebuild says about it."""
    game = INPUT / "org" / name
    if not game.is_file():
        raise SystemExit(f"{game} is missing - run the script with 'collect' first")
    settings = VARIANTS[variant]
    return name, rowmap.rebuild(game, INPUT_MOD / GRAPHICS / name,
                                output / settings["folder"] / name, overwrite=OVERWRITE,
                                whole_blocks=settings["whole_blocks"])


def report(results, path):
    """report.txt: per file the blocks taken over and how each frame was moved; a summary."""
    lines = []
    total = {}
    lowered, rebuilt, lowered_player, rebuilt_player, weights = [], [], [], [], []
    seen = unmatched = 0
    for name, done in results:
        blocks = ", ".join(f"{layer} {kept}/{written}" for layer, (kept, written) in done.blocks.items())
        lines.append(f"{name}: blocks taken over unchanged: {blocks}")
        for layer, (kept, written) in done.blocks.items():
            total[layer] = [a + b for a, b in zip(total.get(layer, [0, 0]), (kept, written))]
        for index, frame in enumerate(done.frames):
            moves = ", ".join(f"{a} -> {b}" for a, b in frame.plateaus.items()) or "nothing moved"
            extra = []
            if frame.filling_seen:
                extra.append(f"filled shadow seen on {frame.filling_seen} px, now ground")
            if frame.unmatched:
                extra.append(f"{frame.unmatched} columns taken over from the mod as they are")
            lines.append(f"  frame {index + 1}: {moves}; off the game's pixels: mod "
                         f"{frame.lowered_off:.2f} / player {frame.lowered_player_off:.2f}, new "
                         f"{frame.rebuilt_off:.2f} / player {frame.rebuilt_player_off:.2f}"
                         + ("; " + "; ".join(extra) if extra else ""))
            lowered.append(frame.lowered_off)
            rebuilt.append(frame.rebuilt_off)
            lowered_player.append(frame.lowered_player_off)
            rebuilt_player.append(frame.rebuilt_player_off)
            weights.append(1)
            seen += frame.filling_seen
            unmatched += frame.unmatched
    summary = [f"{len(results)} files, {len(weights)} frames",
               "blocks taken over unchanged from the game's files (main, player) or the mod's "
               "(shadow): " + ", ".join(f"{layer} {kept} of {written} ({100 * kept / max(written, 1):.0f}%)"
                                        for layer, (kept, written) in total.items()),
               f"off the game's pixels, mean per colour channel (frames' mean): mod {np.mean(lowered):.2f}, "
               f"new {np.mean(rebuilt):.2f}; player colour strength: mod {np.mean(lowered_player):.2f}, "
               f"new {np.mean(rebuilt_player):.2f}",
               f"filled shadow under the walls seen: {seen} px in all, now the ground's shadow",
               f"columns taken over from the mod as they are (the game's has fewer pixels): {unmatched}"]
    path.write_text("\n".join(summary + [""] + lines) + "\n", encoding="utf-8")
    print("\n".join(summary))
    print(f"report: {path}")


GROUND = np.array([96, 128, 64], np.float32)
BLUE = np.array([40, 80, 230], np.float32)


def picture(frame):
    """A frame roughly as the game shows it, on grass, the player colour blue."""
    out = np.empty(frame.alpha.shape + (3,), np.float32)
    out[:] = GROUND
    if frame.shadow is not None:
        out *= 1 - frame.shadow.astype(np.float32)[..., None] / 255 * 0.6
    colour = frame.rgb.astype(np.float32)
    if frame.player is not None:
        strength = frame.player.astype(np.float32)[..., None] / 255
        colour = colour * (1 - strength) + BLUE * colour.mean(axis=2, keepdims=True) / 255 * 1.6 * strength
    out[frame.alpha] = colour[frame.alpha]
    return np.clip(out, 0, 255).astype(np.uint8)


def preview(variant="blocks", names=PREVIEW, output=OUTPUT):
    """preview<suffix>.png: for each file the game's frames, the mod's and the new ones, one row each."""
    sld._smxconv()
    from smxconv import sld as files
    settings = VARIANTS[variant]
    rows = []
    for name in names:
        sources = [("game", INPUT / "org" / name), ("RoomOnFire", INPUT_MOD / GRAPHICS / name),
                   (f"new ({variant})", output / settings["folder"] / name)]
        sprites = [(label, files.read_sld(str(path)).frames) for label, path in sources]
        boxes = []
        for index in range(len(sprites[0][1])):
            box = None
            for _label, frames in sprites:
                frame = frames[index]
                ys, xs = np.nonzero(frame.alpha | (frame.shadow > 0 if frame.shadow is not None else False))
                if ys.size == 0:
                    continue
                part = (xs.min() - frame.anchor_x, ys.min() - frame.anchor_y,
                        xs.max() + 1 - frame.anchor_x, ys.max() + 1 - frame.anchor_y)
                box = part if box is None else (min(box[0], part[0]), min(box[1], part[1]),
                                                max(box[2], part[2]), max(box[3], part[3]))
            boxes.append(box or (0, 0, 4, 4))
        for label, frames in sprites:
            tiles = []
            for frame, (left, top, right, bottom) in zip(frames, boxes):
                tile = np.empty((bottom - top, right - left, 3), np.uint8)
                tile[:] = GROUND.astype(np.uint8)
                full = picture(frame)
                y0, x0 = frame.anchor_y + top, frame.anchor_x + left
                ys = slice(max(y0, 0), min(y0 + tile.shape[0], full.shape[0]))
                xs = slice(max(x0, 0), min(x0 + tile.shape[1], full.shape[1]))
                tile[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = full[ys, xs]
                tiles.append(np.pad(tile, ((0, 0), (0, 8), (0, 0)), constant_values=30))
            height = max(tile.shape[0] for tile in tiles)
            strip = np.concatenate([np.pad(tile, ((height - tile.shape[0], 0), (0, 0), (0, 0)),
                                           constant_values=30) for tile in tiles], axis=1)
            title = Image.new("RGB", (strip.shape[1], 18), (30, 30, 30))
            ImageDraw.Draw(title).text((4, 3), f"{label}: {name}", fill=(255, 255, 255))
            rows.append(np.concatenate([np.asarray(title), strip], axis=0))
    width = max(row.shape[1] for row in rows)
    sheet = np.concatenate([np.pad(row, ((0, 6), (0, width - row.shape[1]), (0, 0)), constant_values=30)
                            for row in rows], axis=0)
    path = output / f"preview{settings['suffix']}.png"
    Image.fromarray(sheet).save(path)
    print(f"preview: {path}")


def make_mod(variant="blocks", output=OUTPUT):
    """OUTPUT/mod/<its name>: the variant's files, an info.json of the new mod (its
    name, AUTHOR, its description) and the original's thumbnail."""
    settings = VARIANTS[variant]
    files = output / settings["folder"]
    missing = [name for name in mod_files() if not (files / name).is_file()]
    if missing:
        raise SystemExit(f"{len(missing)} files are not in {files} yet (first: {missing[0]}) - "
                         f"run the script with '{variant}' first")
    mod = output / "mod" / settings["name"]
    if mod.exists():
        shutil.rmtree(mod)
    (mod / GRAPHICS).mkdir(parents=True)
    for name in mod_files():
        shutil.copy2(files / name, mod / GRAPHICS / name)
    info = {"Author": AUTHOR, "CacheStatus": 0, "Description": settings["description"],
            "Title": settings["name"]}
    modinfo.write(mod / "info.json", info)
    if (INPUT_MOD / "thumbnail.jpg").is_file():
        shutil.copy2(INPUT_MOD / "thumbnail.jpg", mod / "thumbnail.jpg")
    print(f"mod: {mod}")


def main(variant="blocks", names=None, output=OUTPUT):
    """One variant: the files (all, or ``names``), the report; for all of them the mod folder
    and the preview."""
    started = time.perf_counter()
    every = names is None
    names = mod_files() if every else names
    suffix = VARIANTS[variant]["suffix"]
    print(f"{variant}: {VARIANTS[variant]['name']}")
    results = []
    with ProcessPoolExecutor(min(WORKERS, len(names))) as pool:
        for count, (name, done) in enumerate(pool.map(one, names, [variant] * len(names),
                                                      [output] * len(names)), 1):
            results.append((name, done))
            if count % 20 == 0 or count == len(names):
                print(f"{count} of {len(names)} files ({time.perf_counter() - started:.0f} s)")
    report(results, output / (f"report{suffix}.txt" if every else f"report{suffix}_some.txt"))
    if every:
        make_mod(variant, output)
        preview(variant, output=output)
    print(f"done in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    arguments = sys.argv[1:]
    chosen = [argument for argument in arguments if argument in VARIANTS] or list(VARIANTS)
    rest = [argument for argument in arguments if argument not in VARIANTS]
    if rest == ["collect"]:
        collect()
    elif rest == ["mod"]:
        for variant in chosen:
            make_mod(variant)
    elif not rest:
        for variant in chosen:
            main(variant)
    elif all(argument.endswith(".sld") for argument in rest):
        for variant in chosen:
            main(variant, rest)
    else:
        raise SystemExit(f"unknown: {' '.join(rest)} (collect, mod, file names, or nothing; "
                         f"before them blocks or height for one version only)")
