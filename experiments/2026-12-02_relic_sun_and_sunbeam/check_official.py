"""The Saracen sample from the official frames against the one from the relic glow mod's, on super."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala"))
sys.path.insert(0, str(ROOT / "output/4_units_animals/priests/relic_icons"))
sys.path.insert(0, str(Path.home() / "intel/aoe2-mods-ai/new_mandala/experiments/2026-12-02_relic_sun_and_sunbeam"))
from mandala import sld  # noqa: E402
from measure_motion import measure  # noqa: E402
from check_mod import window  # noqa: E402

OUT = ROOT / "output/4_units_animals/priests/priest_sunbeam_mod"
SAMPLES = [("glow mod frames, beam taken out", OUT / "sample_orie"),
           ("official frames", OUT / "sample_orie_official")]
SOURCE = ROOT / "input_data/4_units_animals/priests/game"
BIG = (520, 700, 520, 260)
GRASS = (92, 122, 60)


def tinted(frame):
    sld._smxconv()
    from smxconv import convert
    rgb = np.asarray(frame.rgb, np.uint8).copy()
    drawn = np.asarray(frame.alpha, bool)
    if frame.player is not None:
        t = drawn & (frame.player > 0)
        rgb[t] = convert.tint_blue(frame.rgb[t], frame.player[t])
    return np.where(drawn[..., None], rgb, np.array(GRASS, np.uint8))


def main():
    shots = []
    for label, folder in SAMPLES:
        for name in ("u_monk_orie_carryidleA_x2.sld", "u_monk_orie_carrywalkA_x2.sld"):
            got, src = sld.read_frames(folder / name), sld.read_frames(SOURCE / name)
            bad, rows = 0, np.zeros(BIG[1])
            for a, b in zip(src[::37], got[::37]):
                mask = np.ones((BIG[1], BIG[0]), bool)
                mask[BIG[2] - 340:BIG[2] - 10, BIG[3] - 130:BIG[3] + 130] = False
                for layer in ("alpha", "rgb", "player"):
                    bad += int(((np.abs(window(a, layer, *BIG) - window(b, layer, *BIG)).max(2) > 0) & mask).sum())
                new = (window(b, "alpha", *BIG)[..., 0] > 0) & ~(window(a, "alpha", *BIG)[..., 0] > 0)
                rows += new.sum(1)
            up = BIG[2] - np.arange(BIG[1])
            print(f"{label} / {name}: {len(got)} frames of {len(src)}; changed outside the icon {bad}; "
                  f"icon from {up[rows > 0].max()} down to {up[rows > 0].min()} px above the anchor; "
                  f"{(folder / name).stat().st_size / 2**20:.1f} MB")
            print("   ", measure(folder / name))
        frames = sld.read_frames(folder / "u_monk_orie_carryidleA_x2.sld")
        each = len(frames) // 16
        for k in (0, 20):
            f = frames[2 * each + k]
            img = tinted(f)
            x, y = f.anchor_x, f.anchor_y - 190
            crop = Image.fromarray(img).crop((x - 90, y - 90, x + 90, y + 90))
            shots.append((f"{label}, picture {k + 1}", crop))
    w = 180 * 3
    sheet = Image.new("RGB", (2 * (w + 8), 2 * (w + 22)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for i, (label, crop) in enumerate(shots):
        col, row = i // 2, i % 2
        x0, y0 = col * (w + 8), row * (w + 22)
        sheet.paste(crop.resize((w, w), Image.NEAREST), (x0, y0 + 18))
        draw.text((x0 + 4, y0 + 3), label, fill=(255, 255, 255))
    sheet.save(OUT / "sample_orie_official" / "compare_with_sample_orie.png")


if __name__ == "__main__":
    main()
