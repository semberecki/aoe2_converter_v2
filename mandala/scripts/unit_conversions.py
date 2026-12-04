r"""Ordinary units shown as heroes: the heroes' SLD files under the names of the units' files.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\unit_conversions.py              every conversion, then the mod
    .venv\Scripts\python.exe scripts\unit_conversions.py scout knight only those (no mod)
    .venv\Scripts\python.exe scripts\unit_conversions.py collect      copy the inputs first
    .venv\Scripts\python.exe scripts\unit_conversions.py mod          only put the results into the mod

The game counts on as many frames a direction as the unit's own animation
has: its data file says so, and the unit's SLD file holds 16 directions of
them, sometimes with one frame more at the end that is never shown. A hero's
animation has 30, 45 or 60, so each gets a list that says which of its frames
is shown when, written for one direction as in mandala.retime. The lists are
those of the earlier mods ("[sempire] ..." in the game's mods\local), whose
frame orders were made by hand in SLX Studio; scripts/read_frame_lists.py read
them off their files (output/4_units_animals/units_as_heroes/conversions/frame_lists.json). The attacks are the
exception where the game data now times them otherwise: there the list puts the
hero's blow or shot on the unit's frame (synced, numbers from
scripts/units_mods.py), and EARLIER_ATTACKS keeps the earlier mods' lists.

`collect` copies, for every conversion, into INPUT/<name>/:

    hero/    the hero's x2 SLD files from the game
    game/    the unit's x2 SLD files from the game - the files that are replaced
    old/     the same files of the earlier mod, to read the lists off

A run writes, for every animation of the unit (every file in game/),
OUTPUT/<name>/<file>.sld: the hero's animation with as many frames as the
game's file, named as it. The hero's frames are not packed anew: each is in
the result as it is in the hero's file. Then all of them go, with the
portraits, into OUTPUT/mod/<MOD_NAME>, a folder that goes as it is into the
game's mods\local.
"""
import json
import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import each, evenly, sld, synced           # noqa: E402
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\drs\graphics")
OLD_MODS = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods\local")
INPUT = PROJECT.parent / "input_data" / "4_units_animals" / "units_as_heroes" / "units"
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "units_as_heroes" / "conversions"
PORTRAITS = PROJECT.parent / "input_data" / "4_units_animals" / "units_as_heroes" / "portraits"
MOD_NAME = "[sempire] units as heroes"
OVERWRITE = True        # replace what an earlier run left in OUTPUT; False stops instead
WORKERS = None          # processes, one animation each: None = one a core (up to 32), 1 = none
DIRECTIONS = 16
# -------------------------------------------------------------------------


@dataclass
class Conversion:
    name: str                   # folder in INPUT and OUTPUT
    unit: str                   # the game's files that are replaced: <unit>_<animation>_x2.sld
    hero: str                   # the hero's files shown for them:    <hero>_<animation>_x2.sld
    old_mod: Optional[str]      # the earlier mod's folder in OLD_MODS
    # for every animation of the unit: the hero's animation shown for it, and
    # which of its frames, in the order they are shown (one direction, from 1) -
    # or 16 such lists, one for every direction
    frames: Dict[str, Tuple[str, Sequence]] = field(default_factory=dict)
    portraits: Sequence[str] = ()       # files in PORTRAITS that go into the mod
    # a hero's file that does not hold 16 directions of as many frames: for
    # its animation, the frames of every direction, counted from 0 in the file
    directions: Dict[str, Sequence[Sequence[int]]] = field(default_factory=dict)


SAME_30, SAME_45, SAME_60 = each(1, 30), each(1, 45), each(1, 60)     # the hero's frames as they are

# A resynced attack: synced(the hero's frames, the unit's, the hero's moment, the
# unit's) - his blow or shot shown on the unit's frame of it, the frames before
# and after spread evenly. The moments are those of the game data of 2026-12-01
# (VER 8.9): the frame a shooter lets go its projectile, for the others the frame
# the attack plays its sound on (output/4_units_animals/units_as_heroes/mods/UNITS_MODS.md).

