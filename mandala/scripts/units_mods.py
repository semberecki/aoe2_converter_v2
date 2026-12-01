r"""Versions of the mod "[sempire] units as heroes" side by side, to be tried in the game.

Run it with the project's Python, from any folder, after unit_conversions.py:

    .venv\Scripts\python.exe scripts\units_mods.py

Written to OUTPUT:

    1_current/[sempire] units as heroes/
        the mod as unit_conversions.py makes it
    2_attack_resynced/[sempire] units as heroes resynced/
        the same, but every attack whose blow or shot falls more than TOLERANCE
        frames from the unit's own is retimed so that they meet
    2_attack_resynced/files/<conversion>/
        the files of that version (the retimed attacks, the rest as in version 1)
    UNITS_MODS.md
        what each version is, and every attack's timing

When the blow or shot falls (mandala.genie, from the game's data file): a unit
that shoots lets its projectile go on its record's "frame delay" (where the
unit's attack graphic has copies with other delays, the one nearest the
graphic's sound); a unit that strikes has nothing but the frame its attack
graphic plays its sound on. The same is read for the hero, and his frame is
put on the unit's (mandala.retime.synced): the frames before it spread evenly
over the places before, the rest over the places after.
"""
import shutil
import sys
from collections import Counter
from dataclasses import dataclass, replace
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
OUTPUT = PROJECT.parent / "output" / "units-mods"
DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\dat\empires2_x2_p1.dat")
DATA_2022 = PROJECT.parent / "old_mandala_models" / "empires2_x2_p1.dat"     # for the report; may be missing
TOLERANCE = 1           # frames: an attack this close stays as it is
CURRENT = "1_current"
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
        # that name the graphic as well (the genitour's name the militia's) are left out
        shots = [a for a in shots if min(abs(a.frame_delay - s) for s in graphic.sound_frames) <= 1]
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
    """For every attack of every conversion: its timing, and the list of the resynced version."""
    rows = []
    for conversion in uc.CONVERSIONS:
        for animation, (shown, pattern) in sorted(conversion.frames.items()):
            if not animation.startswith("attack"):
                continue
            numbers = list(uc.patterns(pattern)[0])
            row = dict(conversion=conversion, animation=animation, shown=shown, numbers=numbers,
                       new=None, note="")
            unit = moment(data, f"{conversion.unit}_{animation}_x1")
            hero = moment(data, f"{conversion.hero}_{shown}_x1")
            row.update(unit=unit, hero=hero)
            if unit is None or hero is None:
                row["note"] = "no shot or sound to time it by - kept"
                rows.append(row)
                continue
            hero_file = uc.INPUT / conversion.name / "hero" / f"{conversion.hero}_{shown}_x2.sld"
            hero_frames = sld.frame_count(hero_file) // uc.DIRECTIONS
            if hero_frames != hero.frames or len(numbers) != unit.frames:
                row["note"] = (f"frames do not agree (hero file {hero_frames}, data {hero.frames}; "
                               f"list {len(numbers)}, unit {unit.frames}) - kept")
                rows.append(row)
                continue
            row["offset"] = place(numbers, hero.frame) - unit.frame
            if old is not None:
                unit_old = moment(old, f"{conversion.unit}_{animation}_x1")
                hero_old = moment(old, f"{conversion.hero}_{shown}_x1")
                if unit_old and hero_old and hero_old.frames == hero.frames and unit_old.frames == unit.frames:
                    row["offset_2022"] = place(numbers, hero_old.frame) - unit_old.frame
                    row["unit_2022"] = unit_old
            if abs(row["offset"]) > TOLERANCE:
                row["new"] = synced(hero.frames, unit.frames, hero.frame, unit.frame)
            rows.append(row)
    return rows


