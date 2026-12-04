r"""Anne HK's Selected Small Trees with Grid Shadow, made from the game's own trees.

Her mod (22781, last updated 2026-09) shows every tree small, standing on a
darkened tile: each of her frames is a frame of one of the game's trees
shrunk around its anchor (to 0.42 for the oaks, 0.40, 0.50, 0.37 for the
rainforest, 0.75 for bamboo and reeds), its own shadow kept at about a third
of its darkness, and under it the tile diamond (darkness 26, lighter under
bamboo and reeds, darker under the snowy trees, the mangrove and the felled
trees), the two shadows laid over each other. Several kinds take another kind's trees (the
bushes, green oak, the Asian green maple and most scenario trees are oaks, the
Asian autumn maple is the autumn oak, cypress and Italian pine are olives,
jungle and wax palm are palms, the snowy autumn oak is the snowy pine). Her
felled trees (generic, lush bamboo, three of bamboo) and three dead trees and
three reeds are retouched beyond a plain shrink; her stumps are empty. She
drew it all into SMX files, so in palette colours, and two files are named
"n_tree_scenario_d_x2 .smx" and "..._j_x2 .smx" - with a space, so the game
never loads them.

This script finds, for every frame of hers, the game frame it was made from
and its scale (matching her tree against every frame of every tree, shrunk to
her tree's size), and builds it again from the game's SLD: `sld.pick_frames`
lines the chosen frames up block for block, then each frame is shrunk
(mandala.Scale), its shadow lightened (ShadowStrength), put where her tree
stands (Moved) and laid on the tile (TileShadow, over=True). Her retouched
frames are taken as she drew them, and her stumps (empty frames, as many as
the game's stumps have) go along as her own SMX files: the smx-converter
writes an empty frame with an empty picture layer, where the game's own empty
frames have none, and that has not been tried in the game. Both sizes, each
matched on its own: her x1 trees are not always the x2 ones made smaller (her
x1 cypress is a cypress, her x2 cypress an olive). An x1 frame that matches
nothing takes what its x2 frame was made from.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\small_trees.py            match, build, mod, check, pictures
    .venv\Scripts\python.exe scripts\small_trees.py collect    copy the inputs first
    .venv\Scripts\python.exe scripts\small_trees.py pictures   the check and pictures again

`collect` copies into INPUT:

    org/        the game's tree SLD files (n_tree_*), x1 and x2
    old/        the files of Anne's mod, the two misnamed ones under their right names
    old/mod/    its info.json and thumbnail.jpg

A run writes into OUTPUT: recipe.json (where every frame comes from),
picked/<tree>.sld (the game's frames she chose, in her order), <tree>.sld (and
its frames as SLX projects), OUTPUT/mod/<MOD_NAME> (a folder that goes as it is
into the game's mods\local), check.txt and compare_<n>.png: hers | the new |
the game's own tree of that name.
"""
import json
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import EachFrame, Moved, Scale, ShadowStrength, TileShadow, run, sld  # noqa: E402
from mandala import modinfo  # noqa: E402
from mandala.frame import MASK_NORMAL, MASK_PLAYER                                # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
OLD_MOD = PROJECT.parent / "input_data" / "6_trees_plants_fish" / "old_visual_mods" / \
    "22781_Anne_HK - Selected Small Trees with Grid Shadow"
INPUT = PROJECT.parent / "input_data" / "6_trees_plants_fish" / "small_trees"
OUTPUT = PROJECT.parent / "output" / "6_trees_plants_fish" / "small_trees"
MOD_NAME = "[sempire] Small Trees (proper SLD) - from 22781_Anne_HK - Selected Small Trees with Grid Shadow"
DESCRIPTION = (
    "Every tree drawn small, standing on its own darkened tile, so woodlines, gaps and single "
    "trees are easy to see and to click; felled trees tidied up, no stumps. The original mod "
    "\"Anne_HK - Selected Small Trees with Grid Shadow\" (22781, by Anne HK), rebuilt from the "
    "game's own graphics (2026-12-02), standard and UHD.\n\n"
    "What is different from the original:\n"
    "- True colours: every tree is the game's own current picture, shrunk to the original's "
    "size and put at the same place. The original's SMX files showed them in palette "
    "colours.\n"
    "- Scenario trees D and J are small too: the original's files for them had a space in "
    "the name and were never loaded.\n"
    "- Unchanged: which tree stands in for each kind, the dark tiles and their shades, the "
    "retouched felled trees, the empty stumps and the thumbnail are Anne HK's.\n\n"
    "Turn off the original (22781) when using this one: both replace the same files. Like the "
    "original, it also does what \"No Stumps\" and \"Clickable Felled Trees\" do, so those "
    "can be turned off too.\n\n"
    "Original by Anne HK - all of Anne HK's mods: search anne_hk. Graphics only.")

