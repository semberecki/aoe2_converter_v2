r"""Three official event mods of 2021 next to what the game has today.

Three mods by Zetnus (the game's own team), in the event mods' folder
(input\mods_official\<event>\zetnus), as the game downloads them:

* 21548 Feb2021 - Laser Beam Arrows: 16 SMX files, arrows and spears (with
  their fire, shadow and decay files, x1 and x2) drawn as laser beams;
* 27921 Apr2021 - Age 1 DE Military Unit Creation SFX: one sound, as seven
  files readym_*.wem;
* 27925 Apr2021 - Age 3 DE Shipment Available Age Up SFX: age_up.wem.

This script draws, for every laser file, the mod's frames above the game's
current frames of the same file, and the projectiles the mod does not cover
(newer than 2021) next to its lasers. It also takes the Ogg Opus stream out
of each sound file, so that it can be listened to, and - where ffmpeg is
installed - prints its length and loudness.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\official_mods_review.py            pictures and sounds
    .venv\Scripts\python.exe scripts\official_mods_review.py collect    copy the game's files first

`collect` copies the game's arrow and spear SLD files into GAME. Pictures are
x2 (UHD) files on grass, shadows drawn as a darkening of the ground.
"""
import json
import shutil
import struct
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import sld  # noqa: E402

# ---------------------------------------------------------------- settings
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
EVENTS = PROJECT.parent / "input" / "mods_official"       # <event>/zetnus/<mod>: Zetnus's copies
GAME = PROJECT.parent / "input" / "game" / "19_laser_arrows"   # what `collect` copies
OUTPUT = PROJECT.parent / "output" / "19_laser_arrows" / "review"

COLLECT = ("p_arrow*.sld", "p_spear*.sld")
GRASS = (92, 122, 60)
SHADOW = 0.6            # how much a full shadow darkens the ground
GAP = 10                # pixels between cells
SCALE = 2               # the sprites are small: drawn twice as large, pixel for pixel
DIRECTIONS = 32         # every projectile file has 32 directions, one after another
HEADER = 44             # the narrowest column (before SCALE), so that its header fits
# -------------------------------------------------------------------------

LASER = "21548_Feb2021 - Laser Beam Arrows"
AGE1 = "27921_Apr2021 - Age 1 DE Military Unit Creation SFX"
AGE3 = "27925_Apr2021 - Age 3 DE Shipment Available Age Up SFX"
# where each lies among the event mods
MODS = {LASER: EVENTS / "2021_02_Feb2021_Comp-Stomp-Extravaganza" / "zetnus" / LASER,
        AGE1: EVENTS / "2021_05_Apr2021_Celebrating_the_Ages" / "zetnus" / AGE1,
        AGE3: EVENTS / "2021_05_Apr2021_Celebrating_the_Ages" / "zetnus" / AGE3}
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"
SOUNDS = Path("resources") / "_common" / "drs" / "sounds"


def mod_file(name):
    path = MODS[LASER] / GRAPHICS / f"{name}.smx"
    return path if path.is_file() else None


def game_file(name):
    path = GAME / f"{name}.sld"
    return path if path.is_file() else None


class Cut:
    """What of a frame is drawn: picture and shadow, cut to where it is drawn."""

    def __init__(self, f):
        drawn = f.alpha | (f.shadow > 0 if f.shadow is not None else False)
        ys, xs = np.nonzero(drawn)
        if not len(xs):
            ys, xs = np.array([0]), np.array([0])
        rows, columns = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)
        self.anchor_x, self.anchor_y = f.anchor_x - xs.min(), f.anchor_y - ys.min()
        self.rgb, self.alpha = f.rgb[rows, columns], f.alpha[rows, columns]
        self.shadow = None if f.shadow is None else f.shadow[rows, columns]


@lru_cache(maxsize=16)
def frames_of(path):
    return [Cut(f) for f in sld.read_sprite_frames(path)]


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
    for f in layers:
        h, w = f.alpha.shape
        left, top = x - f.anchor_x, y - f.anchor_y
        region = canvas[top:top + h, left:left + w]
        if f.shadow is not None:
            region *= (1 - f.shadow.astype(np.float32) / 255 * SHADOW)[..., np.newaxis]
        region[f.alpha] = f.rgb[f.alpha]


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:                               # Pillow before 10.1
        return ImageFont.load_default()


