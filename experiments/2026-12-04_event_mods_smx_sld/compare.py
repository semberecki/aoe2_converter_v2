"""Official SLD event mods against the older SMX copies, frame by frame.

input_data/9_event_mods/events/<event>/official holds the game team's event mods and
<event>/zetnus (or another author's folder) the copies made at the time of
each event. For 2020-2022 the copies are SMX and the official mods SLD.
This script pairs the mods of the two sides by their file names and, for
every graphics file both have in different formats, compares:

* the number of frames in the SMX, the SLD and the game's own file today;
* per frame, with both laid on their anchor: the shape (overlap of the two
  pictures), the colour where they overlap, where the picture sits, and how
  much shadow and player colour each has.

It writes data/compare.json (everything) and data/compare.txt (one line per
file, with flags). Flags:

  FRAMES_SMX_SLD   the two have a different number of frames
  FRAMES_SLD_GAME  the official SLD and the game's file differ in frames
  FRAMES_SMX_GAME  the SMX and the game's file differ in frames
  SHAPE            the pictures overlap less than 90% on average
  SHIFT            the picture sits more than 2 px elsewhere on average
  COLOUR           mean colour difference above 12 (of 255) where they overlap
  SHADOW           one has less than half the other's shadow
  PLAYER           one has less than half the other's player colour
  NO_GAME          the game has no file of this name
  ONLY_OFFICIAL / ONLY_OTHER   a file only one side has (listed per pair)

Run on super, from new_mandala/mandala:
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/compare.py [workers]
It needs input_data/9_event_mods/events, smx-converter and data/game (the game's files
named in game_wanted.txt, copied from the PC).
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # new_mandala
sys.path.insert(0, str(ROOT.parent / "smx-converter"))

import smxconv  # noqa: E402

MODS = ROOT / "input_data" / "9_event_mods" / "events"
GAME = HERE / "data" / "game"
SPRITES = (".smx", ".sld")


def sprite_files(mod: Path) -> dict:
    """{lower-case stem: path} of the graphics files of one mod."""
    found = {}
    for path in mod.rglob("*"):
        if path.suffix.lower() in SPRITES and path.is_file():
            found[path.stem.lower()] = path
    return found


def pairs() -> list:
    """(event, official mod, other side, other mod) for mods sharing file names."""
    out = []
    for event in sorted(p for p in MODS.iterdir() if p.is_dir()):
        official = event / "official"
        if not official.is_dir():
            continue
        others = [d for d in sorted(event.iterdir()) if d.is_dir() and d.name != "official"]
        for off in sorted(d for d in official.iterdir() if d.is_dir()):
            mine = sprite_files(off)
            if not mine:
                continue
            # every mod of the other side that shares a file name (a copy may be
            # split over several folders, as the 2019 winter mod is)
            for side in others:
                for mod in sorted(d for d in side.iterdir() if d.is_dir()):
                    if set(mine) & set(sprite_files(mod)):
                        out.append((event.name, off, side.name, mod))
    return out


_GAME_INDEX = None


def game_index() -> dict:
    global _GAME_INDEX
    if _GAME_INDEX is None:
        _GAME_INDEX = {p.name.lower(): p for p in GAME.iterdir()} if GAME.is_dir() else {}
    return _GAME_INDEX


def box(mask: np.ndarray, ax: int, ay: int):
    """Bounding box of a mask relative to the anchor, or None."""
    rows = np.flatnonzero(mask.any(axis=1))
    if len(rows) == 0:
        return None
    cols = np.flatnonzero(mask.any(axis=0))
    return (int(cols[0]) - ax, int(rows[0]) - ay, int(cols[-1]) + 1 - ax, int(rows[-1]) + 1 - ay)


def laid(frames, bounds):
    """Each frame's layers on one canvas: bounds = (x0, y0, x1, y1) around the anchor."""
    x0, y0, x1, y1 = bounds
    out = []
    for f in frames:
        h, w = y1 - y0, x1 - x0
        rgb = np.zeros((h, w, 3), np.int16)
        alpha = np.zeros((h, w), bool)
        shadow = np.zeros((h, w), np.uint8)
        player = np.zeros((h, w), np.uint8)
        ox, oy = -f.anchor_x - x0, -f.anchor_y - y0
        sl = (slice(oy, oy + f.height), slice(ox, ox + f.width))
        rgb[sl] = f.rgb
        alpha[sl] = f.alpha
        if f.shadow is not None:
            shadow[sl] = f.shadow
        if f.player is not None:
            player[sl] = f.player
        out.append((rgb, alpha, shadow, player))
    return out


