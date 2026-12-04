"""Checks of the priest sunbeam mod on super, from its files."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path.home() / "intel/aoe2-mods-ai/new_mandala"
sys.path.insert(0, str(ROOT / "mandala"))
sys.path.insert(0, str(ROOT / "mandala/scripts"))
from mandala import sld  # noqa: E402
import priest_sunbeam_mod as m  # noqa: E402

MOD = m.OUTPUT / m.MOD_NAME
GRAPHICS = MOD / m.GRAPHICS


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def window(frame, layer, width, height, top, left):
    data = getattr(frame, layer)
    data = np.zeros(np.asarray(frame.alpha).shape, np.uint8) if data is None else np.asarray(data)
    if data.ndim == 2:
        data = data[..., None]
    if layer == "rgb":
        data = data * np.asarray(frame.alpha, bool)[..., None]
    x0, y0 = frame.anchor_x - left, frame.anchor_y - top
    out = np.zeros((height, width, data.shape[2]), np.float32)
    ys, xs = max(0, y0), max(0, x0)
    part = data[ys:y0 + height, xs:x0 + width]
    out[ys - y0:ys - y0 + part.shape[0], xs - x0:xs - x0 + part.shape[1]] = part
    return out


def main():
    info = json.loads((MOD / "info.json").read_text(encoding="utf-8"))
    print("title:", info["Title"])
    files = sorted(p.name for p in GRAPHICS.glob("*.sld"))
    others = sorted(p.name for p in GRAPHICS.parent.iterdir() if p.is_file() and p.suffix != ".sld")
    print(len(files), "SLD files; other files in graphics:", others)
    priests = {p.name: p for p in m.PRIESTS.glob("*.sld")}
    print("same names as output/4_units_animals/priests/icons:", set(files) == set(priests))
    carriers = m.carriers()
    same = sum(md5(GRAPHICS / n) == md5(priests[n]) for n in files if n not in carriers)
    print(f"non-carriers identical to output/4_units_animals/priests/icons: {same} of {len(files) - len(carriers)}")
    five = ROOT / "output/4_units_animals/priests/relic_icons/5_sunbeam"
    for n in ("u_monk_west_carryidleA_x2.sld", "u_monk_west_carrywalkA_x2.sld"):
        print(f"{n} = super's proposition 5: {md5(GRAPHICS / n) == md5(five / n)}")
    BIG = (520, 700, 520, 260)
    for name, source in carriers.items():
        got, src = sld.read_frames(GRAPHICS / name), sld.read_frames(source)
        bad = 0
        for a, b in zip(src[::37], got[::37]):
            mask = np.ones((BIG[1], BIG[0]), bool)
            mask[BIG[2] - 340:BIG[2] - 10, BIG[3] - 130:BIG[3] + 130] = False
            for layer in ("alpha", "rgb", "player"):
                diff = np.abs(window(a, layer, *BIG) - window(b, layer, *BIG)).max(2) > 0
                bad += int((diff & mask).sum())
        each = len(got) // 16
        f = got[2 * each]
        pl = window(f, "player", 260, 300, 330, 130)[..., 0] > 0
        al = window(f, "alpha", 260, 300, 330, 130)[..., 0] > 0
        yy, xx = np.mgrid[:300, :260]
        ring = (np.hypot(xx - 130, yy - 140) > 36) & (np.hypot(xx - 130, yy - 140) < 50)
        print(f"  {name}: {len(got)} frames (input {len(src)}), {each}/direction, {got[0].rgb.shape} first; "
              f"changed outside the icon: {bad}; rim pixels (player colour) {int((pl & al & ring).sum())}")


if __name__ == "__main__":
    main()
