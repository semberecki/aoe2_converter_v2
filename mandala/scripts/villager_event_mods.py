r"""The Villager Event mods (Herdable Stew, Boar Banquet, Boxer Villagers) on the game's current files.

    .venv\Scripts\python.exe scripts\villager_event_mods.py collect     (on the PC with the game)
    .venv/bin/python scripts/villager_event_mods.py                     (anywhere, e.g. on super)

`collect` copies the game's files the mods stand in for, and its data file,
into input/game/17_villager_event, so that the mods can be built where the game is not
installed.

The three mods of the 2022 villager event exist as official SLD mods by AoE
Official (60286 Herdable Stew, 60287 Boar Banquet, 60285 Boxer Villagers, in
input/mods_official/2022_05_Villager_Vacation/official); Zetnus' SMX versions are
beside them in .../zetnus, the SLD files made from them in 2024 in
input/mods_mine. What each mod changes, found by comparing its frames
with the game's:

* Herdable Stew: a herdable's death is the game's own, except that the last
  frame of every direction is a pot of stew (one picture for every direction
  and animal; the sheep's is coloured a little differently); its decay is
  that pot emptying and sinking away, one decay shared by all animals with as
  many frames a direction (30, 45 or 60). The official goat and goose decays
  begin with a frame too many, so that in the game every direction but the
  first would start with an empty frame: that frame is left out.
* Boar Banquet: a roast boar on a platter that turns with the boar, and its
  decay. The official boar death is that platter in every frame - the boar
  does not fall - so the game's dying boar is kept, with the platter as the
  last frame of every direction, as the stew does (and as Zetnus' version
  did). The official deathB / decayB files are left out: the game's data
  names no such graphics.
* Boxer Villagers: the villager's attack is a boxing animation of its own,
  which the game has nothing of; the official files are copied as they are.

The golden sheep and Alfred the alpaca, which "[sempire] animal icons" puts in
place of the sheep and the two llamas, die as themselves before the pot (STAND_INS),
so the stew goes with that mod: the stew stands above it in the mod list and
wins the files both have (the sheep's and the llamas' deaths and decays).

So the stew and the banquet are built from the game's SLD files and the
official ones, every frame taken over block for block (nothing is packed
anew). Animals the game has today and the official mods had not get the same:
the herdables argali, capybara, the three chickens and the white llama; the
tapir and the javelina get the platter, and so do the elk, the walrus, the
rhino and the elephant (the user, 2026-12-06). Every file keeps the game's
number of frames, checked against its data file: the rhino's and the
elephant's decays have 60 frames a direction to the platter's 30, so there
every frame of the platter's decay is written twice.

Written to OUTPUT, one folder per mod, named as the 2024 folders in
input/mods_mine, each with the official mod's info.json and thumbnail and its
SLD files in resources/_common/drs/graphics.
"""
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from mandala import genie, sld, workers

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
# the official mods, among the event mods
SOURCE = PROJECT.parent / "input" / "mods_official" / "2022_05_Villager_Vacation" / "official"
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common")
# the game's files that are needed, as `collect` copies them
GAME = PROJECT.parent / "input" / "game" / "17_villager_event"
# the game's data: how many frames a direction each animation has (checked against the files;
# without it the files' own count is taken)
DATA = GAME / "empires2_x2_p1.dat"
OUTPUT = PROJECT.parent / "output" / "17_villager_event"
# the mods to write (folder names) and the official mods, in SOURCE, they are made from
STEW = "[sempire] sld 94072_Villager Event - Herdable Stew"
BANQUET = "[sempire] sld 94070_Villager Event - Boar Banquet"
BOXERS = "[sempire] sld 94071_Villager Event - Boxer Villagers"
OFFICIAL = {STEW: "60286_[Villager] Herdable Stew",
            BANQUET: "60287_[Villager] Boar Banquet",
            BOXERS: "60285_[Villager] Boxer Villagers"}
# the game's herdables (a_herd_<name>_death...) that get the stew
HERDABLES = ["argali", "buffalo", "capybara", "chicken_black", "chicken_brown", "chicken_white",
             "cow_black", "cow_blackandwhite", "cow_brown", "cow_brownandwhite", "goat", "goose",
             "llama", "llama_white", "pig", "sheep", "turkey"]
