r"""Zetnus' Villager Event mods of 2022 (input_data/stew), rebuilt on the game's current files.

    .venv\Scripts\python.exe scripts\villager_event_mods.py collect     (on the PC with the game)
    .venv/bin/python scripts/villager_event_mods.py                     (anywhere, e.g. on super)

`collect` copies the game's files the mods stand in for, and its data file,
into input_data/stew/game, so that the mods can be built where the game is not
installed.

The three mods came out as SMX files only (palette pictures); the folders in
input_data/stew hold them in `graphics/smx` beside SLD files made from them in
2024. What each mod changes, found by comparing its frames with the game's:

* Herdable Stew: a herdable's death is the game's own, except that the last
  frame of every direction is a pot of stew; its decay is that pot emptying
  and sinking away. The pot is one picture, the same in every direction and
  for every animal; its decay exists with 30, 45 and 60 frames a direction.
* Boar Banquet: the boar's death is the game's, with a roast boar on a platter
  as the last frame of every direction (the platter turns with the boar), and
  the decay is that platter going.
* Boxer Villagers: the villager's attack is a boxing animation of its own,
  which the game has nothing of. It also exists as an official SLD mod
  ("[Villager] Boxer Villagers", 60285, by AoE Official): the same frames, but
  made from the renders, not from the palette.

So the first two are rebuilt from the game's SLD files - every frame up to the
last of a direction is the game's, taken over block for block - with the pot
and the platter from the mod's SMX files, recoloured to the game's look
(mandala/recolour.py, learned on the mod's own animal frames against the
game's). Animals the game has today and the mod had not get the same: the
herdables argali, capybara, the three chickens and the white llama; the tapir
(which the 2024 folder gave the boar's dying) and the javelina get the
platter. The boxing villagers are the official mod's SLD files, copied as they
are once their frame counts are checked against the game's attacks.

Written to OUTPUT, one folder per mod, named as the folders in input_data/stew,
each with the mod's info.json and thumbnail (the boxers': the official mod's)
and its SLD files in resources/_common/drs/graphics.
"""
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from mandala import genie, sld, workers
from mandala.recolour import ColourMatch, pixel_pairs

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "stew"
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common")
GAME = SOURCE / "game"      # the game's files that are needed, as `collect` copies them
# the game's data: how many frames a direction each animation has (checked against the files;
# without it the files' own count is taken)
DATA = GAME / "empires2_x2_p1.dat"
OUTPUT = PROJECT.parent / "output" / "villager_event"
STEW = "[sempire] sld 94072_Villager Event - Herdable Stew"
BANQUET = "[sempire] sld 94070_Villager Event - Boar Banquet"
BOXERS = "[sempire] sld 94071_Villager Event - Boxer Villagers"
# the official SLD version of the boxers, in SOURCE: its files are what BOXERS gets
OFFICIAL_BOXERS = "60285_[Villager] Boxer Villagers"
# the game's herdables (a_herd_<name>_death...) that get the stew
HERDABLES = ["argali", "buffalo", "capybara", "chicken_black", "chicken_brown", "chicken_white",
             "cow_black", "cow_blackandwhite", "cow_brown", "cow_brownandwhite", "goat", "goose",
             "llama", "llama_white", "pig", "sheep", "turkey"]
# the hunted animals (a_hunt_<name>_...) that get the boar's platter
ROASTED = ["boar", "tapir", "javelina"]
BOXING = ["u_vil_male_villager_attackA", "u_vil_female_villager_attackA"]
RESOLUTIONS = ("x1", "x2")
RECOLOUR = True             # pot and platter coloured like the game's sprites; False: as the mod has them
OVERWRITE = True
WORKERS = None              # processes; None: as many as usual (one file each)
# -------------------------------------------------------------------------

DIRECTIONS = 16
# the mod's files the pot comes from: its picture (the last frame of a death) and its decay,
# by the number of frames a direction
POT_PICTURE = "a_herd_cow_brown_deathA"
POT_DECAY = {30: "a_herd_cow_brown_decayA", 45: "a_herd_turkey_decayA", 60: "a_herd_goat_decayA"}
# the mod's animals with the game's frames before their last, to learn the colours from
LEARN_FROM = [("a_herd_" + name + "_deathA", STEW) for name in
              ("buffalo", "cow_black", "cow_blackandwhite", "cow_brown", "cow_brownandwhite", "goat",
               "goose", "llama", "pig", "sheep", "turkey")] + [("a_hunt_boar_deathA", BANQUET)]


