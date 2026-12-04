"""Every sprite file of the official event mods against today's game.

For each .sld / .smx under input_data/9_event_mods/events/<event>/official it prints:

* the frames in the mod's file;
* what the game's data file wants for the graphic of that file name
  (frames per direction x directions) - the game shows frame
  direction x frames-per-direction + step, so a file with another layout
  shows wrong directions;
* the frames in the game's own file of that name;
* how close the mod's pictures are to the game's (overlap of the shapes), to
  tell a recolour of the game's art from new art.

Flags:
  LAYOUT     the file's frame count is neither frames x directions nor one more
  NOT_IN_DAT no graphic in the data file uses this file name: never shown
  NO_GAME    the game ships no file of this name (the mod fills an empty slot)

After each mod it lists the files of the same unit that the game uses (they
are in the data file and the game has them) but the mod does not replace:
there the unit shows its plain look.

Run on super from new_mandala/mandala (needs data/game with the game's files
and empires2_x2_p1.dat; game_listing.txt next to this script):
    .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/dat_check.py [event text]
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / "smx-converter"))
sys.path.insert(0, str(ROOT / "mandala"))
sys.path.insert(0, str(HERE))

import smxconv  # noqa: E402
from mandala import genie  # noqa: E402
from compare import frame_pair  # noqa: E402

MODS = ROOT / "input_data" / "9_event_mods" / "events"
GAME = HERE / "data" / "game"
_DAT = None


def dat():
    global _DAT
    if _DAT is None:
        _DAT = genie.load(GAME / "empires2_x2_p1.dat")
    return _DAT


def wanted(stem_x1: str):
    """[(name, frames, angles)] of the graphics that use this file name."""
    return [(g.name, g.frames, g.angles) for g in genie.graphics(dat(), stem_x1)]


def base(stem: str) -> str:
    """u_cav_knight_idleA_x2 -> u_cav_knight_idleA_x1 (the name the data file holds)."""
    return stem[:-3] + "_x1" if stem.lower().endswith(("_x1", "_x2")) else stem


def one(path_text: str) -> dict:
    path = Path(path_text)
    out = {"file": path.name, "flags": []}
    try:
        sprite = smxconv.read_sprite(path)
        out["frames"] = len(sprite.frames)
    except Exception as error:
        out["frames"] = None
        out["error"] = str(error)[-80:]
        sprite = None
    graphics = wanted(base(path.stem))
    out["dat"] = graphics
    if not graphics:
        out["flags"].append("NOT_IN_DAT")
    elif out["frames"] is not None:
        if not any(out["frames"] in (f * a, f * a + 1) for _n, f, a in graphics):
            out["flags"].append("LAYOUT")
    game = None
    for candidate in GAME.iterdir():
        if candidate.name.lower() == path.stem.lower() + ".sld":
            game = candidate
            break
    if game is None:
        out["flags"].append("NO_GAME")
    else:
        try:
            g = smxconv.read_sprite(game)
            out["game_frames"] = len(g.frames)
            if sprite is not None:
                n = min(len(g.frames), len(sprite.frames))
                step = max(1, n // 40)
                out["game_overlap"] = float(np.mean([frame_pair(g.frames[i], sprite.frames[i])["iou"] for i in range(0, n, step)]))
        except Exception as error:
            out["game_error"] = str(error)[-60:]
    return out


def siblings(mod_stems: set) -> list:
    """Game files of the same units that are in the data file but not in the mod."""
    listing = [line.split("\t")[1].strip() for line in (HERE / "game_listing.txt").read_text().splitlines() if "\t" in line]
    prefixes = set()
    for s in mod_stems:
        parts = s.split("_")
        if parts[-1] in ("x1", "x2"):
            parts = parts[:-1]
        if len(parts) > 3:
            prefixes.add("_".join(parts[:-1]) + "_")
    missing = []
    for name in listing:
        low = name.lower()
        if not low.endswith("_x1.sld"):
            continue
        stem = low[:-4]
        if stem in mod_stems or not any(low.startswith(p) and "_" not in low[len(p):-7] for p in prefixes):
            continue
        graphics = wanted(name[:-4])
        if graphics:
            missing.append("%s (%s)" % (name[:-7], graphics[0][0]))
    return missing


def main():
    only = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    jobs = []
    for event in sorted(p for p in MODS.iterdir() if p.is_dir()):
        official = event / "official"
        if not official.is_dir() or (only and only not in event.name.lower()):
            continue
        for mod in sorted(d for d in official.iterdir() if d.is_dir()):
            files = sorted(p for p in mod.rglob("*") if p.suffix.lower() in (".sld", ".smx"))
            if files:
                jobs.append((event.name, mod.name, files))
    flat = [str(p) for _e, _m, files in jobs for p in files]
    with ProcessPoolExecutor(24) as pool:
        results = dict(zip(flat, pool.map(one, flat, chunksize=2)))
    for event, mod, files in jobs:
        print()
        print("## %s | %s" % (event, mod))
        for p in files:
            r = results[str(p)]
            wants = "; ".join("%s %dx%d" % g for g in r["dat"]) or "-"
            print("   %-46s frames %5s | data file: %-44s | game file %5s | like the game %s | %s" % (
                r["file"], r["frames"] if r["frames"] is not None else "?", wants[:44], r.get("game_frames", "-"),
                "%.2f" % r["game_overlap"] if "game_overlap" in r else "-", " ".join(r["flags"]) or "ok"))
            if "error" in r:
                print("      could not read: %s" % r["error"])
        miss = siblings({p.stem.lower() for p in files})
        if miss:
            print("   not replaced, but used by the game: " + ", ".join(miss))


if __name__ == "__main__":
    main()