CONVERSIONS: List[Conversion] = [
    Conversion("scout-guiscard", "u_cav_scout", "u_cav_hero_robert_guiscard",
               "[sempire] 1 scout guiscard - new -only uhd", {
                   "attackA": ("attackA", synced(45, 30, 21, 11)),
                   "deathA": ("deathA", SAME_45),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", evenly(45, 60)),
                   "idleB": ("idleB", evenly(45, 60)),
                   "walkA": ("walkA", SAME_30),
               }),
    Conversion("light_cavalry-envoy", "u_cav_light", "u_cav_hero_envoy",
               "[sempire] 2 light cav to envoy - only uhd", {
                   "attackA": ("attackA", synced(30, 30, 12, 10)),
                   "deathA": ("deathA", evenly(60, 45, keep="first")),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", evenly(60, 45, keep="first")),
                   "idleB": ("idleB", evenly(60, 45, keep="first")),
                   "walkA": ("walkA", SAME_30),
               }),
    Conversion("hussar-asian_hero", "u_cav_hussar", "u_cav_hero_asian",
               "[sempire] 3 hussar to asian hero - only uhd", {
                   "attackA": ("attackA", synced(60, 30, 30, 10)),
                   "deathA": ("deathA", evenly(60, 45, keep="first")),
                   "decayA": ("decayA", evenly(60, 30, keep="first")),
                   "idleA": ("idleA", evenly(60, 45, keep="first")),
                   "walkA": ("walkA", evenly(60, 30, keep="first")),
               }),
    # the earlier mod's cavalry archer is Girgen Khan (GirgenKhan in the game's data)
    Conversion("cavalry_archer-girgen_khan", "u_cav_archer", "u_cav_hero_girgen",
               "[sempire] cav arch to khan", {
                   "attackA": ("attackA", synced(45, 45, 27, 35)),
                   "deathA": ("deathA", SAME_45),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", SAME_45),
                   "idleB": ("idleB", SAME_45),
                   "walkA": ("walkA", SAME_30),
               }),
    Conversion("heavy_cavalry_archer-kotyan_khan", "u_cav_archer_heavy", "u_cav_hero_kotyan",
               "[sempire] cav arch to khan", {
                   "attackA": ("attackA", synced(45, 60, 23, 46)),
                   "deathA": ("deathA", evenly(45, 60)),
                   "decayA": ("decayA", evenly(30, 60)),
                   "idleA": ("idleA", evenly(45, 60)),
                   "idleB": ("idleB", evenly(45, 60)),
                   "walkA": ("walkA", evenly(30, 60)),
               }),
    Conversion("militia-hippeus", "u_inf_militia", "u_inf_hippeus", "[sempire] chronicles", {
                   "attackA": ("attackA", synced(45, 30, 12, 12)),
                   "deathA": ("death", SAME_30),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", evenly(60, 30, keep="first")),
                   "idleB": ("idleA", SAME_60),        # not in the earlier mod: the idling as it is
                   "walkA": ("walk", SAME_30),
               }, portraits=["008_50730.dds"]),
    Conversion("man_at_arms-themistocles", "u_inf_manatarms", "u_inf_hero_themistocles",
               "[sempire] chronicles", {
                   "attackA": ("attackA", SAME_30),
                   "deathA": ("death", evenly(45, 30, keep="first")),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idle", evenly(60, 30, keep="first")),
                   "walkA": ("walk", SAME_30),
               }, portraits=["010_50730.dds"]),
    Conversion("long_swordsman-ivaylo", "u_inf_longswordsman", "u_inf_hero_ivaylo",
               "[sempire] militia 3 ivaylo", {
                   "attackA": ("attackA", SAME_30),
                   "attackB": ("attackA", SAME_30),     # Ivaylo has one attack
                   "deathA": ("deathA", SAME_30),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", evenly(30, 60)),
                   "walkA": ("walkA", SAME_30),
               }),
    Conversion("two_handed_swordsman-ataulf", "u_inf_twohandedswordsman", "u_inf_hero_ataulf",
               "[sempire] militia 4-ataulf", {
                   "attackA": ("attackA", synced(60, 45, 24, 24)),
                   "attackB": ("attackA", synced(60, 45, 24, 24)),
                   "deathA": ("deathA", SAME_30),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "idleB": ("idleA", SAME_60),
                   "walkA": ("walkA", SAME_30),
               }),
    Conversion("champion-strategos", "u_inf_champion", "u_inf_strategos", "[sempire] chronicles", {
                   "attackA": ("attackA", synced(30, 45, 12, 20)),
                   "deathA": ("death", evenly(45, 30, keep="first")),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "walkA": ("walk", SAME_30),
               }),
    Conversion("archer-bowman", "u_arc_archer", "u_arc_bowman", "[sempire] chronicles", {
                   "attackA": ("attackA", synced(30, 30, 19, 15)),
                   "deathA": ("death", SAME_30),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "walkA": ("walk", SAME_30),
               }),
    Conversion("crossbowman-gastraphetoros", "u_arc_crossbowman", "u_arc_gastraphetes",
               "[sempire] chronicles", {
                   "attackA": ("attackA", SAME_30),
                   "deathA": ("death", SAME_30),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "walkA": ("walk", SAME_30),
               }),
    # the chronicles' arbalester of the earlier mod is the game's recurve bowman
    Conversion("arbalester-recurve_bowman", "u_arc_arbalest", "u_arc_recurve_bowman",
               "[sempire] chronicles", {
                   "attackA": ("attackA", synced(30, 45, 19, 20)),
                   "deathA": ("death", SAME_30),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "walkA": ("walk", SAME_30),
               }),
    # The skirmishers of the Chronicles (the game's units 7 and 6 for the Greeks,
    # Macedonians, Thracians and Puru; no earlier mod). Their animations have as
    # many frames as the game's skirmishers' and, but for the elite attack, the
    # same frame durations. All four throw on the same frame (the javelin leaves
    # the hand between 13 and 14); the game's two and the Chronicles' plain one
    # let it go on 19 (frame delay). The Chronicles' elite plays its attack slower
    # (0.0362 s a frame, not 0.0267) and lets go on 14, at the same 0.51 s: synced
    # shows his 14 at the game's 19, so his windup takes those 0.51 s here too.
    Conversion("skirmisher-antiquity_skirmisher", "u_arc_skirmisher", "u_arc_ant_skirmisher", None, {
                   "attackA": ("attackA", SAME_45),
                   "deathA": ("death", SAME_30),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "walkA": ("walk", SAME_30),
               }, portraits=["020_50730.dds"]),    # the game's 617 as 020 (skirmisher)
    # he has one idling, so it stands for both of the elite skirmisher's
    Conversion("elite_skirmisher-elite_antiquity_skirmisher", "u_arc_eliteskirmisher",
               "u_arc_ant_elite_skirmisher", None, {
                   "attackA": ("attackA", synced(45, 45, 14, 19)),
                   "deathA": ("death", SAME_30),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "idleB": ("idleA", SAME_60),
                   "walkA": ("walk", SAME_30),
               }, portraits=["021_50730.dds"]),    # the game's 618 as 021 (elite skirmisher)
    # no earlier mod: the guardsman's frames as they are, as for the pikeman;
    # he has one idling, so it stands for all three of the spearman's
    Conversion("spearman-elite_guardsman", "u_inf_spearman", "u_inf_elite_guardsman", None, {
                   "attackA": ("attackA", synced(30, 30, 12, 9)),
                   "deathA": ("death", SAME_30),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "idleB": ("idleA", SAME_60),
                   "idleC": ("idleA", SAME_60),
                   "walkA": ("walk", SAME_30),
               }, portraits=["031_50730.dds"]),    # the game's 606 (elite guardsman) as 031 (spearman)
    Conversion("pikeman-heavy_pikeman", "u_inf_pikeman", "u_inf_heavypikeman",
               "[sempire] heavy-pikeman", {
                   "attackA": ("attackA", SAME_30),
                   "deathA": ("deathA", SAME_30),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "idleB": ("idleB", SAME_60),
                   "idleC": ("idleB", SAME_60),
                   "walkA": ("walkA", SAME_30),
               }, portraits=["011_50730.dds"]),
    Conversion("steppe_lancer-savar", "u_cav_steppe_lancer", "u_cav_hero_savar",
               "[sempire] steppe as savar", {
                   "attackA": ("attackA", synced(30, 30, 12, 14)),
                   "deathA": ("deathA", evenly(60, 45, keep="first")),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "idleB": ("idleA", SAME_60),
                   "walkA": ("walkA", SAME_30),
               }),
    Conversion("knight-aristagoras", "u_cav_knight", "u_cav_hero_aristagoras", "[sempire] chronicles", {
                   "attackA": ("attackA", synced(30, 30, 15, 13)),
                   "deathA": ("death", SAME_45),
                   "decayA": ("decay", SAME_30),
                   "idleA": ("idle", SAME_45),
                   "idleB": ("idle", SAME_45),
                   "idleC": ("idle", SAME_45),
                   "walkA": ("walk", SAME_30),
               }),
    # The earlier mod's idles are the hero's idles of January 2022 stretched to 60
    # (evenly(45, 60)): idleA his idleA of then, idleC his idleB of then (see the
    # README). The game has changed them since: today's idleB is the old idleB in
    # the even directions and the old idleA in the odd ones; today's idleA is new
    # and nearly still. The cavalier's first standing graphic is its idleC (nearly
    # still), the second its idleA (lively), so the hero's still idleA goes to idleC
    # and his lively idleB to idleA (the user's choice, 2026-12-01: in 2022 both
    # were lively and the horse looked skittish). The earlier mod's attack is the
    # user's pattern 5 of 2022 (old_mandala_parts, kept in EARLIER_ATTACKS): the
    # hero's hit, frame 33, at frame 31 of 60. The game data of today plays the
    # cavalier attack's hit sound at its frame 26 and the hero's own at his frame
    # 26 of 45, which pattern 5 shows at frame 24; the list here puts it on 26.
    Conversion("cavalier-frankish_paladin", "u_cav_cavalier", "u_cav_hero_frankish_paladin",
               "[sempire] frankish_as_cavalier", {
                   "attackA": ("attackA", synced(45, 60, 26, 26)),
                   "deathA": ("deathA", evenly(45, 60)),
                   "decayA": ("decayA", evenly(30, 60)),
                   "idleA": ("idleB", evenly(45, 60)),
                   "idleC": ("idleA", evenly(45, 60)),
                   "walkA": ("walkA", evenly(30, 60)),
               }),
    Conversion("paladin-vytautas", "u_cav_paladin", "u_cav_hero_vytautas",
               "[sempire] vytutas_as_paladin", {
                   "attackA": ("attackA", synced(30, 30, 21, 13)),
                   "deathA": ("deathA", SAME_45),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", SAME_45),
                   "idleB": ("idleB", SAME_45),
                   "walkA": ("walkA", SAME_30),
               }),
    Conversion("janissary-royal_janissary", "u_arc_janissary", "u_arc_royaljanissary",
               "[sempire] royal janissary as janniarsy - my", {
                   # frame for frame, as the earlier mod: the royal janissary aims, shoots and
                   # reloads on the same frames as the janissary (silhouettes within 1-3 frames).
                   # synced(30, 30, 5, 12) (2026-12-01) went by his graphic's sound on 5, which is
                   # not his shot, and showed him about 7 frames late (audit, 2026-12-03)
                   "attackA": ("attackA", SAME_30),
                   "deathA": ("deathA", SAME_45),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", SAME_60),
                   "walkA": ("walkA", SAME_30),
               }, portraits=["039_50730.dds"]),
    Conversion("samurai-ninja", "u_inf_samurai", "u_inf_ninja", "[sempire] ninja-samurai", {
                   "attackA": ("attackA", evenly(60, 45, keep="first")),
                   "deathA": ("deathA", evenly(60, 45, keep="first")),
                   "decayA": ("decayA", evenly(60, 30, keep="first")),
                   "idleA": ("idleA", SAME_60),
                   "idleB": ("idleA", SAME_60),
                   "walkA": ("walkA", evenly(60, 30, keep="first")),
               }, portraits=["044_50730.dds"]),
    Conversion("elite_elephant_archer-dagnajan", "u_ele_elephant_archer_elite", "u_ele_hero_dagnajan",
               "[sempire] elite-elephant-archer upgrade", {
                   "attackA": ("attackA", SAME_60),
                   "deathA": ("deathA", SAME_60),
                   "decayA": ("decayA", SAME_60),
                   "idleA": ("idleA", SAME_60),
                   "walkA": ("walkA", SAME_60),
               }),
    # The elite one only: the genitour itself stays as the game has it. Tariq's
    # death in the game's file has 15 directions, not 16 (898 frames, not 961):
    # 0 to 13 with their 60 frames, 14 without its last two, 15 not at all. As in
    # the earlier mod, direction 14 ends on the frames it has, and 15 shows 14's.
    Conversion("elite_genitour-tariq", "u_cav_genitour_elite", "u_cav_hero_tariq",
               "[sempire] genitour-tariq", {
                   "attackA": ("attackA", SAME_30),
                   "deathA": ("deathA", [evenly(60, 45, keep="first")] * 14
                              + [evenly(60, 45, keep="first")[:39] + each(53, 58)] * 2),
                   "decayA": ("decayA", SAME_30),
                   "idleA": ("idleA", evenly(60, 45, keep="first")),
                   "walkA": ("walkA", SAME_30),
               }, directions={
                   "deathA": [range(60 * d, 60 * d + 60) for d in range(14)] + [range(840, 898)] * 2,
               }),
]

