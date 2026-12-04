"""Batch D: why four official x1 SLDs fail with "invalid layer bounds".

Walks the frame and layer headers of SLD files without decoding them and
lists every layer whose box reaches past the frame's canvas (the check in
smxconv/sld.py _check_box). Then, for the files named on the command line,
widens the canvas of the offending frames to the box (a patched copy in
data/D_tmp, deleted afterwards), decodes them and says what is drawn in the
part outside the original canvas.

    D_scan.py scan DIR_OR_FILE...     header walk only, prints offenders
    D_scan.py look FILE...            header walk + decode of the overhang

Run on super, from new_mandala/mandala, with .venv/bin/python.
"""
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))

import smxconv  # noqa: E402

TMP = HERE / "data" / "D_tmp"


def walk(path):
    """[(frame, width, height, ax, ay, ftype, [(layer, box, pos_of_frame_header)])]."""
    buf = Path(path).read_bytes()
    _v, n, _z, unknown, _op = struct.unpack_from("<HHHHI", buf, 4)
    pos = 14 if unknown == 14 else 16
    out = []
    for i in range(n):
        head = pos
        w, h, ax, ay, ftype, _fl, _ix = struct.unpack_from("<HHhhBBH", buf, pos)
        pos += 12
        layers = []
        for bit, name, has_box in ((1, "main", True), (2, "shadow", True), (4, "mask", False),
                                   (8, "damage", False), (16, "player", False)):
            if ftype & bit:
                size = struct.unpack_from("<I", buf, pos)[0]
                box = struct.unpack_from("<4H", buf, pos + 4) if has_box else None
                flags = buf[pos + 12] if has_box else None
                layers.append((name, box, flags))
                pos += (size + 3) & ~3
        out.append((i, head, w, h, ax, ay, ftype, layers))
    return buf, out


def offenders(frames):
    bad = []
    for i, head, w, h, ax, ay, ftype, layers in frames:
        for name, box, flags in layers:
            if box is None:
                continue
            x0, y0, x1, y1 = box
            if not (0 <= x0 <= x1 <= w and 0 <= y0 <= y1 <= h) or (x1 - x0) % 4 or (y1 - y0) % 4:
                bad.append((i, name, box, w, h, ax, ay, flags))
    return bad


def scan(targets):
    files = []
    for t in targets:
        p = Path(t)
        files += sorted(p.rglob("*.sld")) if p.is_dir() else [p]
    n_bad = 0
    widths_not4 = 0
    for f in files:
        try:
            _buf, frames = walk(f)
        except Exception as e:                               # noqa: BLE001
            print("ERROR", f, e)
            continue
        widths_not4 += sum(1 for fr in frames if fr[2] % 4 or fr[3] % 4)
        bad = offenders(frames)
        if bad:
            n_bad += 1
            print("%s: %d of %d frames, e.g. %s" % (f, len({b[0] for b in bad}), len(frames), bad[:3]))
    print("files scanned %d, with boxes past the canvas %d, frames with canvas not a multiple of 4: %d"
          % (len(files), n_bad, widths_not4))


def look(paths):
    TMP.mkdir(parents=True, exist_ok=True)
    for p in paths:
        buf, frames = walk(p)
        bad = offenders(frames)
        print("==", Path(p).name, "frames", len(frames), "offending layers", len(bad))
        frames_bad = sorted({b[0] for b in bad})
        print("   offending frames:", frames_bad[:40], "..." if len(frames_bad) > 40 else "")
        for b in bad[:6]:
            print("   frame %d layer %s box %s canvas %dx%d anchor (%d,%d) flags %s" % b)
        sizes = {}
        for fr in frames:
            sizes[(fr[2], fr[3])] = sizes.get((fr[2], fr[3]), 0) + 1
        print("   canvas sizes:", sorted(sizes.items(), key=lambda kv: -kv[1])[:6])
        # widen the canvas of every frame to the next multiple of 4 that holds its boxes
        # every frame the same wider canvas: a frame builds on the one before
        # (layer flag 0x80) only when both have the same size
        patched = bytearray(buf)
        need_w = max(max([fr[2]] + [b[2] for _n, b, _f in fr[7] if b]) for fr in frames)
        need_h = max(max([fr[3]] + [b[3] for _n, b, _f in fr[7] if b]) for fr in frames)
        for i, head, w, h, ax, ay, ftype, layers in frames:
            struct.pack_into("<HH", patched, head, max(w, need_w), max(h, need_h))
        tmp = TMP / Path(p).name
        tmp.write_bytes(bytes(patched))
        try:
            sprite = smxconv.read_sprite(str(tmp))
        finally:
            tmp.unlink()
        drawn_out = 0
        for i in frames_bad:
            _i, head, w, h, ax, ay, ftype, layers = frames[i]
            f = sprite.frames[i]
            out_alpha = int(f.alpha[:, w:].sum()) + int(f.alpha[h:, :].sum())
            out_shadow = int((f.shadow[:, w:] > 0).sum()) if f.shadow is not None else 0
            drawn_out += out_alpha + out_shadow
            if i in frames_bad[:5]:
                print("   frame %d: opaque pixels outside the %dx%d canvas %d, shadow pixels outside %d,"
                      " opaque inside %d" % (i, w, h, out_alpha, out_shadow, int(f.alpha[:h, :w].sum())))
        print("   all offending frames: pixels drawn outside the canvas %d" % drawn_out)


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    scan(rest) if mode == "scan" else look(rest)
