r"""The Mameluke's thrown scimitar as a laser, to go with Laser Beam Arrows: a preview.

The game's p_throwing_scimitar (and its _shadow file) has 32 directions of 10
frames, a scimitar turning in the air. The laser mod's arrows are 32
directions of 11 frames, a beam that rises and falls. Two shapes are drawn
here, each in the mod's two colours (blue of p_arrow, gold of p_arrow_fire):

* "beam": the mod's own arrow laser in level flight (its frame LEVEL), the
  same picture in all 10 frames: a straight beam that does not turn;
* "blade": the game's scimitar, frame for frame, drawn as a laser: a bright
  core, the colour at the edge and a darker rim GLOW pixels around it. It
  keeps turning, and keeps the game's shadow.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\laser_scimitar.py          the preview pictures
    .venv\Scripts\python.exe scripts\laser_scimitar.py build    the mod

The pictures go to OUTPUT. The game's scimitar files are in
official_mods_review's GAME folder (copied from the game by hand).

`build` writes MOD / NAME: Laser Beam Arrows v3 as laser_arrows_v3.py built
it, with the scimitar as the blade of CHOSEN (the user's pick, 2026-12-05:
"Gold blade") in x1 and x2. The game's p_throwing_scimitar_shadow files stay
as they are: the blade has the scimitar's shape. A check picture goes next
to the mod.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import sld  # noqa: E402
from mandala import modinfo  # noqa: E402
import official_mods_review as review  # noqa: E402
import laser_arrows_v3 as v3  # noqa: E402

# ---------------------------------------------------------------- settings
OUTPUT = PROJECT.parent / "output" / "19_laser_arrows" / "scimitar_preview"
LASERS = v3.OUTPUT / v3.NAME / v3.GRAPHICS      # the laser mod as built
SCIMITAR = "p_throwing_scimitar"
LEVEL = 5               # the arrow laser's frame of level flight (of 0..10)
FRAMES = 10             # frames per direction of the scimitar
# colours of the blade: (core, edge, rim), taken from the mod's lasers
COLOURS = {"blue": ((231, 247, 247), (33, 121, 247), (16, 70, 170)),
           "gold": ((247, 247, 231), (247, 203, 0), (190, 110, 0))}
# which of the mod's files gives the beam of a colour
BEAMS = {"blue": "p_arrow", "gold": "p_arrow_fire"}
GLOW = {"x2": 1, "x1": 0}   # pixels of rim drawn around the scimitar's shape
MOD = v3.OUTPUT
NAME = "[sempire] Laser Beam Arrows v4"
DESCRIPTION = ("Laser beam arrows from the February 2021 event, on the official SLD files, with "
               "the Blackwood Archer and the War Chariot (v3). v4 (2026-12-05): the Mameluke "
               "throws a golden laser scimitar.")
CHOSEN = "gold"         # the colour of the blade in the mod
OVERWRITE = True
PREVIEW_SCALE = 4      # the flying picture: pixels drawn this many times as large
STEP = 9                # ... and pixels flown per frame (x2 pixels)
# -------------------------------------------------------------------------

Frame = None            # the frame class of mandala.sld, set on first read


def read(path):
    global Frame
    frames = sld.read_sprite_frames(path)
    Frame = type(frames[0])
    return frames


def grown(mask, pixels):
    """The mask with ``pixels`` more around it (4 neighbours each time)."""
    for _ in range(pixels):
        m = mask.copy()
        m[1:] |= mask[:-1]
        m[:-1] |= mask[1:]
        m[:, 1:] |= mask[:, :-1]
        m[:, :-1] |= mask[:, 1:]
        mask = m
    return mask


def inner(mask):
    """The pixels of the mask whose 4 neighbours are all in it."""
    m = mask.copy()
    m[1:] &= mask[:-1]
    m[:-1] &= mask[1:]
    m[:, 1:] &= mask[:, :-1]
    m[:, :-1] &= mask[:, 1:]
    m[0] = m[-1] = False
    m[:, 0] = m[:, -1] = False
    return m


def blade(frame, colour, glow):
    """The scimitar of a frame as a laser of that colour; the shadow stays."""
    core, edge, rim = COLOURS[colour]
    shape = frame.alpha
    drawn = grown(shape, glow)
    rgb = np.zeros_like(frame.rgb)
    rgb[drawn] = rim
    rgb[shape] = edge
    rgb[inner(shape)] = core
    shadow = None
    if frame.shadow is not None:
        shadow = frame.shadow.copy()
        shadow[drawn] = 0
    return Frame(frame.anchor_x, frame.anchor_y, rgb, drawn, shadow=shadow)


def blades(colour, size):
    return [blade(f, colour, GLOW[size]) for f in read(review.GAME / f"{SCIMITAR}_{size}.sld")]


def beams(colour, size):
    """The arrow laser's level frame of each direction, FRAMES times."""
    frames = read(LASERS / f"{BEAMS[colour]}_{size}.sld")
    per = len(frames) // review.DIRECTIONS
    return [frames[d * per + LEVEL] for d in range(review.DIRECTIONS) for _ in range(FRAMES)]