# The attack lists of the earlier mods (the table's until 2026-12-01), where the
# table now has resynced ones: made when the game timed these attacks otherwise,
# they put the hero's blow or shot 2 to 15 frames from the unit's of today. The
# user plays the resynced ones since 2026-12-01; earlier() gives these back
# (scripts/units_mods.py builds the mod with them as well).
EARLIER_ATTACKS: Dict[Tuple[str, str], Sequence] = {
    ("scout-guiscard", "attackA"): each(1, 9, step=4) + each(11, 35, step=2) + each(36, 40)
                                   + each(41, times=2) + each(42, 44) + each(45, times=4),
    ("light_cavalry-envoy", "attackA"): SAME_30,
    ("hussar-asian_hero", "attackA"): evenly(60, 30, keep="first"),
    ("cavalry_archer-girgen_khan", "attackA"): SAME_45,
    ("heavy_cavalry_archer-kotyan_khan", "attackA"): each(1, 8, times=2) + each(9, 40)
                                                     + each(41, 44, times=2) + each(45, times=4),
    ("militia-hippeus", "attackA"): evenly(45, 30, keep="first"),
    ("two_handed_swordsman-ataulf", "attackA"): evenly(60, 45, keep="first"),
    ("two_handed_swordsman-ataulf", "attackB"): evenly(60, 45, keep="first"),
    ("champion-strategos", "attackA"): evenly(30, 45),
    ("archer-bowman", "attackA"): SAME_30,
    ("arbalester-recurve_bowman", "attackA"): evenly(30, 45),
    ("spearman-elite_guardsman", "attackA"): SAME_30,
    ("elite_skirmisher-elite_antiquity_skirmisher", "attackA"): SAME_45,    # no earlier mod: as they are
    ("steppe_lancer-savar", "attackA"): SAME_30,
    ("knight-aristagoras", "attackA"): SAME_30,
    # the user's pattern 5 of 2022
    ("cavalier-frankish_paladin", "attackA"): each(1, 5, step=2) + each(6, 32) + each(33, 40, times=2)
                                              + each(41) + each(42, 44, times=2) + each(45, times=7),
    ("paladin-vytautas", "attackA"): SAME_30,
    ("janissary-royal_janissary", "attackA"): SAME_30,
}