# herdables that "[sempire] animal icons" shows as other animals: their death is that animal's,
# with the pot as the last frame of every direction, so that both mods can be on together
# (the stew above the icons in the mod list); {} for the stew on the game's animals only.
# (herdable, resolution): the death file whose frames come before the pot
SPECIAL = PROJECT.parent / "input" / "mods_official" / "2022_08_Dress_to_Impress" / "official" / "96732_[DressToImpress] Golden Sheep"
STAND_INS = {
    ("sheep", "x1"): SPECIAL / "resources" / "_common" / "drs" / "graphics" / "a_herd_sheep_deathA_x1.sld",
    ("sheep", "x2"): SPECIAL / "resources" / "_common" / "drs" / "graphics" / "a_herd_sheep_deathA_x2.sld",
    # Alfred the alpaca, given the llama's frames by stand_in_animals.py (x2 only, as in the icons mod)
    ("llama", "x2"): PROJECT.parent / "output" / "05_animals" / "stand_ins" / "alfred" / "a_herd_llama_deathA_x2.sld",
    ("llama_white", "x2"): (PROJECT.parent / "output" / "05_animals" / "stand_ins" / "alfred_white"
                            / "a_herd_llama_white_deathA_x2.sld"),
}
# the hunted animals (a_hunt_<name>_...) that get the boar's platter
ROASTED = ["boar", "tapir", "javelina", "elk", "walrus", "rhino", "elephant"]
BOXING = ["u_vil_male_villager_attackA", "u_vil_female_villager_attackA"]
RESOLUTIONS = ("x1", "x2")
OVERWRITE = True
WORKERS = None              # processes; None: as many as usual (one file each)
# -------------------------------------------------------------------------

DIRECTIONS = 16
# for an animal the official stew does not have: the official files its pot (the last frames
# of a death) and its decay come from, the decay by the number of frames a direction
POT_PICTURE = "a_herd_cow_brown_deathA"
POT_DECAY = {30: "a_herd_cow_brown_decayA", 45: "a_herd_turkey_decayA", 60: "a_herd_goat_decayA"}
PLATTER = "a_hunt_boar_deathA"
PLATTER_DECAY = "a_hunt_boar_decayA"
# official files with frames before their first direction, and how many
LEADING = {"a_herd_goat_decayA": 1, "a_herd_goose_decayA": 1}


def official(mod: str, name: str, resolution: str) -> Path:
    return SOURCE / OFFICIAL[mod] / "resources" / "_common" / "drs" / "graphics" / f"{name}_{resolution}.sld"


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
    game: Path                  # the game's file it stands in for (a death: or a stand-in's)
    per: int                    # frames a direction, as the game shows them
    source: Path                # the official file: the pot or platter, the decay, the boxer
    leading: int = 0            # frames of ``source`` before its first direction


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


def _own_or(mod: str, own: str, other: str, resolution: str) -> Path:
    """The official file named after the animal itself if the mod has one, else ``other``."""
    path = official(mod, own, resolution)
    return path if path.is_file() else official(mod, other, resolution)


def jobs(data: Optional[bytes]) -> List[Job]:
    out: List[Job] = []
    graphics = Path("resources") / "_common" / "drs" / "graphics"
    for resolution in RESOLUTIONS:
        for animal in HERDABLES:
            death = game_file("a_herd", animal, "death", resolution)
            decay = game_file("a_herd", animal, "decay", resolution)
            decay_per = frames_a_direction(data, decay)
            if decay_per not in POT_DECAY:
                raise ValueError(f"{decay.name}: no decay of the pot with {decay_per} frames a direction")
            # the frames before the pot: the game's, or the stand-in animal's
            falls = STAND_INS.get((animal, resolution), death)
            if falls.name != death.name:
                raise ValueError(f"{falls} cannot stand in for {death.name}")
            per = frames_a_direction(data, falls)
            # the one frame some files have after the last direction does not count (the game's
            # white llama has it, Alfred has not)
            if per != frames_a_direction(data, death):
                raise ValueError(f"{falls}: not as many frames as the game's {death.name}")
            out.append(Job("death", OUTPUT / STEW / graphics / death.name, falls, per,
                           _own_or(STEW, f"a_herd_{animal}_deathA", POT_PICTURE, resolution)))
            source = _own_or(STEW, f"a_herd_{animal}_decayA", POT_DECAY[decay_per], resolution)
            out.append(Job("decay", OUTPUT / STEW / graphics / decay.name, decay, decay_per, source,
                           LEADING.get(source.stem[:-3], 0)))
        for animal in ROASTED:
            death = game_file("a_hunt", animal, "death", resolution)
            decay = game_file("a_hunt", animal, "decay", resolution)
            out.append(Job("death", OUTPUT / BANQUET / graphics / death.name, death,
                           frames_a_direction(data, death), official(BANQUET, PLATTER, resolution)))
            out.append(Job("decay", OUTPUT / BANQUET / graphics / decay.name, decay,
                           frames_a_direction(data, decay), official(BANQUET, PLATTER_DECAY, resolution),
                           LEADING.get(PLATTER_DECAY, 0)))
        for name in BOXING:
            game = GAME / f"{name}_{resolution}.sld"
            out.append(Job("boxer", OUTPUT / BOXERS / graphics / game.name, game,
                           frames_a_direction(data, game), official(BOXERS, name, resolution)))
    return out


