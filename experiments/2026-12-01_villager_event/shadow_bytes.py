"""The shadow layer's bytes of one SMX frame, row by row, beside the game's shadow (the truth)."""
import struct
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
import numpy as np
import smxconv
from smxconv import smx as S

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
H = SRC / "[sempire] sld 94072_Villager Event - Herdable Stew/resources/_common/drs/graphics"
smx_path = H / "smx/a_herd_cow_brown_deathA_x2.smx"
game_path = SRC / "game/a_herd_cow_brown_deathA_x2.sld"
INDEX = int(sys.argv[2]) if len(sys.argv) > 2 else 4 * 45 + 20

buf = smx_path.read_bytes()
pos = 32
n_frames = struct.unpack_from("<h", buf, 6)[0]
for i in range(n_frames):
    ftype, pal, _u = struct.unpack_from("<BBI", buf, pos)
    pos += 6
    if ftype & S.TYPE_MAIN:
        main, pos = S._read_main(buf, pos, bool(ftype & S.TYPE_8TO5))
    if ftype & S.TYPE_SHADOW:
        shadow_at = pos
        _sh, pos = S._read_shadow(buf, pos)
    if ftype & S.TYPE_OUTLINE:
        _o, pos = S._read_outline(buf, pos)
    if i == INDEX:
        break

w, h, hx, hy, length, p = S._read_layer_header(buf, shadow_at)
edges = S._read_edges(buf, p, h)
p += 4 * h
data_len, = struct.unpack_from("<I", buf, p)
p += 4
data = buf[p:p + data_len]
print(f"frame {INDEX}: shadow layer {w}x{h}, hotspot {hx},{hy}, data {data_len} bytes, layer length {length}")

game = smxconv.read_sprite(game_path).frames[INDEX]
truth = game.shadow
ax, ay = game.anchor_x, game.anchor_y

i = 0
for y in range(h):
    left, right = int(edges[y, 0]), int(edges[y, 1])
    cmds = []
    if left == S.EMPTY_EDGE:
        if i < len(data) and (data[i] & 3) == 3:
            cmds.append("end")
            i += 1
        decoded = None
    else:
        x = left
        while i < len(data):
            c = data[i]
            i += 1
            op, n = c & 3, (c >> 2) + 1
            if op == 3:
                cmds.append("end")
                break
            if op == 1:
                cmds.append(f"draw{n}:{list(data[i:i + n])}")
                i += n
            else:
                cmds.append(f"op{op}:{n}")
            x += n
    if 20 <= y <= 26 or y in (h // 2, h // 2 + 1):
        trow = truth[ay - hy + y]
        nz = np.nonzero(trow)[0]
        tdesc = f"cols {nz.min() - (ax - hx)}-{nz.max() - (ax - hx)}: {trow[nz.min():nz.max() + 1].tolist()}" if len(nz) else "-"
        print(f"row {y}: edges {left},{right}\n   smx {' '.join(cmds)}\n   game {tdesc}")

print("--- every row: edges width | smx parsed width | game width ---")
i = 0
for y in range(min(h, 30)):
    left, right = int(edges[y, 0]), int(edges[y, 1])
    width = 0 if left == S.EMPTY_EDGE else w - left - right
    parsed, raw = 0, []
    if left == S.EMPTY_EDGE:
        if i < len(data) and (data[i] & 3) == 3:
            raw.append(data[i]); i += 1
    else:
        while i < len(data):
            c = data[i]; i += 1; raw.append(c)
            op, n = c & 3, (c >> 2) + 1
            if op == 3:
                break
            if op == 1:
                raw += list(data[i:i + n]); i += n
            parsed += n
    trow = truth[ay - hy + y]
    nz = np.nonzero(trow)[0]
    gw = (nz.max() - nz.min() + 1) if len(nz) else 0
    print(f"row {y:3d}: edges {left:5d},{right:5d} width {width:3d} | parsed {parsed:3d} | game {gw:3d} | bytes {raw[:14]}")

print("--- raw data start:", list(data[:80]))
for y in range(0, 15):
    left, right = int(edges[y, 0]), int(edges[y, 1])
    if left == S.EMPTY_EDGE:
        print(f"game row {y}: empty"); continue
    trow = truth[ay - hy + y]
    x0 = ax - hx + left
    print(f"game row {y}: from col {left}: {trow[x0:x0 + w - left - right].tolist()}")

old = smxconv.read_sprite(H / "a_herd_cow_brown_deathA_x2.sld").frames[INDEX]
print("--- 2024 SLD rows (same columns as the game's):")
for y in range(0, 15):
    left, right = int(edges[y, 0]), int(edges[y, 1])
    if left == S.EMPTY_EDGE:
        continue
    r = old.shadow[old.anchor_y - hy + y] if 0 <= old.anchor_y - hy + y < old.shadow.shape[0] else None
    x0 = old.anchor_x - hx + left
    print(f"2024 row {y}: {r[x0:x0 + w - left - right].tolist() if r is not None else '-'}")