def earlier(conversions: Sequence[Conversion] = CONVERSIONS) -> List[Conversion]:
    """The conversions with the attack lists of EARLIER_ATTACKS in place of the table's."""
    found = []
    for conversion in conversions:
        frames = dict(conversion.frames)
        for (name, animation), pattern in EARLIER_ATTACKS.items():
            if name == conversion.name:
                frames[animation] = (frames[animation][0], pattern)
        found.append(replace(conversion, frames=frames))
    return found


def animations(folder: Path, prefix: str) -> Dict[str, Path]:
    """The x2 SLD files of ``prefix`` in ``folder``, by animation (``attackA``, ``death``, ...).

    Files of another unit with a longer name (``u_cav_archer_heavy_...`` for
    ``u_cav_archer``) are left out: an animation's name has no ``_``.
    """
    found = {}
    for path in sorted(folder.glob(f"{prefix}_*_x2.sld")):
        animation = path.name[len(prefix) + 1:-len("_x2.sld")]
        if animation and "_" not in animation:
            found[animation] = path
    return found


def collect(conversions=CONVERSIONS):
    """Copy the game's files and the earlier mods' into INPUT."""
    for conversion in conversions:
        folder = INPUT / conversion.name
        old_graphics = (OLD_MODS / conversion.old_mod / "resources" / "_common" / "drs" / "graphics"
                        if conversion.old_mod else None)
        for kind, source, prefix in (("hero", GAME, conversion.hero), ("game", GAME, conversion.unit),
                                     ("old", old_graphics, conversion.unit)):
            if source is None:
                continue
            files = animations(source, prefix)
            if not files and kind != "old":
                raise SystemExit(f"{conversion.name}: no {prefix}_*_x2.sld in {source}")
            (folder / kind).mkdir(parents=True, exist_ok=True)
            for path in files.values():
                target = folder / kind / path.name
                if not target.exists() or target.stat().st_size != path.stat().st_size:
                    shutil.copy2(path, target)
            print(f"{conversion.name:34s} {kind:4s} {len(files):2d} files: {' '.join(files)}")


