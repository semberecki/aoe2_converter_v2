r"""The idles of the units shown as heroes: which files there are, which are new since 2022,
which one a unit shows first, and how much each moves.

Run it with the project's Python, from any folder, after unit_conversions.py collect:

    .venv\Scripts\python.exe scripts\idle_survey.py
    .venv/bin/python scripts/idle_survey.py --data <dat> --data-2022 <dat> --game <graphics>

(the second on super, where the game is not installed: give the paths of
copies). It reads every idle SLD file of the units and heroes (the copies in
INPUT, and the game's folder for files that are not there) - a few minutes on
the PC, seconds on super. Written to OUTPUT/IDLES.md.

Movement: how much a direction changes from frame to frame over one loop
(mean squared change of brightness and outline, summed, scaled to 45 frames),
the median of the 16 directions. A horse that stands nearly still scores
about 10-20, a lively idle 150-260.

First / second: a unit has two standing graphics; the game data names them
side by side in the unit's record (mandala.genie.pair_count).
"""
import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import genie, sld                              # noqa: E402
from read_frame_lists import notation                      # noqa: E402
import unit_conversions as uc                              # noqa: E402

# ---------------------------------------------------------------- settings
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "units_as_heroes" / "mods"
DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\dat\empires2_x2_p1.dat")
DATA_2022 = PROJECT.parent / "old_mandala_models" / "empires2_x2_p1.dat"
BOX = (-180, -240, 140, 70)         # around the anchor: left, top, right, bottom
STEP = 2
WORKERS = 32
# -------------------------------------------------------------------------


def idle_files(folder: Path, prefix: str):
    """{animation: path} of the idle files of ``prefix`` in ``folder`` (idle, idleA, idleB, ...)."""
    return {a: p for a, p in uc.animations(folder, prefix).items() if a.startswith("idle")}


def vectors(frames):
    left, top, right, bottom = BOX
    w, h = right - left, bottom - top
    out = np.zeros((len(frames), 2, h, w), np.float32)
    for k, f in enumerate(frames):
        a = np.asarray(f.alpha, bool)
        grey = np.asarray(f.rgb, np.float32).mean(2) / 255
        x0, y0 = -f.anchor_x - left, -f.anchor_y - top
        fh, fw = a.shape
        ys0, xs0, ys1, xs1 = max(0, y0), max(0, x0), min(h, y0 + fh), min(w, x0 + fw)
        if ys1 <= ys0 or xs1 <= xs0:
            continue
        sa = a[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
        out[k, 0, ys0:ys1, xs0:xs1] = np.where(sa, grey[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0], 0)
        out[k, 1, ys0:ys1, xs0:xs1] = sa
    return out[:, :, ::STEP, ::STEP].reshape(len(frames), -1)


def movement(path: Path):
    """(frames a direction, movement over one loop, median of the directions)."""
    frames = sld.read_frames(path)
    per = len(frames) // 16
    totals = []
    for d in range(16):
        v = vectors(frames[d * per:(d + 1) * per])
        steps = ((v[1:] - v[:-1]) ** 2).mean(1) * 1000
        totals.append(float(steps.sum()) * 45 / per)
    return path, per, float(np.median(totals))


def x1(path: Path) -> str:
    return path.stem[:-len("_x2")] + "_x1"


def slots(data: bytes, files):
    """Which of the unit's idle files it shows first and second: {animation: "first"/"second"}."""
    ids = {a: [g.id for g in genie.graphics(data, x1(p))] for a, p in files.items()}
    best = (0, None, None)
    for a, ia in ids.items():
        for b, ib in ids.items():
            for i in ia:
                for j in ib:
                    if i != j:
                        n = genie.pair_count(data, i, j)
                        if n > best[0]:
                            best = (n, a, b)
    if best[1] is None:
        return {}
    if best[1] == best[2]:
        return {best[1]: "first+second"}
    return {best[1]: "first", best[2]: "second"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--data-2022", type=Path, default=DATA_2022)
    parser.add_argument("--game", type=Path, default=uc.GAME)
    args = parser.parse_args()
    data = genie.load(args.data)
    old = genie.load(args.data_2022) if args.data_2022.is_file() else None
    survey = []
    for c in uc.CONVERSIONS:
        folder = uc.INPUT / c.name
        unit = idle_files(folder / "game", c.unit)
        hero = idle_files(folder / "hero", c.hero)
        in_game = idle_files(args.game, c.unit) if args.game.is_dir() else {}
        hero_in_game = idle_files(args.game, c.hero) if args.game.is_dir() else {}
        for a, p in hero_in_game.items():
            hero.setdefault(a, p)
        survey.append(dict(c=c, unit=unit, hero=hero,
                           missing=sorted(set(in_game) - set(unit)),
                           uncovered=sorted(set(unit) - set(c.frames)),
                           slots=slots(data, unit)))
    paths = sorted({p for s in survey for p in list(s["unit"].values()) + list(s["hero"].values())})
    sld._smxconv()
    with ProcessPoolExecutor(min(WORKERS, len(paths))) as pool:
        moved = {p: (per, m) for p, per, m in pool.map(movement, paths)}

    def new(path):
        if old is None:
            return ""
        return "" if genie.graphics(old, x1(path)) else " **new since 2022**"

    lines = ["# Idles of the units shown as heroes", "",
             f"Made by `mandala/scripts/idle_survey.py` (game data {genie.version(data)}"
             + (f", 2022: {genie.version(old)}" if old else "") + "). Movement: how much the "
             "picture changes over one loop (about 10-20 nearly still, 150-260 lively). "
             "First / second: the unit's two standing graphics.", "",
             "| conversion | unit's idles (first / second, frames, movement) | hero's idles (frames, movement) | shown now |",
             "|---|---|---|---|"]
    for s in survey:
        c = s["c"]
        unit = "<br>".join(f"{a}: {s['slots'].get(a, '-')}, {moved[p][0]} fr, {moved[p][1]:.0f}{new(p)}"
                           for a, p in sorted(s["unit"].items()))
        hero = "<br>".join(f"{a}: {moved[p][0]} fr, {moved[p][1]:.0f}{new(p)}"
                           for a, p in sorted(s["hero"].items()))
        shown = "<br>".join(f"{a} = {c.frames[a][0]} `{notation(list(uc.patterns(c.frames[a][1])[0]), moved[s['hero'][c.frames[a][0]]][0] if c.frames[a][0] in s['hero'] else None)}`"
                            for a in sorted(s["unit"]) if a in c.frames)
        notes = []
        if s["missing"]:
            notes.append(f"in the game but not in INPUT: {', '.join(s['missing'])}")
        if s["uncovered"]:
            notes.append(f"no list for: {', '.join(s['uncovered'])}")
        lines.append(f"| {c.name} | {unit} | {hero} | {shown}{'<br>' + '; '.join(notes) if notes else ''} |")
        print(f"{c.name:34s} unit {dict((a, (s['slots'].get(a, '-'), round(moved[p][1]))) for a, p in s['unit'].items())} "
              f"hero {dict((a, round(moved[p][1])) for a, p in s['hero'].items())} "
              f"shown {dict((a, c.frames[a][0]) for a in s['unit'] if a in c.frames)}"
              + (f" MISSING {s['missing']}" if s["missing"] else "") + (f" UNCOVERED {s['uncovered']}" if s["uncovered"] else ""))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "IDLES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written to {OUTPUT / 'IDLES.md'}")


if __name__ == "__main__":
    main()
