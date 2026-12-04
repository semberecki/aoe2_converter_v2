"""The 30 November build of relic icon proposition 5, made again with today's code.

Today's relic_icon_propositions.py makes the 1 December build. The 30 November build
came from an earlier state of the script that was never committed; it differs from
today's in a single pixel of the icon's picture 7 of 60 (icon/07.png, x 93, y 49 of the
cut picture): player blue there, gold now. This builds 5 with today's code and that one
pixel put back, into build_30nov/ (not into output/4_units_animals/priests/relic_icons).

Runs on super, from the project's environment:
    cd ~/intel/aoe2-mods-ai/new_mandala/mandala
    .venv/bin/python ../experiments/2026-12-03_sunbeam5_rebuild/recreate_30_november.py
Needs input_data/4_units_animals/priests/carry_2022/*.sld and
input_data/7_effects/particle_mods/old_mods/[sempire] relic glow sun light, as rebuild_and_compare.py.
"""
import hashlib
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIRROR = HERE.parents[1]
sys.path.insert(0, str(MIRROR / "mandala"))
sys.path.insert(0, str(MIRROR / "mandala" / "scripts"))
import relic_icon_propositions as r  # noqa: E402

PICTURE = 6             # picture 7 of 60, counted from 0
PIXEL = (93, 49)        # x, y in the cut picture (icon/07.png)
BLUE = (0, 0, 255)      # the player's colour, as the rim is drawn
EXPECTED = {            # MD5 of the 30 November files
    "u_monk_west_carryidleA_x2.sld": "2b8d6457f35198f77df527fe7ceb39fc",
    "u_monk_west_carrywalkA_x2.sld": "591baedecabd6df3ed62a0b575fd9078",
}


def with_30_november_pixel(cut):
    """r.cut, then picture 7 of the standing and of the walking icon as on 30 November."""
    def patched(pictures):
        out, middle = cut(pictures)
        x, y = PIXEL
        changed = []
        for i, one in enumerate(out):
            if i % r.PER_DIRECTION == PICTURE:      # the same picture, once for each kind of file
                colour, player = one.colour.copy(), one.player.copy()
                assert one.front[y, x], "the pixel should be drawn over the unit in both builds"
                colour[y, x], player[y, x] = BLUE, True
                one = replace(one, colour=colour, player=player)
            changed.append(one)
        return tuple(changed), middle
    return patched


def main():
    r.OUTPUT = HERE / "build_30nov"
    r.overview = lambda: None
    r.cut = with_30_november_pixel(r.cut)
    r.main([p for p in r.PROPOSITIONS if p[0] == 5])
    for name, expected in EXPECTED.items():
        got = hashlib.md5((r.OUTPUT / "5_sunbeam" / name).read_bytes()).hexdigest()
        print(f"{name}: {got} {'= the 30 November file' if got == expected else '!= the 30 November file ' + expected}")


if __name__ == "__main__":
    main()
