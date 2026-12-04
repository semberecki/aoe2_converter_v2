"""Shadow rows of SMX files read two ways: empty rows with an end byte (as smxconv does) or without.

For every SMX given: in how many frames does each way use up the layer's data exactly, and
for the cow, how close is each to the game's shadow?
"""
import struct
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
import smxconv
from smxconv import smx as S


def parse(buf, pos, empty_has_end):
    w, h, hx, hy, length, pos = S._read_layer_header(buf, pos)
    edges = S._read_edges(buf, pos, h)
    p = pos + 4 * h
    (n,) = struct.unpack_from("<I", buf, p)
    data = buf[p + 4:p + 4 + n]
    alpha = np.zeros((h, w), np.uint8)
    i = 0
    short = 0           # rows whose drawn width is not the edges' width minus one
    for y in range(h):
        left = int(edges[y, 0])
        if left == S.EMPTY_EDGE:
            if empty_has_end and i < n and (data[i] & 3) == 3:
                i += 1
            continue
        x = left
        ended = False
        while i < n:
            c = data[i]
            i += 1
            op, k = c & 3, (c >> 2) + 1
            if op == 3:
                ended = True
                break
            if op == 1:
                x2 = min(x + k, w)
                alpha[y, x:x2] = np.frombuffer(data, np.uint8, x2 - x, i) if x2 > x else 0
                i += k
            x += k
        if not ended:
            return None
        if x - left != w - left - int(edges[y, 1]) - 1:
            short += 1
    return (alpha, hx, hy, i == n, short)


def frames_of(path):
    buf = path.read_bytes()
    pos = 32
    count = struct.unpack_from("<h", buf, 6)[0]
    for _ in range(count):
        ftype, _pal, _u = struct.unpack_from("<BBI", buf, pos)
        pos += 6
        shadow_at = None
        if ftype & S.TYPE_MAIN:
            _m, pos = S._read_main(buf, pos, bool(ftype & S.TYPE_8TO5))
        if ftype & S.TYPE_SHADOW:
            shadow_at = pos
            w, h, hx, hy, length, q = S._read_layer_header(buf, pos)
            pos = q + length
        if ftype & S.TYPE_OUTLINE:
            _o, pos = S._read_outline(buf, pos)
        yield buf, shadow_at


SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
for smx in sorted(SRC.glob("*/resources/_common/drs/graphics/smx/*_x2.smx")):
    tally = {True: [0, 0, 0], False: [0, 0, 0]}        # exact ends, frames parsed, rows off by other than one
    total = 0
    for buf, at in frames_of(smx):
        if at is None:
            continue
        total += 1
        for way in (True, False):
            r = parse(buf, at, way)
            if r is not None:
                tally[way][1] += 1
                tally[way][0] += r[3]
                tally[way][2] += r[4]
    print(f"{smx.name:42s} {total:4d} shadow layers | with end byte: exact {tally[True][0]:4d}, rows not width-1 {tally[True][2]:6d}"
          f" | without: exact {tally[False][0]:4d}, rows not width-1 {tally[False][2]:6d}")
