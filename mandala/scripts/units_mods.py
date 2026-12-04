r"""Versions of the mod "[sempire] units as heroes" side by side, to be tried in the game.

Run it with the project's Python, from any folder, after unit_conversions.py
(whose results in its OUTPUT it takes as they are):

    .venv\Scripts\python.exe scripts\units_mods.py
    .venv/bin/python scripts/units_mods.py --data <dat> --data-2022 <dat>

(the second on super, where the game is not installed: give the paths of
copies). Written to OUTPUT:

    1_earlier_attacks/[sempire] units as heroes earlier attacks/
        the mod with the attack lists of the earlier mods
        (unit_conversions.EARLIER_ATTACKS), made when the game timed the
        attacks otherwise
    1_earlier_attacks/files/<conversion>/
        the files of that version (those attacks made anew, the rest copied)
    2_attack_resynced/[sempire] units as heroes resynced/
        the mod as unit_conversions.py makes it, whose attacks put the hero's
        blow or shot on the unit's frame (the same files as its own mod, under
        another name)
    UNITS_MODS.md
        every attack's timing with both lists, today and in 2022

When the blow or shot falls (mandala.genie, from the game's data file): a unit
that shoots lets its projectile go on its record's "frame delay" (where the
unit's attack graphic has copies with other delays, the one nearest the
graphic's sound); a unit that strikes has nothing but the frame its attack
graphic plays its sound on. The same is read for the hero. Where the table's
list shows his frame more than TOLERANCE frames from the unit's (the game data
changed again), the run says so and gives the list that would put them
together (mandala.retime.synced); the table is not changed.
"""
import argparse
import shutil
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import genie, sld                              # noqa: E402
from mandala.retime import synced                          # noqa: E402
from read_frame_lists import notation                      # noqa: E402
import unit_conversions as uc                              # noqa: E402

# ---------------------------------------------------------------- settings
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "units_as_heroes" / "mods"
DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\dat\empires2_x2_p1.dat")
DATA_2022 = PROJECT.parent / "old_mandala_models" / "empires2_x2_p1.dat"     # for the report; may be missing
TOLERANCE = 1           # frames: an attack this close counts as in step
EARLIER = "1_earlier_attacks"
EARLIER_TITLE = uc.MOD_NAME + " earlier attacks"
RESYNCED = "2_attack_resynced"
RESYNCED_TITLE = uc.MOD_NAME + " resynced"
# -------------------------------------------------------------------------


@dataclass(frozen=True)
class Moment:
    kind: str           # "shot" (the record's frame delay) or "sound" (the graphic's sound)
    frame: int
    frames: int         # a direction
    frame_duration: float


def moment(data: bytes, file_name: str) -> Optional[Moment]:
    """When the graphic of ``file_name`` (an x1 name, as the data has them) strikes or shoots."""
    found = genie.graphics(data, file_name)
    if not found:
        return None
    graphic = found[0]
    hits = [a for g in found for a in genie.attacks(data, g.id)]
    shots = [a for a in hits if a.max_range >= 1 and a.projectile >= 0 and a.frame_delay > 0]
    if graphic.sound_frames:
        # a shooter lets go at its graphic's sound (within a frame); other units' records
        # that name the graphic as well (the genitour's name the militia's) are left out -
        # unless no record is near the sound and the shots are most of the records: the
        # Chronicles' elite skirmisher lets go on 14, its graphic's sound is still on 19
        near = [a for a in shots if min(abs(a.frame_delay - s) for s in graphic.sound_frames) <= 1]
        if near or 2 * len(shots) <= len(hits):
            shots = near
    elif 2 * len(shots) <= len(hits):
        shots = []
    if shots:
        delays = Counter(a.frame_delay for a in shots)
        if graphic.sound_frames:
            frame = min(delays, key=lambda d: (min(abs(d - s) for s in graphic.sound_frames), -delays[d]))
        else:
            frame = delays.most_common(1)[0][0]
        return Moment("shot", frame, graphic.frames, graphic.frame_duration)
    if graphic.sound_frames:
        return Moment("sound", graphic.sound_frames[-1], graphic.frames, graphic.frame_duration)
    return None


def place(numbers, frame: int) -> int:
    """The first place (from 1) that shows ``frame``, or the nearest frame there is."""
    return min(range(len(numbers)), key=lambda i: (abs(numbers[i] - frame), i)) + 1


