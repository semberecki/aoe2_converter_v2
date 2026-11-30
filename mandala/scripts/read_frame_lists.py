r"""Read off the earlier mods which frame of the hero each of their frames shows.

The earlier mods put a hero's frames under a unit's name, in an order made by
hand in SLX Studio. For every file in INPUT/<conversion>/old this finds, frame
by frame, the hero's frame it shows: the frame of the same direction that
looks most like it, among the hero's animations of the same kind (an attack
among the attacks, ...). The earlier mods were made from older SMX files of
the heroes, so their pixels are not exactly the hero's, but the closest frame
is the one.

    .venv\Scripts\python.exe scripts\read_frame_lists.py              every conversion
    .venv\Scripts\python.exe scripts\read_frame_lists.py scout ninja  only those

Writes OUTPUT/frame_lists.json (every direction's list, how close the frames
came) and prints, for every animation, the list of one direction in the
notation of mandala.retime, and where directions differ from it.
"""
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import evenly, sld                         # noqa: E402
from unit_conversions import CONVERSIONS, INPUT, OUTPUT, animations   # noqa: E402

DIRECTIONS = 16
STEP = 2                # compare every second pixel in both directions
WORKERS = min(32, os.cpu_count() or 1)


def kind(animation: str) -> str:
    """``attack`` for ``attackA``, ``attackB``, ``attack01``; ``death`` for ``death``, ``deathA``."""
    return animation.rstrip("0123456789").rstrip("ABCDEFGH") or animation


def pictures(frames, box):
    """Every frame on a canvas ``box`` = (left, top, right, bottom) around its anchor,
    as one row of numbers: brightness where the frame draws, and whether it draws."""
    left, top, right, bottom = box
    width, height = right - left, bottom - top
    rows = np.zeros((len(frames), 2, height, width), np.float32)
    for index, frame in enumerate(frames):
        alpha = np.asarray(frame.alpha, bool)
        rgb = np.asarray(frame.rgb, np.float32)
        x0, y0 = -frame.anchor_x - left, -frame.anchor_y - top
        h, w = alpha.shape
        # the part of the frame that lies on the canvas
        sx0, sy0 = max(0, -x0), max(0, -y0)
        sx1, sy1 = min(w, width - x0), min(h, height - y0)
        if sx1 <= sx0 or sy1 <= sy0:
            continue
        a = alpha[sy0:sy1, sx0:sx1]
        grey = rgb[sy0:sy1, sx0:sx1].mean(axis=2) / 255.0
        rows[index, 0, y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1] = np.where(a, grey, 0.0)
        rows[index, 1, y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1] = a
    return rows[:, :, ::STEP, ::STEP].reshape(len(frames), -1)


def box_of(frames):
    lefts = [-f.anchor_x for f in frames]
    tops = [-f.anchor_y for f in frames]
    rights = [f.alpha.shape[1] - f.anchor_x for f in frames]
    bottoms = [f.alpha.shape[0] - f.anchor_y for f in frames]
    return min(lefts), min(tops), max(rights), max(bottoms)


def distances(a, b):
    """Mean squared difference between every row of ``a`` and every row of ``b``."""
    squares = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return np.maximum(squares, 0.0) / a.shape[1]