SIZES = ("x1", "x2")
TILE = {"x1": 0.5, "x2": 1}     # her tile: one tile, in TileShadow's x2 tiles
SHADOW = 1 / 3                  # her trees' own shadows: this much of the game's darkness
LEAST_LIKE = 0.6                # a game frame shrunk to her tree's size must cover this much of it...
MOST_OFF = 40                   # ...with colours at most this far off on average, or the frame is hers
SAME_SHAPE = 0.15               # only game frames this close to her tree's width : height are tried

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes per file (None: one a core, up to the usual limit)
FINDERS = 48            # processes matching her frames, and preparing the files
# -------------------------------------------------------------------------

GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"


def collect():
    """Copy the game's trees, Anne's files (under their right names) and her info.json."""
    for folder in ("org", "old/mod"):
        (INPUT / folder).mkdir(parents=True, exist_ok=True)
    copied = 0
    for size in SIZES:
        for path in GAME.glob(f"n_tree_*_{size}.sld"):
            shutil.copy2(path, INPUT / "org" / path.name)
            copied += 1
    for path in (OLD_MOD / GRAPHICS).iterdir():
        name = path.stem.strip() + path.suffix          # "n_tree_scenario_d_x2 .smx"
        shutil.copy2(path, INPUT / "old" / name)
        copied += 1
    for extra in ("info.json", "thumbnail.jpg"):
        shutil.copy2(OLD_MOD / extra, INPUT / "old" / "mod" / extra)
    print(f"{copied} files copied into {INPUT}")


def trees(size):
    """Her files at one size: the trees (felled ones included), without the stumps."""
    return sorted(p.stem for p in (INPUT / "old").glob(f"n_tree_*_{size}.smx") if "stump" not in p.stem)


def stumps(size):
    """Her stumps at one size: empty frames, as many as the game's stumps have."""
    return sorted(p.name for p in (INPUT / "old").glob(f"n_tree_stump_*_{size}.smx"))


def cut(frame):
    """(RGBA picture cut to what is drawn, its top left corner from the anchor), or None."""
    ys, xs = np.nonzero(frame.alpha)
    if not len(xs):
        return None
    box = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    return (np.dstack([frame.rgb[box], frame.alpha[box].astype(np.uint8) * 255]),
            (int(xs.min() - frame.anchor_x), int(ys.min() - frame.anchor_y)))


# ---------------------------------------------------------------- finding her sources

_candidates = []


def _load_candidates(size):
    """Every frame of every game tree at one size (stumps left out), cut to what is drawn."""
    global _candidates
    _candidates = []
    for path in sorted((INPUT / "org").glob(f"n_tree_*_{size}.sld")):
        if "stump" in path.stem:
            continue
        for index, frame in enumerate(sld.read_sprite_frames(path)):
            found = cut(frame)
            if found is not None:
                _candidates.append((path.stem, index, found[0]))


def _source_of(job):
    """(her file, frame, the best game frame for it: kind, frame, scale, likeness, colours)."""
    name, index, picture = job
    height, width = picture.shape[:2]
    hers = picture[..., 3] > 0
    colours = picture[..., :3].astype(np.int16)
    best = None
    for kind, frame, candidate in _candidates:
        c_height, c_width = candidate.shape[:2]
        if abs((c_width / c_height) / (width / height) - 1) > SAME_SHAPE:
            continue
        shrunk = np.asarray(Image.fromarray(candidate, "RGBA").resize((width, height), Image.BOX))
        drawn = shrunk[..., 3] >= 128
        both = drawn & hers
        likeness = both.sum() / max(1, (drawn | hers).sum())
        if likeness < LEAST_LIKE:
            continue
        off = float(np.abs(shrunk[..., :3].astype(np.int16)[both] - colours[both]).mean())
        score = likeness - off / 200
        if best is None or score > best[0]:
            best = (score, kind, frame, (height / c_height + width / c_width) / 2, likeness, off)
    if best is None or best[5] > MOST_OFF:
        return name, index, None
    _score, kind, frame, scale, likeness, off = best
    return name, index, {"kind": kind, "frame": frame, "scale": round(float(scale), 4),
                         "likeness": round(float(likeness), 3), "off": round(off, 1)}


