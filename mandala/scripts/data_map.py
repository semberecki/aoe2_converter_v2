r"""DATA.md: every topic of input_data and output, side by side, with its scripts and mods.

    .venv\Scripts\python.exe scripts\data_map.py

Reads only (the two data folders and the scripts beside this one); writes one
file, DATA.md, at the top of the project. Run it again after adding a topic,
a script or a mod.

The layout it describes (since 2026-12-04, see
experiments/2026-12-04_data_layout): both folders are `<group>/<topic>`, and
a topic has the same name on both sides, so what a script reads and what it
writes are found under the same two names. The groups are those of the
game's mod list (mod_status_groups.py). For each topic the table gives:

* what lies in input_data and in output: the folders of its first level,
  with the number of files and their size;
* the scripts that name a path in it: found by importing every script and
  reading its settings (the Paths at the top), so a new script shows up by
  itself; unit_icons.py's table of folders (FOLDERS) is read too;
* the mods built there: the folders with an info.json, and - from
  mod_map.py's LOOSE - the game mods put together from the topic's loose
  SLD files. Which of them are installed is in MODS.md (mod_map.py).
"""
import importlib
import os
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

# ---------------------------------------------------------------- settings
ROOT = PROJECT.parent
SIDES = ("input_data", "output")
TARGET = ROOT / "DATA.md"
TITLES = {                                  # the mod list's groups (mod_status_groups.py)
    "0_mod_list": "The mod list itself",
    "1_interface": "Interface: HUD, icons, cursors, tooltips",
    "2_menus": "Menus and loading screen",
    "3_terrain": "Terrain, player colours, minimap",
    "4_units_animals": "Units and animals",
    "5_buildings_walls": "Buildings and walls",
    "6_trees_plants_fish": "Trees, plants, berries, fish",
    "7_effects": "Projectiles and effects",
    "8_sounds": "Sounds",
    "9_event_mods": "The official event mods, as collected",
}
NO_IMPORT = {"map_panel_ring", "relic_goldwork", "data_map"}    # run on import, or this script
SHOWN = 9                                   # folders named for a side of a topic; the rest counted
LIMIT = 259                                 # longest path Windows programs open without long-path support
# -------------------------------------------------------------------------


def long(path):
    """Windows walks paths beyond 260 characters only with this prefix."""
    return "\\\\?\\" + str(path) if os.name == "nt" else str(path)


def measure(folder):
    """Files, bytes and the number of over-long paths under a folder."""
    count = size = too_long = 0
    start = long(folder)
    for here, _, names in os.walk(start):
        for name in names:
            path = os.path.join(here, name)
            count += 1
            size += os.path.getsize(path)
            too_long += len(path) - (len(start) - len(str(folder))) > LIMIT
    return count, size, too_long


def amount(count, size):
    if not count:
        return "empty"
    files = f"{count:,} file{'s' if count != 1 else ''}"
    if size >= 1e9:
        return f"{files}, {size / 1e9:.1f} GB"
    return f"{files}, {size / 1e6:.0f} MB" if size >= 1e6 else f"{files}, {max(size / 1e3, 1):.0f} KB"


def first_level(folder):
    """The folders of a topic's first level, named; nothing when it holds only files."""
    folders = sorted(p.name for p in folder.iterdir() if p.is_dir())
    files = sum(1 for p in folder.iterdir() if p.is_file())
    shown = [f"`{name}/`" for name in folders[:SHOWN]]
    if len(folders) > SHOWN:
        shown.append(f"and {len(folders) - SHOWN} more folders")
    if files and folders:
        shown.append(f"{files} file{'s' if files != 1 else ''} beside them")
    return ", ".join(shown)


def topic_of(path):
    """(side, group, topic) of a path under the data folders, or None."""
    try:
        parts = path.relative_to(ROOT).parts
    except ValueError:
        return None
    return parts[:3] if len(parts) >= 3 and parts[0] in SIDES else None


