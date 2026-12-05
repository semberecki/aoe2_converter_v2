r"""The third step: every topic numbered in the order it was developed.

    python number_topics.py            dry run: checks the table, renames nothing
    python number_topics.py --go       the renames, each written to data/moves_numbers.tsv
    python number_topics.py --undo     the renames of that log taken back

The user, on the flat list of topics: "add number based what was
chronologically developed", and on which folders: "both, same numbers, but do
not add numbers for input original mods". So

    output/<topic>        ->  output/<NN>_<topic>
    input/game/<topic>    ->  input/game/<NN>_<topic>     (the same number; 23 of the 31 have input)

and the mods in input/mods_others, mods_mine, mods_official and duplicates
keep their names.

The order is the earliest sign of each topic: the oldest file in its output
folder (topic_dates.py) or the first commit of its script (git log --reverse
--diff-filter=A -- mandala/scripts), whichever is earlier. Three places are a
call of mine, told to the user: priests before animals (the same run of
unit_icons.py); particle_mods before short_walls (its script was committed at
15:03, its oldest files that survived are a rebuild of 19:15); mod_map by its
script, not by the progress slides filed in its folder that morning.

A new topic gets the next number.
"""
import os
import sys
from pathlib import Path

import path_lengths

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # new_mandala
LOG = HERE / "data" / "moves_numbers.tsv"
SIDES = ("input/game", "output")

TOPICS = [                      # the earliest sign
    "mangonel",                 # 2026-11-29 11:49
    "town_center_dark",         # 2026-11-29 17:49
    "building_farms",           # 2026-11-29 21:06
    "priests",                  # 2026-11-29 21:28
    "animals",                  # 2026-11-29 21:28
    "mameluke",                 # 2026-11-29 22:16
    "panels",                   # 2026-11-30 08:08
    "mule_cart",                # 2026-11-30 08:52
    "berries",                  # 2026-11-30 09:31
    "units_as_heroes",          # 2026-11-30 10:45
    "foundations",              # 2026-11-30 11:38
    "palisade",                 # 2026-11-30 14:47
    "particle_mods",            # 2026-11-30 15:03 (commit)
    "short_walls",              # 2026-11-30 18:45
    "icon_highlighter",         # 2026-12-01 11:30
    "ui_mod",                   # 2026-12-01 16:00
    "villager_event",           # 2026-12-01 16:15
    "old_visual_mods",          # 2026-12-02 08:42
    "laser_arrows",             # 2026-12-02 09:02
    "small_ui_mods",            # 2026-12-02 09:05
    "loading_screen",           # 2026-12-02 09:11
    "fish_border",              # 2026-12-02 09:13
    "small_trees",              # 2026-12-02 09:29
    "sound_mods",               # 2026-12-02 10:50
    "no_more_plants",           # 2026-12-02 15:03
    "official_skins",           # 2026-12-02 15:23
    "grid_colours_minimap",     # 2026-12-02 15:33
    "short_tooltips",           # 2026-12-02 21:23 (commit)
    "mod_status",               # 2026-12-02 22:00
    "mod_map",                  # 2026-12-02 23:31 (commit)
    "event_mods",               # 2026-12-04 18:44
]
NUMBERED = {topic: f"{number:02d}_{topic}" for number, topic in enumerate(TOPICS, 1)}


def moves():
    """(old, new) for every topic folder that is there, output and input/game."""
    return [(f"{side}/{topic}", f"{side}/{NUMBERED[topic]}")
            for topic in TOPICS for side in SIDES if (ROOT / side / topic).is_dir()]


def dry_run():
    problems = []
    for side in SIDES:
        there = {p.name for p in (ROOT / side).iterdir() if p.is_dir()}
        problems += [f"not in the table: {side}/{name}" for name in sorted(there - set(TOPICS))]
        problems += [f"exists already: {side}/{NUMBERED[topic]}" for topic in TOPICS if NUMBERED[topic] in there]
    problems += [f"no output folder: {topic}" for topic in TOPICS if not (ROOT / "output" / topic).is_dir()]
    table = moves()
    for old, new in table:
        (length, path), _ = path_lengths.longest(ROOT / old)
        length += len(new) - len(old)
        if length > path_lengths.LIMIT:
            problems.append(f"{new}: a path of {length} characters: {path}")
    for topic in TOPICS:
        print(f"  {NUMBERED[topic]:26} {'input/game and output' if (ROOT / 'input/game' / topic).is_dir() else 'output'}")
    print(f"{len(table)} renames")
    for problem in problems:
        print("PROBLEM:", problem)
    print("the table is fine" if not problems else f"{len(problems)} problems: nothing may be renamed")
    return table if not problems else None


def go():
    table = dry_run()
    if table is None:
        sys.exit(1)
    if LOG.exists():
        sys.exit(f"{LOG} exists: the renames were made already (--undo them first)")
    with open(LOG, "w", encoding="utf-8") as log:
        for old, new in table:
            try:
                os.rename(ROOT / old, ROOT / new)
            except OSError as error:
                sys.exit(f"stopped at {old} -> {new}: {error}\nthe renames so far are in {LOG}")
            log.write(f"{old}\t{new}\n")
            log.flush()
    print(f"{len(table)} renames made; log: {LOG}")


def undo():
    lines = [line.rstrip("\n").split("\t") for line in open(LOG, encoding="utf-8") if line.strip()]
    for old, new in reversed(lines):
        os.rename(ROOT / new, ROOT / old)
    LOG.rename(LOG.with_suffix(".undone.tsv"))
    print(f"{len(lines)} renames taken back")


if __name__ == "__main__":
    if "--go" in sys.argv:
        go()
    elif "--undo" in sys.argv:
        undo()
    else:
        dry_run()