def band(title, rows, columns):
    """One block of the sheet: a title, then one line per row, one cell per column.

    ``rows`` is a list of (label, path); ``columns`` a list of (header, frame index).
    A frame is drawn with the anchor of its column and row; a row without a file
    stays empty. Cells of a column share the anchor's x, cells of a row the anchor's y.
    """
    layers = [[[frames_of(path)[i]] if path else [] for _, path in rows] for _, i in columns]
    boxes = [[extent(cell) for cell in column] for column in layers]
    nothing = (0, 0, 1, 1)
    lefts = [-min((b or nothing)[0] for b in column) for column in boxes]
    rights = [max((b or nothing)[2] for b in column) for column in boxes]
    rights = [max(r, HEADER - l) for l, r in zip(lefts, rights)]     # room for the header
    ups =[-min((boxes[c][r] or nothing)[1] for c in range(len(columns))) for r in range(len(rows))]
    downs = [max((boxes[c][r] or nothing)[3] for c in range(len(columns))) for r in range(len(rows))]
    width = sum(lefts) + sum(rights) + GAP * (len(columns) + 1)
    height = sum(ups) + sum(downs) + GAP * (len(rows) + 1)
    canvas = np.broadcast_to(np.array(GRASS, np.float32), (height, width, 3)).copy()
    y = GAP
    for r in range(len(rows)):
        x = GAP
        for c in range(len(columns)):
            if layers[c][r]:
                draw(canvas, layers[c][r], x + lefts[c], y + ups[r])
            x += lefts[c] + rights[c] + GAP
        y += ups[r] + downs[r] + GAP
    picture = Image.fromarray(canvas.clip(0, 255).astype(np.uint8))
    picture = picture.resize((width * SCALE, height * SCALE), Image.NEAREST)
    label_w, title_h, header_h = 230, 30, 22
    sheet = Image.new("RGB", (label_w + picture.width, title_h + header_h + picture.height), (24, 24, 24))
    sheet.paste(picture, (label_w, title_h + header_h))
    pen = ImageDraw.Draw(sheet)
    pen.text((6, 5), title, fill=(255, 255, 255), font=font(18))
    x = GAP
    for c, (header, _) in enumerate(columns):
        pen.text((label_w + x * SCALE, title_h + 3), header, fill=(200, 200, 200), font=font(13))
        x += lefts[c] + rights[c] + GAP
    y = GAP
    for r, (label, _) in enumerate(rows):
        middle = title_h + header_h + (y + ups[r]) * SCALE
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


def directions(path, frame, step=4):
    """Columns: every ``step``-th direction at one frame of its flight."""
    per = len(frames_of(path)) // DIRECTIONS
    return [(f"direction {d + 1}", d * per + frame) for d in range(0, DIRECTIONS, step)]


def flight(path, direction):
    """Columns: all frames of one direction."""
    per = len(frames_of(path)) // DIRECTIONS
    return [(f"frame {i + 1}", direction * per + i) for i in range(per)]


# ---------------------------------------------------------------- the pictures

KINDS = ["p_arrow", "p_arrow_fire", "p_arrow_shadow", "p_arrow_decay",
         "p_spear", "p_spear_fire", "p_spear_shadow", "p_spear_decay"]


