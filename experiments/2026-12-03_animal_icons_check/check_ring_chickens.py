"""Herded chickens with ring and icon (output/4_units_animals/animals/icons) against ring alone (output/4_units_animals/animals/chickens).

Run on super from the mandala folder, after chicken_rings.py wrote output/4_units_animals/animals/chickens:
    .venv/bin/python ../experiments/2026-12-03_animal_icons_check/check_ring_chickens.py
Away from the icon (its box and 4 pixels around, for SLD blocks), every pixel must be the same.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, "scripts")


def laid(frame, left, top, width, height):
    y, x = top - frame.anchor_y, left - frame.anchor_x
    out = []
    for layer, shape, kind in ((frame.alpha, (), bool), (frame.rgb, (3,), np.uint8),
                               (frame.player, (), np.uint8), (frame.shadow, (), np.uint8)):
        grid = np.zeros((height, width) + shape, kind)
        if layer is not None:
            grid[y:y + frame.height, x:x + frame.width] = layer
        out.append(grid)
    return out


def check(job):
    ring_only, both, icon = job
    from mandala import sld
    sld._smxconv()
    was, now = sld.read_frames(ring_only), sld.read_frames(both)
    if len(was) != len(now):
        return both.name, f"{len(was)} frames became {len(now)}"
    px = icon.pixels()
    half = px.width // 2
    bad = 0
    for old, new in zip(was, now):
        left = max(old.anchor_x, new.anchor_x, half)
        top = max(old.anchor_y, new.anchor_y, icon.top)
        width = left + max(old.width - old.anchor_x, new.width - new.anchor_x, px.width - half)
        height = top + max(old.height - old.anchor_y, new.height - new.anchor_y, px.height - icon.top)
        a, b = laid(old, left, top, width, height), laid(new, left, top, width, height)
        away = np.ones((height, width), bool)
        y0, x0 = top - icon.top, left - half
        away[max(0, y0 - 4):y0 + px.height + 4, max(0, x0 - 4):x0 + px.width + 4] = False
        differs = (a[0] != b[0]) | (a[1] != b[1]).any(axis=2) | (a[2] != b[2]) | (a[3] != b[3])
        bad += int((differs & away).sum())
    return both.name, f"{len(now)} frames, {bad} pixels differ away from the icon"


def main():
    import unit_icons as u
    jobs, _ = u.plan(u.chosen(["herd-chickens"]))
    work = [(u.OUTPUT / "animals" / "chickens" / job.source.name,
             u.results(job.source) / job.source.name,
             job.icon) for job in jobs]
    with ProcessPoolExecutor(9) as pool:
        for name, said in pool.map(check, work):
            print(f"{name}: {said}", flush=True)


if __name__ == "__main__":
    main()
