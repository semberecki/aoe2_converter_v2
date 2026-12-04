r"""Side by side: seven old visual mods and the game's own sprites they replace.

The folder input_data\6_trees_plants_fish\old_visual_mods holds seven mods
from the game's mods\subscribed (2020-2022, SMX files): DauT Castle,
Clickable Felled Trees, Anne HK's New Dock for Fish Boom, her Selected Small
Trees with Grid Shadow and Bold Fish Border, No more plants and No Stumps.
This script draws, for each of them, the mod's frames above the game's
current frames of the same file, anchors on one line, so that what a mod
changes - and what the game has changed since - can be seen at a glance.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\old_mods_review.py            all pictures
    .venv\Scripts\python.exe scripts\old_mods_review.py collect    copy the game's files first

`collect` copies the game's SLD files that the mods replace (and their
neighbours: all docks, trees, plants and fish) into GAME. Pictures go to
OUTPUT, one or more per mod, numbered. Everything shown is the x2 (UHD) file;
shadows are drawn as a darkening of the ground, player colour as blue.
"""
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import sld  # noqa: E402

# ---------------------------------------------------------------- settings
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
MODS = PROJECT.parent / "input_data" / "6_trees_plants_fish" / "old_visual_mods"
GAME = MODS / "game"            # what `collect` copies (beside the mods, as in villager_event)
OUTPUT = PROJECT.parent / "output" / "6_trees_plants_fish" / "old_visual_mods"

COLLECT = ("*_dock_age?_x2.sld", "n_tree_*_x2.sld", "n_plant_*_x2.sld", "a_fish_*_x2.sld",
           "b_misc_foundation_castle_x2.sld", "s_aura_quest_indicator_lavender_x2.sld")

GRASS = (92, 122, 60)
WATER = (46, 86, 118)
SHADOW = 0.6            # how much a full shadow darkens the ground
GAP = 8                 # pixels between cells
WORKERS = 16
# -------------------------------------------------------------------------

DAUT = "14493_DauT Castle"
FELLED = "20572_Clickable Felled Trees"
DOCK = "211153_Anne_HK - New Dock for Fish Boom"
TREES = "22781_Anne_HK - Selected Small Trees with Grid Shadow"
PLANTS = "2553_No more plants"
STUMPS = "2638_No Stumps"
FISH = "72359_Anne_HK - Bold Fish Border"
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"


def mod_file(mod, name):
    """The mod's file for the sprite ``name`` (SMX or SLD), or None."""
    folder = MODS / mod / GRAPHICS
    for ending in (".smx", ".sld"):
        if (folder / f"{name}{ending}").is_file():
            return folder / f"{name}{ending}"
    return None


def game_file(name):
    path = GAME / f"{name}.sld"
    return path if path.is_file() else None


class Cut:
    """What of a frame is drawn: picture, player colour and shadow, cut to where it is drawn."""

    def __init__(self, f):
        drawn = f.alpha | (f.shadow > 0 if f.shadow is not None else False)
        ys, xs = np.nonzero(drawn)
        if not len(xs):
            ys, xs = np.array([0]), np.array([0])
        rows, columns = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)
        self.anchor_x, self.anchor_y = f.anchor_x - xs.min(), f.anchor_y - ys.min()
        self.rgb, self.alpha = f.rgb[rows, columns], f.alpha[rows, columns]
        self.player = None if f.player is None else f.player[rows, columns]
        self.shadow = None if f.shadow is None else f.shadow[rows, columns]


@lru_cache(maxsize=8)
def frames_of(path):
    return [Cut(f) for f in sld.read_sprite_frames(path)]


def frame(path, index):
    """Frame ``index`` of a file, counted around if the file has fewer; None for no file."""
    if path is None:
        return None
    frames = frames_of(path)
    return frames[index % len(frames)]


def extent(layers):
    """(left, top, right, bottom) of what the layers draw, relative to the anchor."""
    box = None
    for f in layers:
        drawn = f.alpha | (f.shadow > 0 if f.shadow is not None else False)
        ys, xs = np.nonzero(drawn)
        if not len(xs):
            continue
        here = (xs.min() - f.anchor_x, ys.min() - f.anchor_y,
                xs.max() + 1 - f.anchor_x, ys.max() + 1 - f.anchor_y)
        box = here if box is None else (min(box[0], here[0]), min(box[1], here[1]),
                                        max(box[2], here[2]), max(box[3], here[3]))
    return box


def draw(canvas, layers, x, y):
    """Draw the layers onto ``canvas`` (float) with their anchors at (x, y), in order."""
    sld._smxconv()
    from smxconv import convert
    for f in layers:
        if not f.alpha.any() and (f.shadow is None or not f.shadow.any()):
            continue                                # an empty frame
        h, w = f.alpha.shape
        left, top = x - f.anchor_x, y - f.anchor_y
        region = canvas[top:top + h, left:left + w]
        if f.shadow is not None:
            region *= (1 - f.shadow.astype(np.float32) / 255 * SHADOW)[..., np.newaxis]
        rgb = f.rgb.copy()
        if f.player is not None:
            tinted = f.alpha & (f.player > 0)
            rgb[tinted] = convert.tint_blue(f.rgb[tinted], f.player[tinted])
        region[f.alpha] = rgb[f.alpha]


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:                               # Pillow before 10.1
        return ImageFont.load_default()


