"""Is a rebuilt building's picture the game's, frame by frame?

    python verify_build.py <folder of the game's SLDs> <folder of the built SLDs> [processes]

Both are read with each layer building on the last frame stored whole. Counted: pixels of the
game's picture that the build does not have exactly (colour or presence), and pixels the build
shows where the game shows nothing.
"""
import os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_mods import frames


def verify(job):
    game, built = job
    wrong = extra = count = 0
    other = list(frames(built, False))
    for i, (ax, ay, g, _) in enumerate(frames(game, False)):
        count += 1
        if i >= len(other):
            continue
        mx, my, m, _ = other[i]
        big = np.zeros_like(m)
        y, x = my - ay, mx - ax                      # where the game's frame lies in the build's
        h, w = g.shape[:2]
        sy, sx = max(0, -y), max(0, -x)
        ey, ex = min(h, m.shape[0] - y), min(w, m.shape[1] - x)
        big[y + sy:y + ey, x + sx:x + ex] = g[sy:ey, sx:ex]
        lost = int((g[..., 3] > 0).sum()) - int((big[..., 3] > 0).sum())
        vis = big[..., 3] > 0
        wrong += lost + int((big[vis] != m[vis]).any(-1).sum())
        extra += int(((m[..., 3] > 0) & ~vis).sum())
    return os.path.basename(built), count, len(other), wrong, extra


if __name__ == "__main__":
    game, built = sys.argv[1:3]
    jobs = [(os.path.join(game, f), os.path.join(built, f)) for f in sorted(os.listdir(built))
            if f.endswith(".sld") and os.path.isfile(os.path.join(game, f))]
    bad = 0
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 16) as pool:
        for name, a, b, wrong, extra in pool.imap(verify, jobs):
            ok = a == b and wrong == 0 and extra == 0
            bad += not ok
            if not ok:
                print(f"{name}: frames {a} / {b}, wrong pixels {wrong}, extra pixels {extra}")
    print(f"{len(jobs)} files, {len(jobs) - bad} with the game's picture in every frame, {bad} not")