def patterns(pattern: Sequence) -> List[Sequence[int]]:
    """The list of every direction: ``pattern`` 16 times, or its 16 lists."""
    if pattern and not isinstance(pattern[0], int):
        if len(pattern) != DIRECTIONS:
            raise ValueError(f"{len(pattern)} lists of frames, not one for each of 16 directions")
        return list(pattern)
    return [pattern] * DIRECTIONS


def frame_order(pattern: Sequence, source_frames: int, wanted_frames: int,
                directions: Optional[Sequence[Sequence[int]]] = None) -> List[int]:
    """The frames of the source file, counted from 0, that make the new file.

    Every direction shows ``pattern`` (or its own list of it). ``directions``
    gives the frames of each direction of the source file, where it does not
    hold 16 directions of as many frames. What the game's file has after its
    16 directions (one frame, or none) the new file has too: the source's frame
    there, or - if the source has none - a copy of the new file's first frame.
    """
    extra = None
    if directions is None:
        per = source_frames // DIRECTIONS
        if source_frames % DIRECTIONS > 1:
            raise ValueError(f"{source_frames} frames are not 16 directions (and one more)")
        directions = [range(d * per, (d + 1) * per) for d in range(DIRECTIONS)]
        extra = DIRECTIONS * per if source_frames % DIRECTIONS else None
    elif len(directions) != DIRECTIONS:
        raise ValueError(f"{len(directions)} directions given, not 16")
    order = []
    for direction, (frames, numbers) in enumerate(zip(directions, patterns(pattern))):
        for number in numbers:
            if not 1 <= number <= len(frames):
                raise ValueError(f"direction {direction} has the frames 1 to {len(frames)}; "
                                 f"there is no frame {number}")
            if frames[number - 1] >= source_frames:
                raise ValueError(f"the file has {source_frames} frames, not {frames[number - 1] + 1}")
            order.append(frames[number - 1])
    if wanted_frames % DIRECTIONS:
        order.append(order[0] if extra is None else extra)
    return order