def find_sources(size):
    """{her file at one size: [per frame: {"kind", "frame", "scale", ...} or None (hers)]}."""
    jobs = []
    for name in trees(size):
        for index, frame in enumerate(sld.read_sprite_frames(INPUT / "old" / f"{name}.smx")):
            found = cut(frame)
            jobs.append((name, index, None if found is None else found[0]))
    found = {name: [None] * sum(1 for j in jobs if j[0] == name) for name in trees(size)}
    with ProcessPoolExecutor(FINDERS, initializer=_load_candidates, initargs=(size,)) as pool:
        for name, index, source in pool.map(_source_of, [j for j in jobs if j[2] is not None],
                                            chunksize=4):
            found[name][index] = source
    return found


def from_x2(found):
    """x1 frames that matched nothing take what their x2 frame was made from (the same game
    frame at x1, at the same scale). Returns how many did."""
    borrowed = 0
    for name, sources in found.items():
        if not name.endswith("_x1"):
            continue
        large = found.get(name[:-3] + "_x2", [])
        for index, source in enumerate(sources):
            if source is None and index < len(large) and large[index] is not None:
                sources[index] = dict(large[index], kind=large[index]["kind"][:-3] + "_x1",
                                      from_x2=True)
                borrowed += 1
    return borrowed


# ---------------------------------------------------------------- building

def centre(frame):
    """Middle of what the frame draws, from its anchor (x, y) - a mandala or converter frame."""
    if hasattr(frame, "alpha"):
        drawn, anchor = frame.alpha, (frame.anchor_x, frame.anchor_y)
    else:
        drawn = ((frame.mask == MASK_NORMAL) | (frame.mask == MASK_PLAYER)).all(axis=2)
        anchor = frame.anchor
    ys, xs = np.nonzero(drawn)
    return xs.mean() - anchor[0], ys.mean() - anchor[1]


def tile_darkness(frames):
    """Her tile's darkness: the shadow most of her ground shows (26 mostly; 18-20 under bamboo
    and reeds, 33-38 under the snowy trees, the mangrove and the felled trees)."""
    values = np.concatenate([f.shadow[(f.shadow > 0) & ~f.alpha] for f in frames
                             if f.shadow is not None])
    found, counts = np.unique(values, return_counts=True)
    return int(found[np.argmax(counts)])


def prepare(job):
    """One file of hers at one size: the game's frames she chose, lined up as picked/<name>.sld
    (her own frames where she retouched), and the operations for every frame."""
    name, size, sources, output = job
    hers = sld.read_sprite_frames(INPUT / "old" / f"{name}.smx")
    darkness = tile_darkness(hers)
    stored, frames, kinds = {}, [], set()
    for her, source in zip(hers, sources):
        if source is None:
            frames.append(her)
            continue
        kind = source["kind"]
        kinds.add(kind)
        if kind not in stored:
            stored[kind] = sld.read_stored(INPUT / "org" / f"{kind}.sld")
        frames.append(stored[kind][source["frame"]])
    picked = output / "picked" / f"{name}.sld"
    sld.write_frames(picked, frames, overwrite=OVERWRITE)
    # where each shrunk tree has to go to stand where hers does: worked out on the
    # frames as the pipeline will read them from that file
    operations = []
    for her, source, frame in zip(hers, sources, sld.slx_frames(picked)):
        if source is None:
            operations.append(())
            continue
        (her_x, her_y), (x, y) = centre(her), centre(Scale(source["scale"])(frame))
        operations.append((Scale(source["scale"]), ShadowStrength(SHADOW),
                           Moved(int(round(her_x - x)), int(round(her_y - y))),
                           TileShadow(TILE[size], darkness, over=True)))
    return name, picked, tuple(operations), sorted(kinds), darkness


def build(found, output=OUTPUT):
    for size in SIZES:
        jobs = [(name, size, found[name], output) for name in trees(size)]
        with ProcessPoolExecutor(min(FINDERS, len(jobs))) as pool:
            prepared = list(pool.map(prepare, jobs))
        for name, picked, operations, kinds, darkness in prepared:
            own = sum(1 for o in operations if not o)
            print(f"{name}: {len(operations)} frames from {', '.join(kinds) or '-'}"
                  + (f", {own} of hers" if own else "") + f"; tile {darkness}")
            run(picked, output, [EachFrame(operations)], to_sld=True, overwrite=OVERWRITE,
                png=PNG, log=None, workers=WORKERS, name=name)