def laser_sheet(number, kind):
    name = f"{kind}_x2"
    rows = [("Laser Beam Arrows", mod_file(name)), ("game today", game_file(name))]
    per = len(frames_of(rows[1][1])) // DIRECTIONS
    bands = [band(f"{kind} - 8 of the 32 directions, frame {per // 2 + 1} of {per}",
                  rows, directions(rows[1][1], per // 2)),
             band(f"{kind} - direction 5, every frame", rows, flight(rows[1][1], 4))]
    return stack(bands, OUTPUT / f"{number}_{kind}.png")


def not_covered():
    """The projectiles added to the game after 2021, which keep their arrows under the mod."""
    arrow_rows = [("laser, p_arrow (mod):\narchers, towers, castles", mod_file("p_arrow_x2")),
                  ("p_arrow_bwa (game):\nBlackwood Archer", game_file("p_arrow_bwa_x2")),
                  ("p_arrow_bwa_elite (game):\nElite Blackwood Archer", game_file("p_arrow_bwa_elite_x2")),
                  ("p_arrow (game)", game_file("p_arrow_x2"))]
    fire_rows = [("laser, p_arrow_fire (mod)", mod_file("p_arrow_fire_x2")),
                 ("p_arrow_bwa_fire (game)", game_file("p_arrow_bwa_fire_x2")),
                 ("p_arrow_bwa_elite_fire\n(game)", game_file("p_arrow_bwa_elite_fire_x2"))]
    spear_rows = [("laser, p_spear (mod):\nHearth Troop, Thirisadai...", mod_file("p_spear_x2")),
                  ("p_spear_small (game):\nWar Chariot", game_file("p_spear_small_x2")),
                  ("p_spear (game)", game_file("p_spear_x2"))]
    shadow_rows = [("laser, p_arrow_shadow (mod)", mod_file("p_arrow_shadow_x2")),
                   ("p_arrow_bwa_shadow (game)", game_file("p_arrow_bwa_shadow_x2")),
                   ("laser, p_spear_shadow (mod)", mod_file("p_spear_shadow_x2")),
                   ("p_spear_small_shadow\n(game)", game_file("p_spear_small_shadow_x2"))]
    bands = [band("Not in the mod: arrows of the Blackwood Archer (2026)", arrow_rows,
                  directions(arrow_rows[-1][1], 5)),
             band("... and their fire arrows", fire_rows, directions(fire_rows[-1][1], 5)),
             band("Not in the mod: the War Chariot's small spear", spear_rows,
                  directions(spear_rows[-1][1], 5)),
             band("... and their shadows", shadow_rows, directions(shadow_rows[1][1], 5))]
    return stack(bands, OUTPUT / "9_not_covered.png")


def collect():
    GAME.mkdir(parents=True, exist_ok=True)
    count = 0
    for pattern in COLLECT:
        for path in INSTALL.glob(pattern):
            shutil.copy2(path, GAME / path.name)
            count += 1
    print(f"copied {count} files to {GAME}")


# ---------------------------------------------------------------- the sounds

def wem_chunks(path):
    """The RIFF chunks of a .wem file: {name: (offset of the data, size)}."""
    data = path.read_bytes()
    assert data[:4] == b"RIFF" and data[8:12] == b"WAVE", path
    chunks, p = {}, 12
    while p + 8 <= len(data):
        name, size = data[p:p + 4].decode("latin-1"), struct.unpack_from("<I", data, p + 4)[0]
        chunks[name] = (p + 8, size)
        p += 8 + size + (size & 1)
    return data, chunks


def sounds():
    """Each different sound once, as .ogg (Ogg Opus); its facts in sounds.json."""
    folder = OUTPUT / "sounds"
    folder.mkdir(parents=True, exist_ok=True)
    seen, facts = {}, []
    for mod in (AGE1, AGE3):
        for path in sorted((MODS[mod] / SOUNDS).glob("*.wem")):
            data, chunks = wem_chunks(path)
            start, size = chunks["fmt "]
            tag, channels, rate = struct.unpack_from("<HHI", data, start)
            start, size = chunks["data"]
            body = data[start:start + size]
            fact = {"mod": mod, "file": path.name, "format": hex(tag), "channels": channels,
                    "rate": rate, "bytes": len(data)}
            if body in seen:
                fact["same as"] = seen[body]
            else:
                seen[body] = path.name
                if body[:4] == b"OggS":
                    target = folder / f"{path.stem}.ogg"
                    target.write_bytes(body)
                    fact.update(measure(target))
            facts.append(fact)
            print(fact)
    (folder / "sounds.json").write_text(json.dumps(facts, indent=1), encoding="utf-8")


def measure(path):
    """Length and loudness of a sound, by ffmpeg if it is installed."""
    if not shutil.which("ffmpeg"):
        return {}
    run = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True)
    found = {}
    for line in run.stderr.splitlines():
        line = line.strip()
        if line.startswith("Duration:"):
            found["duration"] = line.split(",")[0].split(": ")[1]
        for key in ("mean_volume", "max_volume"):
            if key + ":" in line:
                found[key] = line.split(key + ":")[1].strip()
    return found


def main(argv):
    if argv[:1] == ["collect"]:
        collect()
        return
    for number, kind in enumerate(KINDS, 1):
        print(laser_sheet(number, kind))
    print(not_covered())
    sounds()


if __name__ == "__main__":
    main(sys.argv[1:])