def build(rows) -> None:
    current = OUTPUT / CURRENT / uc.MOD_NAME
    uc.make_mod(mod=current, title=uc.MOD_NAME)
    files = OUTPUT / RESYNCED / "files"
    if files.exists():
        shutil.rmtree(files)
    for conversion in uc.CONVERSIONS:
        shutil.copytree(uc.OUTPUT / conversion.name, files / conversion.name,
                        ignore=shutil.ignore_patterns("*.json", "*.txt"))
    changed = {}
    for row in rows:
        if row["new"] is not None:
            conversion = changed.get(row["conversion"].name, row["conversion"])
            frames = dict(conversion.frames)
            frames[row["animation"]] = (row["shown"], row["new"])
            changed[conversion.name] = replace(conversion, frames=frames)
    for conversion in changed.values():
        animations = [a for a in conversion.frames if a.startswith("attack")]
        uc.convert([conversion], output=files, only=animations)
    uc.make_mod(results=files, mod=OUTPUT / RESYNCED / RESYNCED_TITLE, title=RESYNCED_TITLE)


def seconds(frames: int, moment_: Moment) -> str:
    return f"{frames:+d} ({frames * moment_.frame_duration:+.2f} s)"


def report(rows, data: bytes, old: Optional[bytes]) -> Path:
    lines = [
        "# Versions of \"[sempire] units as heroes\"",
        "",
        f"Made by `mandala/scripts/units_mods.py` from the game's data ({genie.version(data)})"
        + (f" and, for the 2022 column, the data of 2022 ({genie.version(old)})." if old else "."),
        "",
        f"* `{CURRENT}/{uc.MOD_NAME}` - the mod as `unit_conversions.py` makes it now.",
        f"* `{RESYNCED}/{RESYNCED_TITLE}` - the same, but every attack whose blow or shot falls more "
        f"than {TOLERANCE} frame from the unit's own is retimed so that they meet. Both folders can lie "
        "in `mods\\local` at the same time; turn on one.",
        "",
        "Shot: the frame the unit lets its projectile go (its record's frame delay). Sound: the frame its "
        "attack graphic plays its sound on - the only mark of a blow the data has, so the resynced blows "
        "are only as right as the sounds. Offset: where the list shows the hero's moment, less the "
        "unit's; + the hero comes late, - early.",
        "",
        "The idles: `IDLES.md` (`mandala/scripts/idle_survey.py`).",
        "",
        "| conversion | attack | by | unit's frame | hero's frame | offset now | offset 2022 | resynced list |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        c = row["conversion"]
        unit, hero = row["unit"], row["hero"]
        if "offset" not in row:
            lines.append(f"| {c.name} | {row['animation']} | | | | | | {row['note']} |")
            continue
        by = unit.kind if unit.kind == hero.kind else f"{unit.kind} / hero {hero.kind}"
        old_offset = seconds(row["offset_2022"], row["unit_2022"]) if "offset_2022" in row else "-"
        new = (f"`{notation(row['new'], hero.frames)}`" if row["new"] is not None
               else f"kept (`{notation(row['numbers'], hero.frames)}`)")
        lines.append(f"| {c.name} | {row['animation']} | {by} | {unit.frame} of {unit.frames} | "
                     f"{hero.frame} of {hero.frames} | {seconds(row['offset'], unit)} | {old_offset} | {new} |")
    target = OUTPUT / "UNITS_MODS.md"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def main():
    data = genie.load(DATA)
    old = genie.load(DATA_2022) if DATA_2022.is_file() else None
    rows = plan(data, old)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    build(rows)
    target = report(rows, data, old)
    for row in rows:
        if "offset" in row:
            action = "resynced" if row["new"] is not None else "kept"
            print(f"{row['conversion'].name:34s} {row['animation']}: {row['unit'].kind:5s} "
                  f"offset {row['offset']:+3d} -> {action}")
        else:
            print(f"{row['conversion'].name:34s} {row['animation']}: {row['note']}")
    print(f"written to {OUTPUT} ({target.name})")


if __name__ == "__main__":
    main()
