"""Frames of one graphics file from every event mod that has it, and the game's.

One row per file found under input_data/9_event_mods/events (official, zetnus, ...)
and one for the game's own file (data/game), one column per frame. Every
frame is laid on its anchor, on grass, with its shadow as a darkening of the
ground and player colour in blue. The label of a row says where the file is
from and how many frames it has.

    sheet.py STEM [--event TEXT] [--frames 0,60,120 | --range 0:30:2 | --n 8]
                  [--fraction] [--scale 2] [--out NAME.png]

  STEM        file name without ending, any case: u_cav_knight_attackA_x2
  --event     only mods whose path contains TEXT (an event or mod name)
  --frames    these frame numbers; --range start:stop:step; default --n 8
              frames spread evenly over the shortest file
  --fraction  with --n: spread over each file's own length instead (use it
              when the files have different numbers of frames)
  --scale     enlarge, pixel for pixel
  --out       file name in data/sheets, may name a subfolder (default STEM.png)

Run on super, from new_mandala/mandala:
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/sheet.py u_sie_siege_ram_idleA_x2 --fraction
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))

import smxconv  # noqa: E402

MODS = ROOT / "input_data" / "9_event_mods" / "events"
GAME = HERE / "data" / "game"
GRASS = np.array((92, 122, 60), np.float32)
BLUE = np.array((0.25, 0.45, 1.0), np.float32)
SHADOW = 0.6
GAP = 8
LABEL = 14


def sources(stem: str, event: str) -> list:
    """(label, path) of every file called STEM, the game's last."""
    found = []
    for path in sorted(MODS.rglob("*")):
        if path.stem.lower() == stem and path.suffix.lower() in (".smx", ".sld"):
            rel = path.relative_to(MODS)
            if event and event.lower() not in str(rel).lower():
                continue
            found.append(("%s | %s | %s (%s)" % (rel.parts[0], rel.parts[1], rel.parts[2], path.suffix[1:]), path))
    for path in GAME.iterdir() if GAME.is_dir() else ():
        if path.name.lower() == stem + ".sld":
            found.append(("the game today", path))
    return found


def draw(frame, bounds, scale):
    x0, y0, x1, y1 = bounds
    h, w = y1 - y0, x1 - x0
    canvas = np.tile(GRASS, (h, w, 1))
    # the part of the frame that falls inside the sheet's cell
    fx0, fy0 = max(0, x0 + frame.anchor_x), max(0, y0 + frame.anchor_y)
    fx1, fy1 = min(frame.width, x1 + frame.anchor_x), min(frame.height, y1 + frame.anchor_y)
    if fx1 > fx0 and fy1 > fy0:
        src = (slice(fy0, fy1), slice(fx0, fx1))
        ox, oy = fx0 - frame.anchor_x - x0, fy0 - frame.anchor_y - y0
        sl = (slice(oy, oy + fy1 - fy0), slice(ox, ox + fx1 - fx0))
        if frame.shadow is not None:
            canvas[sl] *= (1 - SHADOW * frame.shadow[src].astype(np.float32) / 255)[..., None]
        rgb = frame.rgb[src].astype(np.float32)
        if frame.player is not None:
            p = (frame.player[src].astype(np.float32) / 255)[..., None]
            grey = rgb.mean(axis=2, keepdims=True)
            rgb = rgb * (1 - p) + grey * BLUE * 1.6 * p
        part = canvas[sl]
        part[frame.alpha[src]] = np.clip(rgb, 0, 255)[frame.alpha[src]]
    # the anchor, as a small cross
    ax, ay = -x0, -y0
    if 1 <= ax < w - 1 and 1 <= ay < h - 1:
        canvas[ay, ax - 1:ax + 2] = (255, 255, 0)
        canvas[ay - 1:ay + 2, ax] = (255, 255, 0)
    image = Image.fromarray(canvas.astype(np.uint8))
    return image.resize((w * scale, h * scale), Image.NEAREST) if scale > 1 else image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stem")
    ap.add_argument("--event", default="")
    ap.add_argument("--frames")
    ap.add_argument("--range")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--fraction", action="store_true")
    ap.add_argument("--scale", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    stem = a.stem.lower()
    rows = []
    for label, path in sources(stem, a.event):
        try:
            rows.append((label, smxconv.read_sprite(path), None))
        except Exception as error:
            rows.append((label, None, "UNREADABLE: %s" % str(error)[-110:]))
    readable = [s for _, s, _ in rows if s is not None]
    if not readable:
        sys.exit("no readable file called %s" % stem)
    shortest = min(len(s.frames) for s in readable)
    if a.frames:
        columns = [int(v) for v in a.frames.split(",")]
    elif a.range:
        parts = [int(v) for v in a.range.split(":")]
        columns = list(range(*parts))
    else:
        columns = None
    picked = []                                    # per row: list of (frame number, frame or None)
    for label, sprite, error in rows:
        if sprite is None:
            picked.append([])
            continue
        count = len(sprite.frames)
        if columns is not None:
            numbers = columns
        elif a.fraction:
            numbers = [int(i * (count - 1) / max(1, a.n - 1)) for i in range(a.n)]
        else:
            numbers = [int(i * (shortest - 1) / max(1, a.n - 1)) for i in range(a.n)]
        picked.append([(n, sprite.frames[n] if 0 <= n < count else None) for n in numbers])
    frames = [f for row in picked for _, f in row if f is not None]
    boxes = []                                     # what is drawn, around the anchor
    for f in frames:
        b = f.content_box()
        if b:
            boxes.append((b[0] - f.anchor_x, b[1] - f.anchor_y, b[2] - f.anchor_x, b[3] - f.anchor_y))
    if not boxes:
        boxes = [(-8, -8, 8, 8)]
    margin = 6
    bounds = (min(min(b[0] for b in boxes), -2) - margin, min(min(b[1] for b in boxes), -2) - margin,
              max(max(b[2] for b in boxes), 2) + margin, max(max(b[3] for b in boxes), 2) + margin)
    cw = (bounds[2] - bounds[0]) * a.scale
    ch = (bounds[3] - bounds[1]) * a.scale
    ncol = max(len(r) for r in picked) or 1
    width = max(GAP + ncol * (cw + GAP), 900)
    height = sum(LABEL + ch + LABEL + GAP for _ in rows) + GAP
    sheet = Image.new("RGB", (width, height), (40, 40, 40))
    pen = ImageDraw.Draw(sheet)
    y = GAP
    for (label, sprite, error), row in zip(rows, picked):
        text = "%s - %s" % (label, "%d frames" % len(sprite.frames) if sprite is not None else error)
        pen.text((GAP, y), text, fill=(255, 255, 255))
        y += LABEL
        x = GAP
        for number, frame in row:
            if frame is not None:
                sheet.paste(draw(frame, bounds, a.scale), (x, y))
            pen.text((x + 2, y + ch + 1), "frame %d%s" % (number, "" if frame is not None else " (none)"), fill=(200, 200, 200))
            x += cw + GAP
        y += ch + LABEL + GAP
    out = HERE / "data" / "sheets"
    out.mkdir(parents=True, exist_ok=True)
    target = out / (a.out or stem + ".png")
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target)
    print(target, sheet.size)


if __name__ == "__main__":
    main()