def plan(data: bytes, old: Optional[bytes]):
    """For every attack of every conversion: its timing with the table's list and the earlier one."""
    earlier = {c.name: c for c in uc.earlier()}
    rows = []
    for conversion in uc.CONVERSIONS:
        for animation, (shown, pattern) in sorted(conversion.frames.items()):
            if not animation.startswith("attack"):
                continue
            numbers = list(uc.patterns(pattern)[0])
            before = list(uc.patterns(earlier[conversion.name].frames[animation][1])[0])
            row = dict(conversion=conversion, animation=animation, shown=shown, numbers=numbers,
                       earlier=before, due=None, note="")
            unit = moment(data, f"{conversion.unit}_{animation}_x1")
            hero = moment(data, f"{conversion.hero}_{shown}_x1")
            row.update(unit=unit, hero=hero)
            if unit is None or hero is None:
                row["note"] = "no shot or sound to time it by"
                rows.append(row)
                continue
            hero_file = uc.INPUT / conversion.name / "hero" / f"{conversion.hero}_{shown}_x2.sld"
            hero_frames = sld.frame_count(hero_file) // uc.DIRECTIONS
            if hero_frames != hero.frames or len(numbers) != unit.frames:
                row["note"] = (f"frames do not agree (hero file {hero_frames}, data {hero.frames}; "
                               f"list {len(numbers)}, unit {unit.frames})")
                rows.append(row)
                continue
            row["offset"] = place(numbers, hero.frame) - unit.frame
            row["offset_earlier"] = place(before, hero.frame) - unit.frame
            if old is not None:
                unit_old = moment(old, f"{conversion.unit}_{animation}_x1")
                hero_old = moment(old, f"{conversion.hero}_{shown}_x1")
                if unit_old and hero_old and hero_old.frames == hero.frames and unit_old.frames == unit.frames:
                    row["offset_2022"] = place(before, hero_old.frame) - unit_old.frame
                    row["unit_2022"] = unit_old
            if abs(row["offset"]) > TOLERANCE:
                row["due"] = synced(hero.frames, unit.frames, hero.frame, unit.frame)
            rows.append(row)
    return rows


def build() -> None:
    uc.make_mod(mod=OUTPUT / RESYNCED / RESYNCED_TITLE, title=RESYNCED_TITLE)
    files = OUTPUT / EARLIER / "files"
    if files.exists():
        shutil.rmtree(files)
    for conversion in uc.CONVERSIONS:
        shutil.copytree(uc.OUTPUT / conversion.name, files / conversion.name,
                        ignore=shutil.ignore_patterns("*.json", "*.txt"))
    for conversion in uc.earlier():
        animations = [a for name, a in uc.EARLIER_ATTACKS if name == conversion.name]
        if animations:
            uc.convert([conversion], output=files, only=animations)
    uc.make_mod(results=files, mod=OUTPUT / EARLIER / EARLIER_TITLE, title=EARLIER_TITLE)


def seconds(frames: int, moment_: Moment) -> str:
    return f"{frames:+d} ({frames * moment_.frame_duration:+.2f} s)"


def report(rows, data: bytes, old: Optional[bytes]) -> Path:
    lines = [
        "# Versions of \"[sempire] units as heroes\"",
        "",
        f"Made by `mandala/scripts/units_mods.py` from the game's data ({genie.version(data)})"
        + (f" and, for the 2022 column, the data of 2022 ({genie.version(old)})." if old else "."),
        "",
        f"* `{RESYNCED}/{RESYNCED_TITLE}` - the mod as `unit_conversions.py` makes it: every attack "
        "puts the hero's blow or shot on the unit's frame (the same files as `output/4_units_animals/units_as_heroes/conversions/mod`, "
        "under another name).",
        f"* `{EARLIER}/{EARLIER_TITLE}` - the same, but with the attack lists of the earlier mods "
        "(`EARLIER_ATTACKS` in `unit_conversions.py`), made when the game timed the attacks otherwise.",
        "",
        "The folders can lie in `mods\\local` side by side; turn on one, since they replace the same files.",
        "",
        "Shot: the frame the unit lets its projectile go (its record's frame delay). Sound: the frame its "
        "attack graphic plays its sound on - the only mark of a blow the data has, so the resynced blows "
        "are only as right as the sounds. Offset: the first place the list shows the hero's moment on, "
        "less the unit's; + the hero comes late, - early.",
        "",
        "The idles: `IDLES.md` (`mandala/scripts/idle_survey.py`).",
        "",
        "| conversion | attack | by | unit's frame | hero's frame | earlier list: offset now | "
        "earlier list: offset 2022 | table's list | offset now |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        c = row["conversion"]
        unit, hero = row["unit"], row["hero"]
        if "offset" not in row:
            lines.append(f"| {c.name} | {row['animation']} | | | | | | {row['note']} | |")
            continue
        by = unit.kind if unit.kind == hero.kind else f"{unit.kind} / hero {hero.kind}"
        same = row["earlier"] == row["numbers"]
        old_offset = seconds(row["offset_2022"], row["unit_2022"]) if "offset_2022" in row else "-"
        table = "same as earlier" if same else f"`{notation(row['numbers'], hero.frames)}`"
        due = f" - out of step; in step: `{notation(row['due'], hero.frames)}`" if row["due"] else ""
        lines.append(f"| {c.name} | {row['animation']} | {by} | {unit.frame} of {unit.frames} | "
                     f"{hero.frame} of {hero.frames} | {seconds(row['offset_earlier'], unit)} | {old_offset} | "
                     f"{table} | {seconds(row['offset'], unit)}{due} |")
    target = OUTPUT / "UNITS_MODS.md"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--data-2022", type=Path, default=DATA_2022)
    args = parser.parse_args()
    data = genie.load(args.data)
    old = genie.load(args.data_2022) if args.data_2022.is_file() else None
    rows = plan(data, old)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    build()
    target = report(rows, data, old)
    for row in rows:
        name = f"{row['conversion'].name:34s} {row['animation']}"
        if "offset" not in row:
            print(f"{name}: {row['note']}")
            continue
        print(f"{name}: {row['unit'].kind:5s} earlier {row['offset_earlier']:+3d}, table {row['offset']:+3d}"
              + (f"  OUT OF STEP, in step: {notation(row['due'], row['hero'].frames)}" if row["due"] else ""))
    print(f"written to {OUTPUT} ({target.name})")


if __name__ == "__main__":
    main()
