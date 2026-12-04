r"""Four official event mods, fixed for today's game.

The developers made these mods ("AoE Official", subscribed in the game) as SLD
files in 2022-2024 and have not changed them since; the game has. Checked
against it on 2026-12-02 (output/4_units_animals/official_skins/review):

* Colorful Siege Ram (52155): a standing siege ram is now one frame a
  direction; the mod still has an idle of 60 frames a direction, so the game
  takes the first 16 frames, all facing one way. Fixed: the first frame of
  each direction of the mod's idle.
* Golden Bombard Cannons (14787): the wreck now fades in 20 frames a
  direction; the mod has 30, so the game shows other directions' frames.
  Fixed: 20 of the mod's 30 a direction, evenly spread, the first and the
  last kept (the game's new decay is drawn anew, so no frame of it says which).
* Gbeto to Princess Yodit (21735): the Elite Gbeto has graphics of its own
  now (the same frames and timing as the Gbeto's), which the mod does not
  replace. Added: Yodit's files under the elite's names.
* Festive Spearman Line (52159): spearmen, pikemen and halberdiers now break
  their idle with other animations (idleB, idleC), shown in the normal look.
  Added: the festive idle in their place - the pikeman's idleB is its idleA as
  it is; idleC runs twice as fast as idleA, so there every frame of idleA is
  shown twice (half of the festive idle at its own speed, not all of it
  rushed).

Every frame is the mod's own, block for block (sld.pick_frames, or the file
copied whole). Battle Elephant Death Machines is left out: the Elite Battle
Elephant has other frame counts and its own armour. The folders and titles say
which official mod each comes from: "[sempire] official <its folder> - fixed".

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\official_mods_fixed.py collect   the mods and the game's frame counts
    .venv\Scripts\python.exe scripts\official_mods_fixed.py           the fixed mods, checked

`collect` copies the four subscribed mods into INPUT/mods and writes
INPUT/frames.json: how many frames the game's data gives every graphic of
these units (frames a direction times directions). A run writes the mod
folders into OUTPUT and checks every file in them against frames.json.
"""
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import sld  # noqa: E402
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
SUBSCRIBED = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods\subscribed")
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common")
INPUT = PROJECT.parent / "input_data" / "4_units_animals" / "official_skins"
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "official_skins" / "fixed"
SIZES = ("x1", "x2")
DIRECTIONS = 16
DATE = "2026-12-02"
# -------------------------------------------------------------------------

GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"


def first_of_each_direction(per):
    """One frame a direction: the first of each."""
    return [d * per for d in range(DIRECTIONS)]


def evenly(old, new):
    """``new`` frames a direction out of ``old``, evenly spread, the first and the last kept."""
    return [d * old + round(f * (old - 1) / (new - 1)) for d in range(DIRECTIONS) for f in range(new)]


