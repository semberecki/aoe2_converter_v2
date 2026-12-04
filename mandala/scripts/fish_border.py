r"""Anne HK's Bold Fish Border on the game's own fish.

Her mod (72359, "Anne_HK - Bold Fish Border", last updated 2026-03) draws a
thick ring around every fish's tiles - light blue, gold around the whale,
which also gets a heap of treasure in the middle - so that fish stand out on
the water. She drew it into SMX files, so every fish of hers is in palette
colours: her under-water files hold exactly the game's pixels, only coarser in
colour (the blue marlin turns grey), and her surface files are the game's
frames plus the ring. Two of her surface files lie elsewhere than the game's:
the perch 55 pixels lower (x2) - the game's perch shoal swims about 57 pixels
below its anchor while its jumps come up at the anchor, so she moved jumps and
ring down onto the shoal - and the whale 2 pixels higher.

This script lays her ring onto the game's own SLD files instead
(mandala.find_overlay): a pixel belongs to the ring when it stands out from
the game's frame in at least half of her frames, which leaves out the fish
wherever they swim. Where her frames lie elsewhere, the game's surface file is
first moved there (sld.move: only the anchors change, every block stays as it
is), so the new files keep her layout. The fish swim over the ring, as in all
her frames. Only the surface files go into the mod: the game's under-water
files are used as they are.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\fish_border.py            both sizes, the mod, check, pictures
    .venv\Scripts\python.exe scripts\fish_border.py collect    copy the inputs first
    .venv\Scripts\python.exe scripts\fish_border.py pictures   the check and pictures again

`collect` copies into INPUT:

    org/        the game's fish SLD files, x1 and x2, surface and under water
    old/        the files of Anne's mod, as input_data holds it
    old/mod/    its info.json and thumbnail.jpg

A run writes into OUTPUT, at both sizes: moved/<fish>.sld (the game's file
moved to where hers lies, where it does), <fish>.sld with the ring (and its
frames as SLX projects), OUTPUT/mod/<MOD_NAME> (a folder that goes as it is
into the game's mods\local), check.txt (how the new files differ from Anne's
and from the game's) and compare_<n>.png: her fish | the new | the game's.
"""
import json
import shutil
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import find_overlay, run, sld                 # noqa: E402
from mandala import modinfo  # noqa: E402
from mandala.label import _grown, _solid, _window         # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
OLD_MOD = PROJECT.parent / "input_data" / "6_trees_plants_fish" / "old_visual_mods" / \
    "72359_Anne_HK - Bold Fish Border"
INPUT = PROJECT.parent / "input_data" / "6_trees_plants_fish" / "fish_border"
OUTPUT = PROJECT.parent / "output" / "6_trees_plants_fish" / "fish_border"
MOD_NAME = "[sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - Bold Fish Border"
DESCRIPTION = (
    "A bold ring around every fish, so fish, shore fish and whales stand out on the water: "
    "light blue, and gold with a heap of treasure around the whale. The original mod "
    "\"Anne_HK - Bold Fish Border\" (72359, by Anne HK), rebuilt from the game's own graphics "
    "(2026-12-02), standard and UHD.\n\n"
    "What is different from the original:\n"
    "- True colours: the fish are the game's own. The original's SMX files showed them in "
    "palette colours (the blue marlin came out grey, the red snapper orange).\n"
    "- Only the surface layer is replaced: the fish under water are the game's own files.\n"
    "- Unchanged: the rings, where they sit (the perch's on its shoal, with its jumps, as in "
    "the original) and the thumbnail are Anne HK's.\n\n"
    "Turn off the original (72359) when using this one: both replace the same files.\n\n"
    "Original by Anne HK - all of Anne HK's mods: search anne_hk. Graphics only.")

SIZES = ("x1", "x2")
LEAST = 30              # frames with fewer fish pixels do not count when lining hers up
NEAR = 4                # check.txt: game pixels this close to the ring may change...
CHANGED = 40            # ...and are counted when they do by more than this

PNG = True              # pictures of the SLX projects: PNG, or BMP with False
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes per file (None: one a core, up to the usual limit)
FINDERS = 16            # processes looking for the rings, one file each
# -------------------------------------------------------------------------

GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"