def mod_smx(mod: str, name: str, resolution: str) -> Path:
    return SOURCE / mod / "resources" / "_common" / "drs" / "graphics" / "smx" / f"{name}_{resolution}.smx"


def mod_sld(mod: str, name: str, resolution: str) -> Path:
    return SOURCE / mod / "resources" / "_common" / "drs" / "graphics" / f"{name}_{resolution}.sld"


def game_file(prefix: str, animal: str, kind: str, resolution: str, folder: Path = GAME) -> Path:
    """The game's file of an animal's death or decay (``deathA``, or ``death`` for the argali)."""
    for letter in ("A", ""):
        path = folder / f"{prefix}_{animal}_{kind}{letter}_{resolution}.sld"
        if path.is_file():
            return path
    raise FileNotFoundError(f"{folder} has no {prefix}_{animal}_{kind}A_{resolution}.sld")


def collect():
    """Copy the game's files that are needed into GAME (those not there yet, or changed)."""
    graphics = INSTALL / "drs" / "graphics"
    wanted = [INSTALL / "dat" / DATA.name]
    for resolution in RESOLUTIONS:
        for prefix, animals in (("a_herd", HERDABLES), ("a_hunt", ROASTED)):
            for animal in animals:
                for kind in ("death", "decay"):
                    wanted.append(game_file(prefix, animal, kind, resolution, graphics))
        wanted += [graphics / f"{name}_{resolution}.sld" for name in BOXING]
    wanted += [graphics / f"{name}_x2.sld" for name, _mod in LEARN_FROM]
    wanted = list(dict.fromkeys(wanted))
    GAME.mkdir(parents=True, exist_ok=True)
    copied = 0
    for path in wanted:
        target = GAME / path.name
        if not target.exists() or target.stat().st_size != path.stat().st_size:
            shutil.copy2(path, target)
            copied += 1
    print(f"{copied} of {len(wanted)} files copied to {GAME}")


@dataclass(frozen=True)
class Job:
    kind: str                   # "death", "decay" or "boxer"
    target: Path
    game: Optional[Path]        # the game's file it stands in for
    per: int                    # frames a direction, as the game shows them
    mod: Optional[Path]         # the mod's SMX that gives the pot or the platter; the official boxer SLD
    by_direction: bool          # the mod's picture differs between directions (platter)


def frames_a_direction(data: Optional[bytes], path: Path) -> int:
    """How many frames a direction the game shows of a file; checked against the file."""
    count = sld.frame_count(path)
    per = count // DIRECTIONS
    if data is not None:
        name = path.stem[:-2] + "x1"        # the data names the x1 file only
        found = {g.frames for g in genie.graphics(data, name)}
        if len(found) != 1:
            raise ValueError(f"{name}: the game's data gives {sorted(found) or 'no'} frames a direction")
        per = found.pop()
    if count not in (DIRECTIONS * per, DIRECTIONS * per + 1):
        raise ValueError(f"{path.name}: {count} frames, not {DIRECTIONS} x {per} (+1)")
    return per


def jobs(data: Optional[bytes]) -> List[Job]:
    out: List[Job] = []
    graphics = Path("resources") / "_common" / "drs" / "graphics"
    for resolution in RESOLUTIONS:
        for animal in HERDABLES:
            death = game_file("a_herd", animal, "death", resolution)
            decay = game_file("a_herd", animal, "decay", resolution)
            per = frames_a_direction(data, decay)
            if per not in POT_DECAY:
                raise ValueError(f"{decay.name}: no decay of the pot with {per} frames a direction")
            out.append(Job("death", OUTPUT / STEW / graphics / death.name, death,
                           frames_a_direction(data, death),
                           mod_smx(STEW, POT_PICTURE, resolution), False))
            out.append(Job("decay", OUTPUT / STEW / graphics / decay.name, decay, per,
                           mod_smx(STEW, POT_DECAY[per], resolution), False))
        for animal in ROASTED:
            death = game_file("a_hunt", animal, "death", resolution)
            decay = game_file("a_hunt", animal, "decay", resolution)
            out.append(Job("death", OUTPUT / BANQUET / graphics / death.name, death,
                           frames_a_direction(data, death),
                           mod_smx(BANQUET, "a_hunt_boar_deathA", resolution), True))
            out.append(Job("decay", OUTPUT / BANQUET / graphics / decay.name, decay,
                           frames_a_direction(data, decay),
                           mod_smx(BANQUET, "a_hunt_boar_decayA", resolution), True))
        for name in BOXING:
            game = GAME / f"{name}_{resolution}.sld"
            out.append(Job("boxer", OUTPUT / BOXERS / graphics / game.name, game,
                           frames_a_direction(data, game), mod_sld(OFFICIAL_BOXERS, name, resolution),
                           True))
    return out