def jobs(conversion: Conversion, output: Optional[Path] = None) -> list:
    """What is to be written for the conversion: (source, target, frames of the source), checked.

    The targets are in ``output`` (OUTPUT unless given) / <name>.
    """
    output = OUTPUT if output is None else output
    folder = INPUT / conversion.name
    game = animations(folder / "game", conversion.unit)
    hero = animations(folder / "hero", conversion.hero)
    missing = sorted(set(game) - set(conversion.frames))
    if missing:
        raise SystemExit(f"{conversion.name}: no list for {', '.join(missing)} - nothing written")
    found = []
    for animation, game_file in game.items():
        shown, pattern = conversion.frames[animation]
        if shown not in hero:
            raise SystemExit(f"{conversion.name}: the hero has no {shown} ({', '.join(hero)})")
        source = hero[shown]
        wanted, there = sld.frame_count(game_file), sld.frame_count(source)
        lengths = sorted({len(numbers) for numbers in patterns(pattern)})
        if lengths != [wanted // DIRECTIONS]:
            raise SystemExit(f"{game_file.name}: the game counts on {wanted // DIRECTIONS} frames a "
                             f"direction, the list for it gives {lengths}. Nothing was written.")
        try:
            order = frame_order(pattern, there, wanted, conversion.directions.get(shown))
        except ValueError as problem:
            raise SystemExit(f"{source.name} for {game_file.name}: {problem}. Nothing was written.")
        found.append((source, output / conversion.name / game_file.name, order))
    return found


def write(job) -> str:
    """One animation: the frames of the hero's file, in their new order, under the unit's name."""
    source, target, order = job
    picked = sld.pick_frames(source, target, order, OVERWRITE)
    note = (f", {picked.packed_anew} of {picked.blocks} blocks packed anew" if picked.packed_anew
            else "")
    return f"  {source.name} ({sld.frame_count(source)}) -> {target.name} ({picked.frames}){note}"


def convert(conversions: Sequence[Conversion], log=print, workers=WORKERS,
            output: Optional[Path] = None, only: Optional[Sequence[str]] = None) -> List[Path]:
    """Every animation of the units from the heroes': OUTPUT/<name>/<the unit's file>.

    ``output`` instead of OUTPUT; ``only`` the animations whose names begin so
    (``["attack"]``). Everything is checked before anything is written.
    """
    work = [job for conversion in conversions for job in jobs(conversion, output)
            if not only or any(job[1].name[len(conversion.unit) + 1:].startswith(o) for o in only)]
    workers = workers or min(32, os.cpu_count() or 1)
    if workers == 1:
        lines = map(write, work)
    else:
        pool = ProcessPoolExecutor(min(workers, len(work)))
        lines = pool.map(write, work)
    for line in lines:
        log(line)
    if workers != 1:
        pool.shutdown()
    return [target for _source, target, _order in work]


def make_mod(conversions=CONVERSIONS, log=print, results: Optional[Path] = None,
             mod: Optional[Path] = None, title: str = MOD_NAME) -> Path:
    """Copy every result and the portraits into OUTPUT/mod/<MOD_NAME>.

    ``results`` is where the results are (OUTPUT unless given), ``mod`` the mod
    folder to make (it is replaced), ``title`` its name in the game.
    """
    results = OUTPUT if results is None else results
    mod = OUTPUT / "mod" / MOD_NAME if mod is None else mod
    graphics = mod / "resources" / "_common" / "drs" / "graphics"
    portraits = mod / "widgetui" / "textures" / "ingame" / "units"
    if mod.exists():
        shutil.rmtree(mod)
    graphics.mkdir(parents=True)
    count = 0
    for conversion in conversions:
        for animation in sorted(conversion.frames):
            result = results / conversion.name / f"{conversion.unit}_{animation}_x2.sld"
            if not result.exists():
                raise SystemExit(f"{result} is missing - run the conversion first")
            shutil.copy2(result, graphics / result.name)
            count += 1
        for name in conversion.portraits:
            portraits.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PORTRAITS / name, portraits / name)
    info = {"Author": "Unpublished", "CacheStatus": 0,
            "Description": "Units shown as heroes: " + ", ".join(c.name for c in conversions),
            "Title": title}
    modinfo.write(mod / "info.json", info)
    log(f"{count} SLD files and {sum(len(c.portraits) for c in conversions)} portraits -> {mod}")
    return mod


def main(words):
    if words[:1] == ["collect"]:
        collect([c for c in CONVERSIONS if not words[1:] or any(w in c.name for w in words[1:])])
        return
    if words[:1] == ["mod"]:
        make_mod()
        return
    chosen = [c for c in CONVERSIONS if not words or any(w in c.name for w in words)]
    began = time.perf_counter()
    written = convert(chosen)
    print(f"{len(chosen)} conversions, {len(written)} files in {time.perf_counter() - began:.1f} s")
    if not words:
        make_mod()


if __name__ == "__main__":
    main(sys.argv[1:])