def collect():
    """Copy the game's fish, Anne's files and her info.json and thumbnail into INPUT."""
    for folder in ("org", "old/mod"):
        (INPUT / folder).mkdir(parents=True, exist_ok=True)
    copied = 0
    for size in SIZES:
        for path in GAME.glob(f"a_fish_*_{size}.sld"):
            shutil.copy2(path, INPUT / "org" / path.name)
            copied += 1
    for path in (OLD_MOD / GRAPHICS).iterdir():
        shutil.copy2(path, INPUT / "old" / path.name)
        copied += 1
    for extra in ("info.json", "thumbnail.jpg"):
        shutil.copy2(OLD_MOD / extra, INPUT / "old" / "mod" / extra)
    print(f"{copied} files copied into {INPUT}")


def surfaces(size):
    """The names of the game's surface files at one size (the fish that get a ring)."""
    return sorted(p.stem for p in (INPUT / "org").glob(f"a_fish_*_{size}.sld")
                  if "underwater" not in p.stem)


def anne(name):
    """Anne's file for the sprite ``name``."""
    for ending in (".smx", ".sld"):
        if (INPUT / "old" / f"{name}{ending}").is_file():
            return INPUT / "old" / f"{name}{ending}"
    raise FileNotFoundError(f"Anne's mod has no {name}")