def each_twice(per):
    """Every frame of the first half of each direction twice: the same speed at half the frame time."""
    return [d * per + k // 2 for d in range(DIRECTIONS) for k in range(per)]


@dataclass(frozen=True)
class Fix:
    folder: str                                 # the subscribed mod's folder
    what: str                                   # what was fixed, for info.json
    picks: dict = field(default_factory=dict)   # file -> (file of the mod, frames of it, in order)
    copies: dict = field(default_factory=dict)  # file -> file of the mod, copied whole


FIXES = (
    Fix("52155_[Carnival2022] Colorful Siege Ram",
        "a standing siege ram faces the way it is turned again (the game now draws it one frame a "
        "direction: the mod's idle had 60 a direction, so a standing ram always faced one way)",
        picks={"u_sie_siege_ram_idleA": ("u_sie_siege_ram_idleA", first_of_each_direction(60))}),
    Fix("14787_[AoE25] Golden Bombard Cannons",
        "the wreck fades in the right direction again (the game now has 20 frames a direction for it, "
        "the mod 30: now 20 of its 30, evenly spread)",
        picks={"u_sie_bombard_cannon_decayA": ("u_sie_bombard_cannon_decayA", evenly(30, 20))}),
    Fix("21735_[WomensHistory] Gbeto to Princess Yodit",
        "the Elite Gbeto is Princess Yodit too (it has graphics of its own now, with the same frames "
        "and timing as the Gbeto's)",
        copies={f"u_inf_gbeto_elite_{a}": f"u_inf_gbeto_{a}"
                for a in ("attackA", "deathA", "decayA", "idleA", "idleB", "walkA")}),
    Fix("52159_[Carnival2022] Festive Spearman Line",
        "the units stay festive in their other idle animations too (the game now breaks the idle "
        "with idleB and idleC: the festive idle shown there, at its own speed)",
        picks={f"u_inf_{unit}_idleC": (f"u_inf_{unit}_idleA", each_twice(60))
               for unit in ("spearman", "pikeman", "halberdier")},
        copies={"u_inf_pikeman_idleB": "u_inf_pikeman_idleA"}),
)


def name_of(fix):
    return f"[sempire] official {fix.folder} - fixed"


def collect():
    """Copy the four subscribed mods into INPUT/mods and the game's frame counts into frames.json."""
    sys.path.insert(0, str(PROJECT))
    from mandala import genie
    (INPUT / "mods").mkdir(parents=True, exist_ok=True)
    for fix in FIXES:
        source, target = SUBSCRIBED / fix.folder, INPUT / "mods" / fix.folder
        if not source.is_dir():
            # the four were unsubscribed after the fix (2026-12-03): keep the copy taken earlier
            if not target.is_dir():
                raise SystemExit(f"{fix.folder}: neither in {SUBSCRIBED} nor in {INPUT / 'mods'}")
            print(f"{fix.folder}: no longer subscribed, the copy in {INPUT / 'mods'} is kept")
            continue
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)
    data = genie.load(GAME / "dat" / "empires2_x2_p1.dat")
    units = sorted({re.sub(r"_[a-z]+[A-Z]_x[12]$", "", p.stem)
                    for fix in FIXES for p in (INPUT / "mods" / fix.folder / GRAPHICS).glob("*.sld")})
    frames = {}
    for path in sorted((GAME / "drs" / "graphics").glob("*_x1.sld")):
        if any(path.stem.startswith(unit + "_") for unit in units):
            counts = {g.frames * g.angles for g in genie.graphics(data, path.stem)}
            if counts:
                frames[path.stem[:-3]] = sorted(counts)
    (INPUT / "frames.json").write_text(json.dumps(frames, indent=1), encoding="utf-8")
    print(f"{len(FIXES)} mods copied into {INPUT / 'mods'}; frame counts of {len(frames)} graphics")


def build(fix):
    """One fixed mod: the official one copied, then its frames picked and files added."""
    source = INPUT / "mods" / fix.folder
    mod = OUTPUT / name_of(fix)
    if mod.exists():
        shutil.rmtree(mod)
    shutil.copytree(source, mod)
    graphics = mod / GRAPHICS
    for size in SIZES:
        for target, (origin, frames) in fix.picks.items():
            picked = sld.pick_frames(source / GRAPHICS / f"{origin}_{size}.sld",
                                     graphics / f"{target}_{size}.sld", frames, overwrite=True)
            print(f"  {target}_{size}: {picked.frames} frames of {origin}_{size} "
                  f"({picked.packed_anew} of {picked.blocks} blocks packed anew)")
        for target, origin in fix.copies.items():
            shutil.copyfile(source / GRAPHICS / f"{origin}_{size}.sld", graphics / f"{target}_{size}.sld")
            print(f"  {target}_{size}: {origin}_{size} as it is")
    info = json.loads((source / "info.json").read_text(encoding="utf-8"))
    number, title = fix.folder.split("_", 1)
    info.update(
        Author="AoE Official; fixed by [sempire]",
        Title=name_of(fix),
        Description=f"{info['Description']}\n\nThe official mod \"{title}\" ({number}, by AoE "
                    f"Official), fixed for today's game ({DATE}): {fix.what}. Everything else is "
                    f"the official mod's, file for file. Turn the official one off when using this "
                    f"one: both replace the same files.")
    modinfo.write(mod / "info.json", info)
    return mod


def check(mod, frames):
    """Every file of the mod against the game's data: at least as many frames as it reads."""
    wrong = 0
    for path in sorted((mod / GRAPHICS).glob("*.sld")):
        wanted = frames.get(path.stem[:-3])
        have = sld.frame_count(path)
        if wanted and not any(have in (n, n + 1) for n in wanted):
            print(f"  !! {path.name}: {have} frames, the game reads {wanted}")
            wrong += 1
    return wrong


def main():
    frames = json.loads((INPUT / "frames.json").read_text(encoding="utf-8"))
    wrong = 0
    for fix in FIXES:
        print(name_of(fix))
        mod = build(fix)
        wrong += check(mod, frames)
    print("every file has the frames the game reads" if not wrong else f"{wrong} files do not")


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments == ["collect"]:
        collect()
    elif not arguments:
        main()
    else:
        raise SystemExit(f"unknown: {' '.join(arguments)} (collect, or nothing)")