# ---------------------------------------------------------------- learning the colours

def _pairs(name: str, mod: str) -> Tuple[np.ndarray, np.ndarray]:
    """The colours of one animal's frames before its last, in the mod and in the game (x2)."""
    game = sld.read_sprite_frames(GAME / f"{name}_x2.sld")
    old = sld.read_sprite_frames(mod_smx(mod, name, "x2"))
    per_game, per_old = len(game) // DIRECTIONS, len(old) // DIRECTIONS
    if per_game != per_old:
        raise ValueError(f"{name}: the game has {per_game} frames a direction, the mod {per_old}")
    pairs = [(d * per_game + k, d * per_old + k)
             for d in range(DIRECTIONS) for k in range(0, per_game - 1, 2)]
    return pixel_pairs(game, old, pairs, every=3)


def learn(pool) -> ColourMatch:
    found = list(pool.map(_pairs, *zip(*LEARN_FROM)))
    old = np.concatenate([o for o, _g in found])
    game = np.concatenate([g for _o, g in found])
    match = ColourMatch.learn(old, game)
    before = np.abs(old.astype(float) - game).mean()
    after = np.abs(match.colours(old).astype(float) - game).mean()
    print(f"colours learned from {len(LEARN_FROM)} animals, {len(old):,} pixels: mean difference "
          f"to the game {before:.1f} -> {after:.1f}")
    return match


# ---------------------------------------------------------------- one file

def build(job: Job, match: Optional[ColourMatch]) -> str:
    started = time.perf_counter()
    if job.kind == "boxer":
        count, game_count = sld.frame_count(job.mod), sld.frame_count(job.game)
        if count != game_count:
            raise ValueError(f"{job.mod.name}: {count} frames, the game's file {game_count}")
        if job.target.exists() and not OVERWRITE:
            raise FileExistsError(f"{job.target} exists - nothing was written")
        job.target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(job.mod, job.target)
        return (f"  {job.target.name:42s} {count:4d} frames, copied from {OFFICIAL_BOXERS}, "
                f"{time.perf_counter() - started:5.1f} s")
    mod = sld.read_sprite_frames(job.mod)
    mod_per = len(mod) // DIRECTIONS
    if match is not None:
        mod = [match.frame(f) for f in mod]
    game = sld.read_stored(job.game)
    if job.kind == "death":
        if job.by_direction and mod_per != job.per:
            raise ValueError(f"{job.mod.name}: {mod_per} frames a direction, the game's "
                             f"{job.game.name} {job.per}")
        frames = []
        for d in range(DIRECTIONS):
            frames += game[d * job.per:(d + 1) * job.per - 1]
            frames.append(mod[(d if job.by_direction else 0) * mod_per + mod_per - 1])
        frames += game[DIRECTIONS * job.per:]           # what follows the last direction
    else:
        if mod_per != job.per:
            raise ValueError(f"{job.mod.name}: {mod_per} frames a direction, the game's "
                             f"{job.game.name} {job.per}")
        frames = mod[:DIRECTIONS * job.per]
        extra = len(game) - DIRECTIONS * job.per
        frames += (mod[DIRECTIONS * job.per:] + [mod[-1]] * extra)[:extra]
    written = sld.write_frames(job.target, frames, overwrite=OVERWRITE)
    return (f"  {job.target.name:42s} {written.frames:4d} frames, "
            f"{written.packed_anew:6,} of {written.blocks:7,} blocks packed, "
            f"{time.perf_counter() - started:5.1f} s")


def _build(arguments):
    return build(*arguments)


def main():
    if sys.argv[1:] == ["collect"]:
        collect()
        return
    started = time.perf_counter()
    data = genie.load(DATA) if DATA.is_file() else None
    if data is None:
        print(f"{DATA} not found: the frames a direction are taken from the files")
    todo = jobs(data)
    for mod, source in ((STEW, STEW), (BANQUET, BANQUET), (BOXERS, OFFICIAL_BOXERS)):
        folder = OUTPUT / mod
        folder.mkdir(parents=True, exist_ok=True)
        for name in ("info.json", "thumbnail.jpg"):
            shutil.copy2(SOURCE / source / name, folder / name)
    count = WORKERS or workers.usual()
    with ProcessPoolExecutor(max_workers=count) as pool:
        match = learn(pool) if RECOLOUR else None
        for line in pool.map(_build, [(job, match) for job in todo]):
            print(line)
    print(f"{len(todo)} files in {OUTPUT} in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