def read_one(job):
    """One file of an earlier mod: for every frame, the hero's animation and frame it shows."""
    name, old_path, candidates = job
    old = sld.read_frames(old_path)
    per = len(old) // DIRECTIONS
    heroes = {animation: sld.read_frames(path) for animation, path in candidates.items()}
    result = {"file": Path(old_path).name, "frames": len(old), "per_direction": per,
              "hero_per_direction": {a: len(f) // DIRECTIONS for a, f in heroes.items()},
              "directions": []}
    for direction in range(DIRECTIONS):
        olds = old[direction * per:(direction + 1) * per]
        mine = {}
        for animation, frames in heroes.items():
            hero_per = len(frames) // DIRECTIONS
            mine[animation] = frames[direction * hero_per:(direction + 1) * hero_per]
        box = box_of(olds + [f for frames in mine.values() for f in frames])
        a = pictures(olds, box)
        best = None
        for animation, frames in mine.items():
            d = distances(a, pictures(frames, box))
            if best is None:
                best = (d, [animation] * d.shape[1])
            else:
                best = (np.concatenate([best[0], d], axis=1), best[1] + [animation] * d.shape[1])
        d, labels = best
        numbers = [n for animation in mine for n in range(1, len(mine[animation]) + 1)]
        choice = d.argmin(axis=1)
        ordered = np.sort(d, axis=1)
        result["directions"].append({
            "animation": [labels[c] for c in choice],
            "frame": [numbers[c] for c in choice],
            "distance": [round(float(x), 5) for x in ordered[:, 0]],
            "second": [round(float(x), 5) for x in (ordered[:, 1] if d.shape[1] > 1
                                                    else ordered[:, 0])],
        })
    return name, result


def notation(pattern, frames=None):
    """A list of frames as mandala.retime writes it: ``each(1, 20) + each(21, 30, times=4)``.

    ``frames`` is the number of frames a direction of the animation has: a
    list that is ``evenly(frames, ...)`` is written so.
    """
    if not pattern:
        return "[]"
    if list(pattern) == list(range(1, len(pattern) + 1)):
        return f"each(1, {len(pattern)})"
    if frames and frames != len(pattern):
        if list(pattern) == evenly(frames, len(pattern)):
            return f"evenly({frames}, {len(pattern)})"
        if list(pattern) == evenly(frames, len(pattern), keep="first"):
            return f'evenly({frames}, {len(pattern)}, keep="first")'
    runs = []                           # [value, times]
    for value in pattern:
        if runs and runs[-1][0] == value:
            runs[-1][1] += 1
        else:
            runs.append([value, 1])
    parts = []                          # [first, last, times, step]
    for value, times in runs:
        if parts and parts[-1][2] == times:
            first, last, _, step = parts[-1]
            if first == last and value > last:              # a second frame sets the step
                parts[-1][1], parts[-1][3] = value, value - last
                continue
            if value == last + step:
                parts[-1][1] = value
                continue
        parts.append([value, value, times, 1])
    # a run of two frames with a step is clearer as two
    split = []
    for first, last, times, step in parts:
        if step > 1 and last == first + step:
            split += [[first, first, times, 1], [last, last, times, 1]]
        else:
            split.append([first, last, times, step])
    text = []
    for first, last, times, step in split:
        args = [f"{first}"] + ([f"{last}"] if last != first else [])
        args += [f"times={times}"] if times > 1 else []
        args += [f"step={step}"] if step > 1 and last != first else []
        text.append(f"each({', '.join(args)})")
    return " + ".join(text)


def consensus(result):
    """The list most directions have, position by position, and the directions that differ."""
    directions = result["directions"]
    per = result["per_direction"]
    pattern, animation = [], []
    for position in range(per):
        votes = Counter((d["animation"][position], d["frame"][position]) for d in directions)
        (a, f), _ = votes.most_common(1)[0]
        animation.append(a)
        pattern.append(f)
    differing = {}
    for number, d in enumerate(directions):
        off = [p + 1 for p in range(per)
               if (d["animation"][p], d["frame"][p]) != (animation[p], pattern[p])]
        if off:
            differing[number] = off
    return animation, pattern, differing


def main(words):
    jobs = []
    for conversion in CONVERSIONS:
        if words and not any(word in conversion.name for word in words):
            continue
        folder = INPUT / conversion.name
        hero = animations(folder / "hero", conversion.hero)
        for animation, path in animations(folder / "old", conversion.unit).items():
            candidates = {a: str(p) for a, p in hero.items() if kind(a) == kind(animation)}
            if not candidates:
                candidates = {a: str(p) for a, p in hero.items()}
            jobs.append((f"{conversion.name}/{animation}", str(path), candidates))
    began = time.perf_counter()
    results = {}
    with ProcessPoolExecutor(min(WORKERS, len(jobs))) as pool:
        for name, result in pool.map(read_one, jobs):
            results[name] = result
    OUTPUT.mkdir(parents=True, exist_ok=True)
    target = OUTPUT / "frame_lists.json"
    if words and target.exists():
        earlier = json.loads(target.read_text())
        earlier.update(results)
        results = earlier
    target.write_text(json.dumps(results, indent=1))
    for name in sorted(results):
        if words and not any(word in name for word in words):
            continue
        result = results[name]
        animation, pattern, differing = consensus(result)
        shown = Counter(animation).most_common()
        distance = np.median([x for d in result["directions"] for x in d["distance"]])
        print(f"{name}: {result['frames']} frames, {result['per_direction']} a direction, "
              f"from {', '.join(f'{a} ({n})' for a, n in shown)}; median distance {distance:.4f}")
        heroes = result.get("hero_per_direction", {})
        print(f"    {notation(pattern, heroes.get(shown[0][0]))}")
        if differing:
            print(f"    {len(differing)} directions differ: " + "; ".join(
                f"{d}: {','.join(map(str, off[:8]))}{'...' if len(off) > 8 else ''}"
                for d, off in differing.items()))
    print(f"{len(jobs)} files in {time.perf_counter() - began:.1f} s -> {target}")


if __name__ == "__main__":
    main(sys.argv[1:])
