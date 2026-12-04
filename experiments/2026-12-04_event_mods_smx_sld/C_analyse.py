"""Batch C: frame-level questions about one or two graphics files.

Files are named   off:STEM  smx:STEM  game:STEM   (with --event TEXT picking
the event folder for off/smx), or given as a path.

    C_analyse.py info FILE [--per N]          per frame: pixels, box around the anchor
    C_analyse.py align A B [--per N]          A[i] against B[i-1], B[i], B[i+1]: which one
                                              A's frame equals, summed up per direction
    C_analyse.py match A B --frames 0,1,60    for frames of A the most alike frame of B
    C_analyse.py same A B                     how many frames are equal (pixel for pixel)

"equal" means: same outline (IoU >= 0.995) and colour within 3 where both are drawn.
Run on super from new_mandala/mandala with .venv/bin/python.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
import smxconv  # noqa: E402

MODS = ROOT / "input_data" / "9_event_mods" / "events"
GAME = HERE / "data" / "game"


def resolve(name, event):
    if ":" not in name:
        return Path(name)
    side, stem = name.split(":", 1)
    stem = stem.lower()
    if side == "game":
        for p in GAME.iterdir():
            if p.stem.lower() == stem:
                return p
        raise SystemExit(f"no game file {stem}")
    for p in sorted(MODS.rglob("*")):
        if p.stem.lower() == stem and p.suffix.lower() in (".smx", ".sld") and event in str(p):
            if (side == "off") == ("/official/" in str(p)):
                return p
    raise SystemExit(f"no {side} file {stem} for {event}")


def load(name, event):
    p = resolve(name, event)
    s = smxconv.read_sprite(p)
    print(f"# {name} = {p.relative_to(ROOT) if ROOT in p.parents else p}  ({len(s.frames)} frames)")
    return s


def box(f):
    rows = np.flatnonzero(f.alpha.any(axis=1))
    if len(rows) == 0:
        return None
    cols = np.flatnonzero(f.alpha.any(axis=0))
    return (int(cols[0]) - f.anchor_x, int(rows[0]) - f.anchor_y,
            int(cols[-1]) + 1 - f.anchor_x, int(rows[-1]) + 1 - f.anchor_y)


def pair(a, b):
    """(iou, colour) of two frames laid on their anchors."""
    x0 = min(-a.anchor_x, -b.anchor_x); y0 = min(-a.anchor_y, -b.anchor_y)
    x1 = max(a.width - a.anchor_x, b.width - b.anchor_x)
    y1 = max(a.height - a.anchor_y, b.height - b.anchor_y)
    h, w = y1 - y0, x1 - x0
    out = []
    for f in (a, b):
        al = np.zeros((h, w), bool); rgb = np.zeros((h, w, 3), np.int16)
        ox, oy = -f.anchor_x - x0, -f.anchor_y - y0
        al[oy:oy + f.height, ox:ox + f.width] = f.alpha
        rgb[oy:oy + f.height, ox:ox + f.width] = f.rgb
        out.append((al, rgb))
    (aa, ra), (ab, rb) = out
    both, either = aa & ab, aa | ab
    iou = float(both.sum() / either.sum()) if either.any() else 1.0
    col = float(np.abs(ra[both] - rb[both]).mean()) if both.any() else 0.0
    return iou, col


LOOSE = [False]


def equal(a, b):
    """Pixel for pixel; with --loose (for SMX, whose palette costs ~10 of colour
    and a little of the outline): IoU >= 0.97 and colour <= 22."""
    iou, col = pair(a, b)
    if LOOSE[0]:
        return iou >= 0.97 and col <= 22
    return iou >= 0.995 and col <= 3


def cmd_info(args):
    s = load(args.a, args.event)
    for i, f in enumerate(s.frames):
        if args.per and i % args.per not in (0, args.per - 1) and i != len(s.frames) - 1 and not args.all:
            continue
        sh = 0 if f.shadow is None else int((f.shadow > 0).sum())
        pl = 0 if f.player is None else int((f.player > 0).sum())
        print(f"{i:4d} dir {i // args.per if args.per else '-':>2} pixels {int(f.alpha.sum()):6d} shadow {sh:6d} player {pl:5d} box {box(f)} anchor ({f.anchor_x},{f.anchor_y}) canvas {f.width}x{f.height}")


def cmd_align(args):
    a, b = load(args.a, args.event), load(args.b, args.event)
    labels = []
    for i, f in enumerate(a.frames):
        lab = "x"
        for off, l in ((0, "="), (-1, "-"), (1, "+")):
            j = i + off
            if 0 <= j < len(b.frames) and equal(f, b.frames[j]):
                lab = l
                break
        labels.append(lab)
    per = args.per or len(labels)
    print("per frame of A: '=' equals B[i], '-' equals B[i-1], '+' equals B[i+1], 'x' none")
    for d in range(0, len(labels), per):
        print(f"{d:4d}: {''.join(labels[d:d + per])}")


def cmd_match(args):
    a, b = load(args.a, args.event), load(args.b, args.event)
    frames = [int(x) for x in args.frames.split(",")]
    px = np.array([int(f.alpha.sum()) for f in b.frames])
    for i in frames:
        f = a.frames[i]
        n = int(f.alpha.sum())
        cand = np.argsort(np.abs(px - n))[:args.k]
        best = max(((pair(f, b.frames[j]), j) for j in cand), key=lambda t: t[0][0])
        (iou, col), j = best
        print(f"A[{i}] (pixels {n}) ~ B[{j}] iou {iou:.3f} colour {col:.1f}")


def cmd_same(args):
    a, b = load(args.a, args.event), load(args.b, args.event)
    n = min(len(a.frames), len(b.frames))
    eq = [equal(a.frames[i], b.frames[i]) for i in range(n)]
    print(f"{sum(eq)} of {n} frames equal; differing: {[i for i in range(n) if not eq[i]][:80]}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd"); p.add_argument("a"); p.add_argument("b", nargs="?")
    p.add_argument("--event", default=""); p.add_argument("--per", type=int, default=0)
    p.add_argument("--frames", default="0"); p.add_argument("--k", type=int, default=60)
    p.add_argument("--all", action="store_true")
    p.add_argument("--loose", action="store_true")
    args = p.parse_args()
    LOOSE[0] = args.loose
    {"info": cmd_info, "align": cmd_align, "match": cmd_match, "same": cmd_same}[args.cmd](args)