def frame_bounds(frames):
    x0 = min(-f.anchor_x for f in frames)
    y0 = min(-f.anchor_y for f in frames)
    x1 = max(f.width - f.anchor_x for f in frames)
    y1 = max(f.height - f.anchor_y for f in frames)
    return x0, y0, x1, y1


def frame_pair(a, b) -> dict:
    """Numbers for one frame of the SMX (a) against the SLD (b)."""
    (rgb_a, al_a, sh_a, pl_a), (rgb_b, al_b, sh_b, pl_b) = laid((a, b), frame_bounds((a, b)))
    both = al_a & al_b
    either = al_a | al_b
    out = {
        "iou": float(both.sum() / either.sum()) if either.any() else 1.0,
        "colour": float(np.abs(rgb_a[both] - rgb_b[both]).mean()) if both.any() else 0.0,
        "pixels": (int(al_a.sum()), int(al_b.sum())),
        "shadow": (int((sh_a > 0).sum()), int((sh_b > 0).sum())),
        "player": (int((pl_a > 0).sum()), int((pl_b > 0).sum())),
    }
    ba, bb = box(al_a, 0, 0), box(al_b, 0, 0)
    if ba and bb:
        out["shift"] = ((bb[0] + bb[2] - ba[0] - ba[2]) / 2.0, (bb[1] + bb[3] - ba[1] - ba[3]) / 2.0)
    else:
        out["shift"] = None
    return out