def variants(size):
    """{label: frames} of everything the preview shows, the game's scimitar first."""
    found = {"the game's scimitar": read(review.GAME / f"{SCIMITAR}_{size}.sld")}
    for colour in COLOURS:
        found[f"blade, {colour}"] = blades(colour, size)
    for colour in COLOURS:
        found[f"beam, {colour}"] = beams(colour, size)
    found["arrow laser of the mod\n(for size)"] = beams("blue", size)
    return found


def sheet(size):
    """Every variant: 8 directions at one frame, then all frames of three directions."""
    found = variants(size)
    names = {}
    for label, frames in found.items():         # review.band reads frames by path: give it keys
        key = Path(f"{size}/{label}")
        names[label] = key
        review.frames_of.cache_clear()
    cuts = {names[label]: [review.Cut(f) for f in frames] for label, frames in found.items()}
    original = review.frames_of
    review.frames_of = lambda path: cuts[path]
    try:
        rows = [(label, names[label]) for label in found]
        first = rows[0][1]
        bands = [review.band(f"{size}: 8 of the 32 directions, frame 1", rows, review.directions(first, 0))]
        for d in (0, 4, 12):
            bands.append(review.band(f"{size}: direction {d + 1}, the 10 frames", rows, review.flight(first, d)))
    finally:
        review.frames_of = original
    return review.stack(bands, OUTPUT / f"scimitar_laser_{size}.png")


def flying(size="x2", directions=(0, 4, 12, 20), loops=3):
    """An animation: each variant thrown across the grass in a few directions."""
    found = variants(size)
    found.popitem()                             # not the arrow laser
    labels = list(found)
    steps = FRAMES * loops
    cell_w, cell_h = 330, 210
    width, height = cell_w * len(directions), cell_h * len(labels)
    pictures = []
    for step in range(steps):
        canvas = np.broadcast_to(np.array(review.GRASS, np.float32), (height, width, 3)).copy()
        for r, label in enumerate(labels):
            for c, d in enumerate(directions):
                angle = d * 2 * np.pi / review.DIRECTIONS
                way = np.array([np.cos(angle), np.sin(angle) / 2])      # on the screen
                at = way * STEP * (step - (steps - 1) / 2)
                x = int(round(c * cell_w + cell_w / 2 + at[0]))
                y = int(round(r * cell_h + cell_h / 2 + at[1]))
                review.draw(canvas, [review.Cut(found[label][d * FRAMES + step % FRAMES])], x, y)
        picture = Image.fromarray(canvas.clip(0, 255).astype(np.uint8))
        pictures.append(picture.resize((width * PREVIEW_SCALE // 2, height * PREVIEW_SCALE // 2), Image.NEAREST))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / "scimitar_laser_flying.gif"
    pictures[0].save(path, save_all=True, append_images=pictures[1:], duration=70, loop=0)
    (OUTPUT / "scimitar_laser_flying_rows.txt").write_text(
        "Rows of scimitar_laser_flying.gif, top to bottom:\n" + "\n".join(labels) + "\n", encoding="utf-8")
    return path


def build():
    folder = MOD / NAME
    if folder.exists() and OVERWRITE:
        shutil.rmtree(folder)
    shutil.copytree(v3.OUTPUT / v3.NAME, folder)
    for size in ("x1", "x2"):
        target = folder / v3.GRAPHICS / f"{SCIMITAR}_{size}.sld"
        written = sld.write_frames(target, blades(CHOSEN, size), overwrite=OVERWRITE)
        print(f"{target.name}: {written.frames} frames, {written.blocks} blocks")
    info = json.loads((folder / "info.json").read_text(encoding="utf-8"))
    info.update({"Title": NAME, "Description": DESCRIPTION, "CacheStatus": 0})
    modinfo.write(folder / "info.json", info, compact=True)
    return folder


def check(folder):
    """The written files read back, next to the game's."""
    bands = []
    for size in ("x2", "x1"):
        rows = [("v4", folder / v3.GRAPHICS / f"{SCIMITAR}_{size}.sld"),
                ("game", review.GAME / f"{SCIMITAR}_{size}.sld")]
        bands.append(review.band(f"{SCIMITAR}_{size}, frame 1", rows, review.directions(rows[1][1], 0)))
        bands.append(review.band(f"{SCIMITAR}_{size}, direction 5", rows, review.flight(rows[1][1], 4)))
    return review.stack(bands, MOD / "check_v4.png")


def main(argv):
    if argv[:1] == ["build"]:
        folder = build()
        print(folder)
        print(check(folder))
        return
    for size in ("x2", "x1"):
        print(sheet(size))
    print(flying())


if __name__ == "__main__":
    main(sys.argv[1:])