def band(title, row_labels, columns, ground, scale):
    """One block of the sheet: a title, then one line per row label, one cell per column.

    ``columns`` is a list of (header, cells): ``cells`` holds, for every row, a list
    of (path, frame index) drawn over each other, or None for an empty cell.
    Cells of a column share the anchor's x, cells of a row the anchor's y.
    """
    layers = [[[frame(p, i) for p, i in cell if p is not None] if cell else [] for cell in cells]
              for _, cells in columns]
    boxes = [[extent(cell) for cell in column] for column in layers]
    nothing = (0, 0, 1, 1)
    lefts = [-min((b or nothing)[0] for b in column) for column in boxes]
    rights = [max((b or nothing)[2] for b in column) for column in boxes]
    ups = [-min((boxes[c][r] or nothing)[1] for c in range(len(columns))) for r in range(len(row_labels))]
    downs = [max((boxes[c][r] or nothing)[3] for c in range(len(columns))) for r in range(len(row_labels))]
    width = sum(lefts) + sum(rights) + GAP * (len(columns) + 1)
    height = sum(ups) + sum(downs) + GAP * (len(row_labels) + 1)
    canvas = np.broadcast_to(np.array(ground, np.float32), (height, width, 3)).copy()
    y = GAP
    for r in range(len(row_labels)):
        x = GAP
        for c in range(len(columns)):
            if layers[c][r]:
                draw(canvas, layers[c][r], x + lefts[c], y + ups[r])
            x += lefts[c] + rights[c] + GAP
        y += ups[r] + downs[r] + GAP
    picture = Image.fromarray(canvas.clip(0, 255).astype(np.uint8))
    if scale != 1:
        picture = picture.resize((max(1, round(width * scale)), max(1, round(height * scale))),
                                 Image.LANCZOS)
    # labels around the scaled picture: title on top, column headers, row labels on the left
    label_w, title_h, header_h = 150, 30, 22
    sheet = Image.new("RGB", (label_w + picture.width, title_h + header_h + picture.height), (24, 24, 24))
    sheet.paste(picture, (label_w, title_h + header_h))
    pen = ImageDraw.Draw(sheet)
    pen.text((6, 5), title, fill=(255, 255, 255), font=font(18))
    x = GAP
    for c, (header, _) in enumerate(columns):
        pen.text((label_w + x * scale, title_h + 3), header, fill=(200, 200, 200), font=font(13))
        x += lefts[c] + rights[c] + GAP
    y = GAP
    for r, label in enumerate(row_labels):
        middle = title_h + header_h + (y + ups[r]) * scale
        for k, line in enumerate(label.split("\n")):
            pen.text((6, middle - 8 + 16 * k), line, fill=(255, 255, 255), font=font(14))
        y += ups[r] + downs[r] + GAP
    return sheet


def stack(bands, path):
    """Write the bands one under another as one picture."""
    width = max(b.width for b in bands)
    sheet = Image.new("RGB", (width, sum(b.height for b in bands) + 6 * len(bands)), (12, 12, 12))
    y = 0
    for b in bands:
        sheet.paste(b, (0, y))
        y += b.height + 6
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    return path


def spread(count, wanted):
    """``wanted`` frame indices spread over ``count`` frames."""
    if count <= wanted:
        return list(range(count))
    return sorted(set(np.linspace(0, count - 1, wanted).round().astype(int).tolist()))


def pair(title, rows, ground, scale, wanted=6):
    """Files above each other, at ``wanted`` frames spread over the last one's (the game's) count.

    ``rows`` is a list of (label, path); a row without a file stays empty.
    """
    counted = rows[-1][1] or next(path for _, path in rows if path)
    picked = spread(len(frames_of(counted)), wanted)
    columns = [(f"frame {i + 1}", [[(path, i)] if path else None for _, path in rows]) for i in picked]
    return band(title, [label for label, _ in rows], columns, ground, scale)


# ---------------------------------------------------------------- the pictures

def daut():
    name = "b_misc_foundation_castle_x2"
    rows = [("DauT Castle", mod_file(DAUT, name)), ("game", game_file(name))]
    return stack([pair("DauT Castle - castle foundation, its three stages", rows, GRASS, 0.5)],
                 OUTPUT / "1_daut_castle.png")


def felled():
    name = "n_tree_felled_generic_x2"
    rows = [("Clickable\nFelled Trees", mod_file(FELLED, name)),
            ("Anne's trees\n(wins: priority 1)", mod_file(TREES, name)), ("game", game_file(name))]
    return stack([pair("Felled trees - n_tree_felled_generic, all 6 frames", rows, GRASS, 1)],
                 OUTPUT / "2_felled_trees.png")