def one_file(job) -> dict:
    stem, smx_path, sld_path = job
    res = {"stem": stem, "flags": []}
    try:
        smx = smxconv.read_sprite(smx_path)
        sld = smxconv.read_sprite(sld_path)
    except Exception as error:                                   # an unreadable file is a finding
        res["error"] = "%s: %s" % (type(error).__name__, error)
        res["flags"].append("UNREADABLE")
        return res
    n_smx, n_sld = len(smx.frames), len(sld.frames)
    res["frames"] = {"smx": n_smx, "sld": n_sld}
    game_path = game_index().get(stem + ".sld")
    game = None
    if game_path is None:
        res["flags"].append("NO_GAME")
    else:
        try:
            game = smxconv.read_sprite(game_path)
            res["frames"]["game"] = len(game.frames)
        except Exception as error:
            res["game_error"] = str(error)
    if n_smx != n_sld:
        res["flags"].append("FRAMES_SMX_SLD")
    if game is not None:
        if len(game.frames) != n_sld:
            res["flags"].append("FRAMES_SLD_GAME")
        if len(game.frames) != n_smx:
            res["flags"].append("FRAMES_SMX_GAME")
    per = []
    game_iou = []
    for i in range(min(n_smx, n_sld)):
        a, b = smx.frames[i], sld.frames[i]
        per.append(frame_pair(a, b))
        if game is not None and i < len(game.frames):
            game_iou.append(frame_pair(game.frames[i], b)["iou"])
    if per:
        iou = [p["iou"] for p in per]
        col = [p["colour"] for p in per]
        shifts = [p["shift"] for p in per if p["shift"]]
        res["iou_mean"], res["iou_min"] = float(np.mean(iou)), float(np.min(iou))
        res["iou_min_frame"] = int(np.argmin(iou))
        res["colour_mean"] = float(np.mean(col))
        if shifts:
            res["shift_mean"] = (float(np.mean([s[0] for s in shifts])), float(np.mean([s[1] for s in shifts])))
        for key in ("pixels", "shadow", "player"):
            res[key] = (int(sum(p[key][0] for p in per)), int(sum(p[key][1] for p in per)))
        empty = [i for i, p in enumerate(per) if (p["pixels"][0] == 0) != (p["pixels"][1] == 0)]
        if empty:
            res["empty_in_one"] = empty[:20]
        if res["iou_mean"] < 0.9:
            res["flags"].append("SHAPE")
        if "shift_mean" in res and max(abs(v) for v in res["shift_mean"]) > 2:
            res["flags"].append("SHIFT")
        if res["colour_mean"] > 12:
            res["flags"].append("COLOUR")
        for key, flag in (("shadow", "SHADOW"), ("player", "PLAYER")):
            lo, hi = sorted(res[key])
            if hi > 200 and lo < hi / 2:
                res["flags"].append(flag)
    if game_iou:
        res["sld_game_iou"] = float(np.mean(game_iou))      # 1.0: the mod is the game's own picture
    damage = lambda sprite: any(f.damage is not None or f.damage_smx is not None for f in sprite.frames[:3])
    res["damage"] = {"smx": bool(damage(smx)), "sld": bool(damage(sld))}
    return res


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    report, jobs = [], []
    for event, off, side, oth in pairs():
        mine, theirs = sprite_files(off), sprite_files(oth)
        entry = {"event": event, "official": off.name, "side": side, "other": oth.name,
                 "only_official": sorted(p.name for s, p in mine.items() if s not in theirs),
                 "only_other": sorted(p.name for s, p in theirs.items() if s not in mine),
                 "same_format": 0, "files": []}
        for stem in sorted(set(mine) & set(theirs)):
            a, b = theirs[stem], mine[stem]
            if a.suffix.lower() == b.suffix.lower():
                entry["same_format"] += 1
                continue
            smx_path, sld_path = (a, b) if a.suffix.lower() == ".smx" else (b, a)
            jobs.append((len(report), (stem, str(smx_path), str(sld_path))))
        report.append(entry)
    with ProcessPoolExecutor(workers) as pool:
        for (index, _job), result in zip(jobs, pool.map(one_file, [j for _, j in jobs], chunksize=1)):
            report[index]["files"].append(result)
    out = HERE / "data"
    out.mkdir(exist_ok=True)
    (out / "compare.json").write_text(json.dumps(report, indent=1))
    lines = []
    for entry in report:
        if not entry["files"] and not entry["only_official"] and not entry["only_other"]:
            continue
        lines.append("")
        lines.append("## %s | %s  <->  %s/%s" % (entry["event"], entry["official"], entry["side"], entry["other"]))
        if entry["same_format"]:
            lines.append("   %d file(s) in the same format on both sides (not compared here)" % entry["same_format"])
        if entry["only_official"]:
            lines.append("   ONLY_OFFICIAL: " + ", ".join(entry["only_official"]))
        if entry["only_other"]:
            lines.append("   ONLY_OTHER: " + ", ".join(entry["only_other"]))
        for f in entry["files"]:
            if "error" in f:
                lines.append("   %-42s UNREADABLE %s" % (f["stem"], f["error"]))
                continue
            fr = f["frames"]
            lines.append("   %-42s frames smx %4d sld %4d game %4s | overlap %.3f (min %.3f at %d) colour %5.1f shift %s | "
                         "shadow %s player %s | sld=game %s | %s" % (
                             f["stem"], fr["smx"], fr["sld"], fr.get("game", "-"),
                             f.get("iou_mean", -1), f.get("iou_min", -1), f.get("iou_min_frame", -1),
                             f.get("colour_mean", -1),
                             "(%.1f,%.1f)" % f["shift_mean"] if "shift_mean" in f else "-",
                             f.get("shadow"), f.get("player"),
                             "%.3f" % f["sld_game_iou"] if "sld_game_iou" in f else "-",
                             " ".join(f["flags"]) or "ok"))
    (out / "compare.txt").write_text("\n".join(lines) + "\n")
    flagged = sum(1 for e in report for f in e["files"] if f["flags"])
    total = sum(len(e["files"]) for e in report)
    print("%d pairs of mods, %d files compared, %d with flags" % (len(report), total, flagged))


if __name__ == "__main__":
    main()