def make_mod(output=OUTPUT):
    """Copy the results, with an info.json and Anne's thumbnail, into OUTPUT/mod/<MOD_NAME>."""
    mod = output / "mod" / MOD_NAME
    graphics = mod / GRAPHICS
    if graphics.exists():
        shutil.rmtree(graphics)
    graphics.mkdir(parents=True)
    for size in SIZES:
        for name in trees(size):
            shutil.copy2(output / f"{name}.sld", graphics / f"{name}.sld")
        for name in stumps(size):           # her own files: empty, and known to work in the game
            shutil.copy2(INPUT / "old" / name, graphics / name)
    shutil.copy2(INPUT / "old" / "mod" / "thumbnail.jpg", mod / "thumbnail.jpg")
    modinfo.write(mod / "info.json", {
        "Author": "Anne HK; rebuilt by [sempire]",
        "CacheStatus": 0,
        "Description": DESCRIPTION,
        "Title": MOD_NAME})
    print(f"mod: {mod} ({len(list(graphics.iterdir()))} files)")


# ---------------------------------------------------------------- check and pictures

def on_canvas(frame, half=400):
    """alpha and shadow of a converter frame on a canvas with the anchor in the middle."""
    alpha = np.zeros((2 * half, 2 * half), bool)
    shadow = np.zeros((2 * half, 2 * half), np.int16)
    height, width = frame.alpha.shape
    top, left = half - frame.anchor_y, half - frame.anchor_x
    alpha[top:top + height, left:left + width] = frame.alpha
    if frame.shadow is not None:
        shadow[top:top + height, left:left + width] = frame.shadow
    return alpha, shadow


def check_one(job):
    """One file: how alike her frames and the new ones are (where they draw, their shadows)."""
    name, output = job
    hers = sld.read_sprite_frames(INPUT / "old" / f"{name}.smx")
    new = sld.read_sprite_frames(output / f"{name}.sld")
    likeness, shadow_off = [], []
    for h, n in zip(hers, new):
        h_alpha, h_shadow = on_canvas(h)
        n_alpha, n_shadow = on_canvas(n)
        if h_alpha.any() or n_alpha.any():
            likeness.append((h_alpha & n_alpha).sum() / max(1, (h_alpha | n_alpha).sum()))
        ground = (h_shadow > 0) & ~n_alpha & ~h_alpha
        if ground.any():
            shadow_off.append(float(np.median(np.abs(n_shadow[ground] - h_shadow[ground]))))
    return (f"{name:34} {len(new):3} frames (hers {len(hers)}); trees alike (overlap of what "
            f"they draw): lowest {min(likeness):.2f}, median {np.median(likeness):.2f}; shadow "
            f"off from hers by a median of {np.median(shadow_off):.0f} (worst frame "
            f"{max(shadow_off):.0f})")


def check(output=OUTPUT):
    jobs = [(name, output) for size in SIZES for name in trees(size)]
    with ProcessPoolExecutor(min(FINDERS, len(jobs))) as pool:
        lines = list(pool.map(check_one, jobs))
    text = "\n".join(lines)
    (output / "check.txt").write_text(text + "\n", encoding="utf-8")
    print(text)


def pictures(output=OUTPUT):
    """compare_<n>.png: six frames of every tree, hers | the new | the game's own of that name."""
    import old_mods_review as review
    names = trees("x2")
    for sheet, start in enumerate(range(0, len(names), 7)):
        bands = []
        for name in names[start:start + 7]:
            game = INPUT / "org" / f"{name}.sld"
            rows = [("Anne's mod", INPUT / "old" / f"{name}.smx"), ("new", output / f"{name}.sld"),
                    ("game", game if game.is_file() else None)]
            count = sld.frame_count(output / f"{name}.sld")
            columns = [(f"frame {i + 1}", [[(path, i)] if path else None for _, path in rows])
                       for i in review.spread(count, 6)]
            bands.append(review.band(name.replace("_x2", ""), [label for label, _ in rows], columns,
                                     review.GRASS, 0.5))
        print(review.stack(bands, output / f"compare_{sheet + 1}.png"))


def main():
    started = time.perf_counter()
    found = {}
    for size in SIZES:
        found.update(find_sources(size))
    borrowed = from_x2(found)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "recipe.json").write_text(json.dumps(found, indent=1), encoding="utf-8")
    hers = sum(1 for sources in found.values() for s in sources if s is None)
    print(f"sources found for {sum(len(s) for s in found.values()) - hers} frames ({borrowed} x1 "
          f"frames from what was found at x2), {hers} are hers ({time.perf_counter() - started:.0f} s)")
    build(found)
    make_mod()
    check()
    pictures()
    print(f"done in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["collect"]:
        collect()
    elif arguments == ["pictures"]:
        check()
        pictures()
    elif arguments == ["mod"]:
        make_mod()
    elif not arguments:
        main()
    else:
        raise SystemExit(f"unknown: {' '.join(arguments)} (collect, pictures, mod, or nothing)")