def docks():
    names = sorted(p.stem for p in GAME.glob("*_dock_age?_x2.sld"))
    pictures = []
    for part, start in enumerate(range(0, len(names), 8)):
        columns = [(n.replace("b_", "").replace("_dock", "").replace("_x2", ""),
                    [[(mod_file(DOCK, n), 0)] if mod_file(DOCK, n) else None, [(game_file(n), 0)]])
                   for n in names[start:start + 8]]
        title = "" if part else "Anne's New Dock for Fish Boom - one dock for every culture and age"
        pictures.append(band(title, ["Anne's dock", "game"], columns, WATER, 0.4))
    return stack(pictures, OUTPUT / "3_docks.png")


def trees():
    folder = MODS / TREES / GRAPHICS
    names = sorted(p.stem for p in GAME.glob("n_tree_*_x2.sld") if "stump" not in p.stem)
    standing = [n for n in names if "felled" not in n] + [n for n in names if "felled" in n]
    written = []
    for sheet, start in enumerate(range(0, len(standing), 7)):
        bands = []
        for name in standing[start:start + 7]:
            ours, note = mod_file(TREES, name), ""
            if ours is None and (folder / f"{name} .smx").is_file():
                ours = folder / f"{name} .smx"
                note = f"  - in the mod as '{name} .smx': the stray space keeps the game from loading it"
            elif ours is None:
                note = "  - not in the mod: the game's tree shows"
            rows = [("Anne's tree", ours), ("game", game_file(name))]
            bands.append(pair(name.replace("_x2", "") + note, rows, GRASS, 0.5))
        written.append(stack(bands, OUTPUT / f"4_trees_{sheet + 1}.png"))
    return written


def removed(names, mods, path, scale=0.5):
    """What removal mods take away: the game's frames of each file, and which mod hides them."""
    bands = []
    for name in names:
        by = [label for label, mod in mods if mod_file(mod, name)]
        note = ("hidden by " + " and ".join(by)) if by else "NOT hidden - no mod covers it"
        game = game_file(name)
        picked = spread(len(frames_of(game)), 8)
        columns = [(f"frame {i + 1}", [[(game, i)]]) for i in picked]
        bands.append(band(f"{name.replace('_x2', '')} - {note}", ["game"], columns, GRASS, scale))
    return stack(bands, path)


def plants():
    names = sorted(p.stem for p in GAME.glob("n_plant_*_x2.sld")) + ["s_aura_quest_indicator_lavender_x2"]
    return [removed(names[:13], [("No more plants", PLANTS)], OUTPUT / "5_plants_1.png"),
            removed(names[13:], [("No more plants", PLANTS)], OUTPUT / "5_plants_2.png")]


def stumps():
    names = sorted(p.stem for p in GAME.glob("n_tree_stump_*_x2.sld"))
    return removed(names, [("No Stumps", STUMPS), ("Anne's trees", TREES)],
                   OUTPUT / "6_stumps.png", scale=1)


def fish():
    kinds = sorted(p.stem[:-3] for p in GAME.glob("a_fish_*_x2.sld") if "underwater" not in p.stem)
    written = []
    for sheet, start in enumerate(range(0, len(kinds), 5)):
        bands = []
        for kind in kinds[start:start + 5]:
            under, over = f"{kind}_underwater_x2", f"{kind}_x2"
            count = len(frames_of(game_file(over)))
            picked = spread(count, 5)

            def cell(source, i):
                files = [source(under), source(over)]
                return [(p, i) for p in files if p is not None]
            columns = [(f"frame {i + 1}", [cell(lambda n: mod_file(FISH, n), i),
                                           cell(lambda n: None if "underwater" in n else mod_file(FISH, n), i),
                                           cell(game_file, i)])
                       for i in picked]
            bands.append(band(kind.replace("a_fish_", "fish: ") + "  (under-water layer + surface layer)",
                              ["Anne's fish", "Anne's surface\nlayer alone", "game"], columns, WATER, 1))
        written.append(stack(bands, OUTPUT / f"7_fish_{sheet + 1}.png"))
    return written


SHEETS = {"daut": daut, "felled": felled, "docks": docks, "trees": trees, "plants": plants,
          "stumps": stumps, "fish": fish}


def one(key):
    result = SHEETS[key]()
    return result if isinstance(result, list) else [result]


def collect():
    GAME.mkdir(parents=True, exist_ok=True)
    copied = 0
    for pattern in COLLECT:
        for path in INSTALL.glob(pattern):
            shutil.copyfile(path, GAME / path.name)
            copied += 1
    print(f"{copied} files copied into {GAME}")


def main(keys):
    with ProcessPoolExecutor(min(WORKERS, len(keys))) as pool:
        for written in pool.map(one, keys):
            for path in written:
                print(path)


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        main(sys.argv[1:] or list(SHEETS))