def scripts_by_topic():
    """(group, topic) -> the scripts whose settings name a path in it, on either side."""
    found = defaultdict(set)
    for script in sorted(Path(__file__).resolve().parent.glob("*.py")):
        if script.stem in NO_IMPORT:
            continue
        module = importlib.import_module(script.stem)
        paths = [v for v in vars(module).values() if isinstance(v, Path) and v.is_absolute()]
        folders = getattr(module, "FOLDERS", None)          # unit_icons.py: its groups' folders
        if isinstance(folders, dict) and hasattr(module, "SOURCE"):
            for lies_in, goes_to in folders.values():
                paths += [module.SOURCE / lies_in, module.OUTPUT / goes_to]
        for path in paths:
            where = topic_of(path)
            if where:
                found[where[1:]].add(script.name)
    return found


def mods_by_topic():
    """(group, topic) -> the mod folders built in it; and the game mods made of its loose files."""
    built, loose = defaultdict(list), defaultdict(list)
    output = ROOT / "output"
    for info in output.rglob("info.json"):
        parts = info.relative_to(output).parts
        if len(parts) >= 4 and "org" not in parts:
            built[parts[:2]].append(info.parent.name)
    import mod_map
    for game, parts, _ in mod_map.LOOSE:
        for folder, _ in parts:
            loose[tuple(folder.split("/")[:2])].append(game)
    return built, loose


def main():
    scripts = scripts_by_topic()
    built, loose = mods_by_topic()
    topics = defaultdict(dict)                      # (group, topic) -> side -> folder
    for side in SIDES:
        for group in sorted(p for p in (ROOT / side).iterdir() if p.is_dir()):
            for topic in sorted(p for p in group.iterdir() if p.is_dir()):
                topics[(group.name, topic.name)][side] = topic
    totals = {side: [0, 0, 0] for side in SIDES}
    lines = [
        "# The data: input and output side by side", "",
        f"Made by `mandala/scripts/data_map.py` on {datetime.now():%Y-%m-%d %H:%M}; run it again "
        "after adding a topic, a script or a mod. Neither folder is in git.", "",
        "Both folders are `<group>/<topic>`, and a topic has the same name in `input_data` and in "
        "`output`. The groups are those of the game's mod list. The inside of a topic is as its "
        "scripts made it; which built mod is installed in the game is in "
        "`output/0_mod_list/mod_map/MODS.md`.", ""]
    body = []
    for group in sorted({g for g, _ in topics}):
        body += [f"## `{group}` - {TITLES.get(group, group)}", "",
                 "| Topic | `input_data` | `output` | Scripts | Mods built |", "|---|---|---|---|---|"]
        for (g, topic), sides in sorted(topics.items()):
            if g != group:
                continue
            cells = []
            for side in SIDES:
                folder = sides.get(side)
                if folder is None:
                    cells.append("-")
                    continue
                count, size, too_long = measure(folder)
                for i, value in enumerate((count, size, too_long)):
                    totals[side][i] += value
                inside = first_level(folder)
                cells.append(f"{inside}<br>{amount(count, size)}" if inside else amount(count, size))
            names = sorted(scripts.get((g, topic), ()))
            mods = sorted(set(built.get((g, topic), ())))
            made = [f"{len(mods)}: " + "; ".join(mods)] if mods else []
            made += [f"loose SLD files of: {name}" for name in sorted(set(loose.get((g, topic), ())))]
            body.append(f"| `{topic}` | {cells[0]} | {cells[1]} | "
                        f"{', '.join(f'`{n}`' for n in names) or '-'} | {'<br>'.join(made) or '-'} |")
        body.append("")
    for side in SIDES:
        count, size, too_long = totals[side]
        lines.append(f"- `{side}`: {amount(count, size)}"
                     + (f"; {too_long} paths are longer than {LIMIT} characters (Windows long paths "
                        f"are off on this PC: Explorer and a plain walk pass them over)" if too_long else ""))
    lines += [""] + body
    TARGET.write_text("\n".join(lines), encoding="utf-8")
    print(f"written {TARGET}: {len(topics)} topics in {len({g for g, _ in topics})} groups")


if __name__ == "__main__":
    main()