# ---------------------------------------------------------------- one file

def build(job: Job) -> str:
    started = time.perf_counter()
    if job.kind == "boxer":
        count, game_count = sld.frame_count(job.source), sld.frame_count(job.game)
        if count != game_count:
            raise ValueError(f"{job.source.name}: {count} frames, the game's file {game_count}")
        if job.target.exists() and not OVERWRITE:
            raise FileExistsError(f"{job.target} exists - nothing was written")
        job.target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(job.source, job.target)
        return (f"  {job.target.name:42s} {count:4d} frames, copied from {job.source.parents[4].name}, "
                f"{time.perf_counter() - started:5.1f} s")
    source = sld.read_stored(job.source)[job.leading:]
    source_per = len(source) // DIRECTIONS
    game = sld.read_stored(job.game)
    if job.kind == "death":
        # the game's frames, the official picture as the last of every direction
        frames = []
        for d in range(DIRECTIONS):
            frames += game[d * job.per:(d + 1) * job.per - 1]
            frames.append(source[d * source_per + source_per - 1])
        frames += game[DIRECTIONS * job.per:]           # what follows the last direction
    else:
        if job.per != source_per and job.per % source_per == 0 and len(source) >= DIRECTIONS * source_per:
            # the game's decay has a whole number of times as many frames (the rhino's and the
            # elephant's 60 to the platter's 30): every frame that many times, so it lasts as long
            times = job.per // source_per
            source = ([frame for frame in source[:DIRECTIONS * source_per] for _ in range(times)]
                      + source[DIRECTIONS * source_per:])
            source_per = job.per
        if source_per != job.per:
            raise ValueError(f"{job.source.name}: {source_per} frames a direction, the game's "
                             f"{job.game.name} {job.per}")
        empty = [d for d in range(DIRECTIONS) if not source[d * job.per].alpha.any()]
        if empty:
            raise ValueError(f"{job.source.name}: directions {empty} begin with an empty frame - "
                             f"are its directions shifted (LEADING)?")
        frames = source[:DIRECTIONS * job.per]
        extra = len(game) - DIRECTIONS * job.per        # as many frames after the last direction
        frames += (source[DIRECTIONS * job.per:] + [source[-1]] * extra)[:extra]
    written = sld.write_frames(job.target, frames, overwrite=OVERWRITE)
    return (f"  {job.target.name:42s} {written.frames:4d} frames, "
            f"{written.packed_anew:6,} of {written.blocks:7,} blocks packed, "
            f"{time.perf_counter() - started:5.1f} s")


def main():
    if sys.argv[1:] == ["collect"]:
        collect()
        return
    started = time.perf_counter()
    data = genie.load(DATA) if DATA.is_file() else None
    if data is None:
        print(f"{DATA} not found: the frames a direction are taken from the files")
    todo = jobs(data)
    for mod, source in OFFICIAL.items():
        folder = OUTPUT / mod
        folder.mkdir(parents=True, exist_ok=True)
        for name in ("info.json", "thumbnail.jpg"):
            shutil.copy2(SOURCE / source / name, folder / name)
    with ProcessPoolExecutor(max_workers=WORKERS or workers.usual()) as pool:
        for line in pool.map(build, todo):
            print(line)
    print(f"{len(todo)} files in {OUTPUT} in {time.perf_counter() - started:.1f} s")


if __name__ == "__main__":
    main()