def offset_of(games, olds, ring):
    """How far her fish lie from the game's: (dx, dy, frames that agree, frames looked at).

    Her frames without the ring are matched against the game's (where their
    pixels are, not their colours: the cross-correlation of the two), frame by
    frame; the shift most frames agree on is hers.
    """
    left = max(f.anchor[0] for f in games + olds)
    top = max(f.anchor[1] for f in games + olds)
    width = left + max(f.width - f.anchor[0] for f in games + olds)
    height = top + max(f.height - f.anchor[1] for f in games + olds)
    label = ring.label
    ring_here = np.zeros((height, width), bool)
    y, x = top + label.offset[1], left + label.offset[0]
    ring_here[y:y + label.take.shape[0], x:x + label.take.shape[1]] = label.take
    votes = Counter()
    for game, old in zip(games, olds):
        game_solid = _solid(_window(game, left, top, width, height)[1])
        fish = _solid(_window(old, left, top, width, height)[1]) & ~ring_here
        if game_solid.sum() < LEAST or fish.sum() < LEAST:
            continue
        found = np.fft.irfft2(np.fft.rfft2(game_solid) * np.conj(np.fft.rfft2(fish)),
                              s=game_solid.shape)
        dy, dx = np.unravel_index(int(np.argmax(found)), found.shape)
        votes[(int((dx + width // 2) % width - width // 2),
               int((dy + height // 2) % height - height // 2))] += 1
    if not votes:
        return 0, 0, 0, 0
    (dx, dy), agree = votes.most_common(1)[0]
    return dx, dy, agree, sum(votes.values())


def ring_of(name, output=OUTPUT):
    """(name, the game's file laid where hers lies, the Overlay of her ring on it, a line
    on how it was found).

    Her frames lie where the game's do, or ``offset_of`` tells how far off; the
    game's file is then moved by as much (into OUTPUT/moved), so that her ring
    keeps its place and the fish are told apart from it.
    """
    source = INPUT / "org" / f"{name}.sld"
    games, olds = sld.slx_frames(source), sld.slx_frames(anne(name))
    dx, dy, agree, looked = offset_of(games, olds, find_overlay(games, olds))
    moved = output / "moved" / f"{name}.sld"
    if (dx, dy) != (0, 0):
        source = sld.move(source, moved, right=-dx, down=-dy, overwrite=OVERWRITE).path
        games = sld.slx_frames(source)
    elif moved.is_file():
        moved.unlink()                      # left by an earlier run: game_source would take it
    overlay = find_overlay(games, olds)
    line = (f"{name}: hers lies {(-dx, -dy)} from the game's ({agree} of {looked} frames agree); "
            f"ring of {overlay.label.pixels} pixels at {overlay.label.offset}, {len(games)} frames")
    return name, source, overlay, line


def build(size, output=OUTPUT):
    with ProcessPoolExecutor(FINDERS) as pool:
        found = list(pool.map(ring_of, surfaces(size)))
    for name, source, overlay, line in found:
        print(line)
        result = run(source, output, [overlay], to_sld=True, overwrite=OVERWRITE, png=PNG,
                     log=None, workers=WORKERS, name=name)
        print(f"  -> {result.sld}")


def make_mod(output=OUTPUT):
    """Copy the results, with an info.json and Anne's thumbnail, into OUTPUT/mod/<MOD_NAME>."""
    mod = output / "mod" / MOD_NAME
    graphics = mod / GRAPHICS
    if graphics.exists():
        shutil.rmtree(graphics)
    graphics.mkdir(parents=True)
    for size in SIZES:
        for name in surfaces(size):
            shutil.copy2(output / f"{name}.sld", graphics / f"{name}.sld")
    shutil.copy2(INPUT / "old" / "mod" / "thumbnail.jpg", mod / "thumbnail.jpg")
    modinfo.write(mod / "info.json", {
        "Author": "Anne HK; rebuilt by [sempire]",
        "CacheStatus": 0,
        "Description": DESCRIPTION,
        "Title": MOD_NAME})
    print(f"mod: {mod} ({len(list(graphics.iterdir()))} files)")


def check_one(job):
    """One file: how the new frames differ from Anne's and from the game's (moved where hers
    lie, if they do): its pixels may change only next to the ring, where the SLD packs
    them anew in blocks of 4 x 4. Hers should now lie (0, 0) off."""
    name, output = job
    new = sld.slx_frames(output / f"{name}.sld")
    game = sld.slx_frames(game_source(name, output))
    hers = sld.slx_frames(anne(name))
    dx, dy, _agree, _looked = offset_of(game, hers, find_overlay(game, hers))
    every = new + game + hers
    left = max(f.anchor[0] for f in every)
    top = max(f.anchor[1] for f in every)
    width = left + max(f.width - f.anchor[0] for f in every)
    height = top + max(f.height - f.anchor[1] for f in every)
    only_new = only_hers = covered = far = near_changed = near = 0
    for n, g, h in zip(new, game, hers):
        n_image, n_kinds = _window(n, left, top, width, height)
        g_image, g_kinds = _window(g, left, top, width, height)
        n_solid, g_solid = _solid(n_kinds), _solid(g_kinds)
        h_solid = _solid(_window(h, left, top, width, height)[1])
        only_new = max(only_new, int((n_solid & ~h_solid).sum()))
        only_hers = max(only_hers, int((h_solid & ~n_solid).sum()))
        covered = max(covered, int((g_solid & ~n_solid).sum()))
        kept = g_solid & n_solid
        close = _grown(n_solid & ~g_solid, NEAR) & kept
        off = np.abs(n_image - g_image).max(axis=2)
        far = max(far, int(off[kept & ~close].max()) if (kept & ~close).any() else 0)
        near_changed += int((close & (off > CHANGED)).sum())
        near += int(close.sum())
    return (f"{name:22} {len(new):3} frames, hers {(dx, dy)} off the new. Only in the new: "
            f"{only_new:4}, only in hers: {only_hers:4} (in a frame, at most). Game pixels: "
            f"{covered} lost, away from the ring changed by {far}, next to it {near_changed} "
            f"of {near} changed by more than {CHANGED}")


def game_source(name, output=OUTPUT):
    """The game's file the new one was made from: moved where hers lies, or as it is."""
    moved = output / "moved" / f"{name}.sld"
    return moved if moved.is_file() else INPUT / "org" / f"{name}.sld"


def check(output=OUTPUT):
    jobs = [(name, output) for size in SIZES for name in surfaces(size)]
    with ProcessPoolExecutor(FINDERS) as pool:
        lines = list(pool.map(check_one, jobs))
    text = "\n".join(lines)
    (output / "check.txt").write_text(text + "\n", encoding="utf-8")
    print(text)


def pictures(output=OUTPUT):
    """compare_<n>.png: per fish, five frames of hers, of the new files and of the game's."""
    import old_mods_review as review
    names = [name[:-3] for name in surfaces("x2")]
    for sheet, start in enumerate(range(0, len(names), 5)):
        bands = []
        for kind in names[start:start + 5]:
            under, over = f"{kind}_underwater_x2", f"{kind}_x2"
            count = sld.frame_count(INPUT / "org" / f"{over}.sld")
            rows = [[anne(under), anne(over)],
                    [INPUT / "org" / f"{under}.sld", output / f"{over}.sld"],
                    [INPUT / "org" / f"{under}.sld", INPUT / "org" / f"{over}.sld"]]
            columns = [(f"frame {i + 1}", [[(path, i) for path in row] for row in rows])
                       for i in review.spread(count, 5)]
            bands.append(review.band(kind.replace("a_fish_", "fish: "),
                                     ["Anne's mod", "new", "game"], columns, review.WATER, 1))
        print(review.stack(bands, output / f"compare_{sheet + 1}.png"))


def main():
    started = time.perf_counter()
    for size in SIZES:
        build(size)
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
