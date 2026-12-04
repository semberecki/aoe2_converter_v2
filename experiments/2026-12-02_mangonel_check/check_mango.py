"""On super: the installed mangonel against a fresh build from today's code and the 29 Nov 18:41 build.

Every SLD is read back into an SLX project (what the game gets), then compared
frame by frame with mandala.compare. Also says, per animation, whether the
differing pixels lie on the ring (where a build differs from the game's own
mangonel) or on the unit.
"""
import sys
import time
from pathlib import Path

import numpy as np

MIRROR = Path.home() / "intel" / "aoe2-mods-ai" / "new_mandala"
sys.path.insert(0, str(MIRROR / "mandala"))
sys.path.insert(0, str(MIRROR / "mandala" / "scripts"))

from mandala import compare, slx                     # noqa: E402
from mandala.sld import sld_to_slx                   # noqa: E402
import mangonel_range                                # noqa: E402

CHECK = Path.home() / "intel" / "aoe2-mods-ai" / "new_mandala" / "experiments" / "2026-12-02_mangonel_check"
NAMES = ["u_sie_mangonel_idleA_x2", "u_sie_mangonel_walkA_x2", "u_sie_mangonel_attackA_x2"]
SOURCES = {
    "game": CHECK / "game",                          # copied from mods\local\[sempire] manadala mango
    "fresh": CHECK / "fresh",                        # built now
    "nov29": MIRROR / "output" / "4_units_animals" / "mangonel",            # built 29 Nov 18:41
    "org": MIRROR / "input_data" / "4_units_animals" / "mangonel" / "org",  # the game's own mangonel
}


def main():
    if not (CHECK / "fresh" / f"{NAMES[-1]}.sld").exists():
        started = time.perf_counter()
        mangonel_range.main(NAMES, output=CHECK / "fresh")
        print(f"fresh build: {time.perf_counter() - started:.0f} s")
    for name in NAMES:
        projects = {}
        for key, folder in SOURCES.items():
            out = CHECK / "slx" / key
            target = out / name / f"{name}.slx"
            if not target.exists():
                sld_to_slx(folder / f"{name}.sld", out, overwrite=True, workers=32)
            projects[key] = target
        print(f"\n== {name}")
        for a, b in (("game", "fresh"), ("game", "nov29"), ("nov29", "fresh")):
            frames = diff_frames = pixels = layout = 0
            box = None
            for d in compare.compare_projects(projects[a], projects[b]):
                frames += 1
                layout += not d.same_layout
                if not d.same_pixels:
                    diff_frames += 1
                    pixels += d.image_pixels
                    box = d.box if box is None else (min(box[0], d.box[0]), min(box[1], d.box[1]),
                                                     max(box[2], d.box[2]), max(box[3], d.box[3]))
            print(f"  {a} vs {b}: {diff_frames}/{frames} frames differ, {pixels} image pixels "
                  f"in all, {layout} frames of another size/anchor, box from anchor {box}")
        ring_or_unit(projects)


def ring_or_unit(projects):
    """Frame 1: where game and fresh differ - on the unit, or beside it (the ring)?"""
    game, fresh, org = (slx.read_project(projects[k]) for k in ("game", "fresh", "org"))
    g, f, o = (p.load(p.entries[0]) for p in (game, fresh, org))
    g2, f2 = compare.on_common_canvas(g, f)
    diff = compare.differing(g2.image, f2.image)
    # the unit: the game's own frame laid on the same canvas, where it draws
    ax, ay = g2.anchor
    unit = np.zeros(diff.shape, bool)
    ox, oy = o.anchor
    drawn = (o.image != np.array([255, 0, 255], np.uint8)).any(axis=2)   # not magenta
    ys, xs = np.nonzero(drawn)
    ys, xs = ys - oy + ay, xs - ox + ax
    keep = (ys >= 0) & (ys < unit.shape[0]) & (xs >= 0) & (xs < unit.shape[1])
    unit[ys[keep], xs[keep]] = True
    print(f"  frame 1, game vs fresh: {int(diff.sum())} differ; {int((diff & unit).sum())} on the "
          f"unit, {int((diff & ~unit).sum())} beside it; sizes game {g.width}x{g.height} "
          f"anchor {g.anchor}, fresh {f.width}x{f.height} anchor {f.anchor}")


if __name__ == "__main__":
    main()
