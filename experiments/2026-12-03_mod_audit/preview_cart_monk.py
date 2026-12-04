r"""Preview: does the v3 sun cover the cart monk's crook, and how would it look 20 px higher? (2026-12-03)

    .venv/bin/python ../experiments/2026-12-03_mod_audit/preview_cart_monk.py <base dir> <v3 dir> <out.png> [lift]

<base dir> holds the 2022 cart monk files without the sun (input_data/4_units_animals/priests/carry_2022),
<v3 dir> the same files of "[sempire] priests with relic sunbeam v3". For every
frame the sun's pixels are where v3 differs from the base (both put on their
anchors); "covered" counts the monk's own pixels under them. The picture shows,
for the 4 directions where most is covered: the monk without the sun, v3 as it
is, v3 with the covered pixels of the monk in red, and the sun moved up by
`lift` px (the monk's pixels then drawn where the sun no longer is). Runs on super.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "smx-converter"))
from smxconv import convert, sld as S  # noqa: E402

GRASS = np.array((92, 122, 60), np.float32)
BOX = (-120, -290, 120, 40)          # left, top, right, bottom around the anchor (x2 px)
ZOOM = 2


def placed(frame, layer):
    left, top, right, bottom = BOX
    h, w = frame.alpha.shape
    shape = (bottom - top, right - left) + layer.shape[2:]
    out = np.zeros(shape, layer.dtype)
    y0, x0 = -frame.anchor_y - top, -frame.anchor_x - left
    ys, xs = max(0, y0), max(0, x0)
    ye, xe = min(shape[0], y0 + h), min(shape[1], x0 + w)
    out[ys:ye, xs:xe] = layer[ys - y0:ye - y0, xs - x0:xe - x0]
    return out


def picture(frame):
    rgb = frame.rgb.copy()
    if frame.player is not None:
        tinted = frame.alpha & (frame.player > 0)
        rgb[tinted] = convert.tint_blue(frame.rgb[tinted], frame.player[tinted])
    return placed(frame, frame.alpha), placed(frame, rgb)


def on_grass(alpha, rgb):
    out = np.broadcast_to(GRASS, rgb.shape).copy()
    out[alpha] = rgb[alpha]
    return out.astype(np.uint8)


def study(pair):
    base_path, v3_path, lift = pair
    base, v3 = S.read_sld(str(base_path)).frames, S.read_sld(str(v3_path)).frames
    per = len(base) // 16
    rows = []
    for i, (b, o) in enumerate(zip(base, v3)):
        ba, brgb = picture(b)
        oa, orgb = picture(o)
        sun = (oa != ba) | (oa & (orgb != brgb).any(axis=2))
        covered = ba & sun
        rows.append((i, i // per, int(covered.sum()), int(np.nonzero(ba.any(axis=1))[0].min()) + BOX[1]))
    return base_path.name, per, rows


def tiles(base_path, v3_path, index, lift):
    b = S.read_sld(str(base_path)).frames[index]
    o = S.read_sld(str(v3_path)).frames[index]
    ba, brgb = picture(b)
    oa, orgb = picture(o)
    sun = (oa != ba) | (oa & (orgb != brgb).any(axis=2))
    covered = ba & sun
    red = orgb.copy()
    red[covered] = (255, 0, 0)
    # the sun moved up by lift px over the monk without the sun
    la, lrgb = ba.copy(), brgb.copy()
    sun_up = np.zeros_like(sun)
    sun_up[:-lift] = sun[lift:]
    rgb_up = np.zeros_like(orgb)
    rgb_up[:-lift] = orgb[lift:]
    alpha_up = np.zeros_like(oa)
    alpha_up[:-lift] = oa[lift:]
    paint = sun_up & alpha_up
    clear = sun_up & ~alpha_up
    lrgb[paint] = rgb_up[paint]
    la = (la & ~clear) | paint
    still = int((ba & sun_up).sum())
    return [on_grass(ba, brgb), on_grass(oa, orgb), on_grass(oa | covered, red), on_grass(la, lrgb)], \
        int(covered.sum()), still


def main(base_dir, v3_dir, target, lift=20):
    names = sorted(p.name for p in Path(base_dir).glob("*.sld"))
    pairs = [(Path(base_dir) / n, Path(v3_dir) / n, lift) for n in names]
    with ProcessPoolExecutor(max_workers=len(pairs)) as pool:
        studies = list(pool.map(study, pairs))
    sheets = []
    for (name, per, rows), (base_path, v3_path, _) in zip(studies, pairs):
        worst = max(r[2] for r in rows)
        frames_hit = sum(1 for r in rows if r[2])
        print(f"{name}: {len(rows)} frames, {frames_hit} with monk pixels under the sun, at most {worst} "
              f"in one frame; the monk reaches {-min(r[3] for r in rows)} px above the anchor")
        per_direction = {}
        for i, d, c, _ in rows:
            if c > per_direction.get(d, (-1, 0))[0]:
                per_direction[d] = (c, i)
        chosen = sorted(per_direction.items(), key=lambda kv: -kv[1][0])[:4]
        for d, (count, index) in sorted(chosen):
            pics, covered, still = tiles(base_path, v3_path, index, lift)
            row = np.concatenate([np.pad(p, ((0, 0), (0, 6), (0, 0))) for p in pics], axis=1)
            img = Image.fromarray(row).resize((row.shape[1] * ZOOM, row.shape[0] * ZOOM), Image.NEAREST)
            canvas = Image.new("RGB", (img.width, img.height + 22), (30, 30, 30))
            canvas.paste(img, (0, 22))
            ImageDraw.Draw(canvas).text(
                (4, 4), f"{name} direction {d} frame {index % per}: without the sun | v3 now | monk pixels under "
                        f"the sun in red ({covered}) | sun {lift} px higher ({still} still under it)",
                fill=(255, 255, 0))
            sheets.append(canvas)
    sheet = Image.new("RGB", (max(s.width for s in sheets), sum(s.height for s in sheets)))
    y = 0
    for s in sheets:
        sheet.paste(s, (0, y))
        y += s.height
    sheet.save(target)
    print(f"written: {target}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 20)
