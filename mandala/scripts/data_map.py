r"""DATA.md: what is in input and output, which script reads and writes what.

    .venv\Scripts\python.exe scripts\data_map.py

Reads only (the two data folders and the scripts beside this one); writes one
file, DATA.md, at the top of the project. Run it again after adding a mod, a
topic or a script.

The layout it describes (since 2026-12-05, see
experiments/2026-12-04_data_layout):

    input/
      mods_others/     every mod by another author, as downloaded, one folder each
      mods_mine/       the user's own mods as they were before this project
      mods_official/   the official event mods: <event>/<official|zetnus|...>/<mod>
      game/<NN>_<topic>/   the game's files and the old tool's results a topic's scripts read
      duplicates/      copies of mods that are above; no script reads them
    output/<NN>_<topic>/   what the scripts wrote; the same names as in input/game

<NN> is the order in which the topics were developed (01_mangonel first).

DATA.md has a table of the topics (both sides, their scripts, the mods they
read and the mods built there) and a list of every mod of mods_others and
mods_mine with its author, the scripts that name it and the topics those
scripts write to.

How a script is tied to a topic or a mod: every script is imported and its
settings read - the Paths at the top, also inside tables - and its text is
searched for the mods' folder names, as many scripts join a name to a folder
only when they run. unit_icons.py's table of folders (FOLDERS) is read too.
Which built mod is installed in the game is not here but in
output/30_mod_map/MODS.md (mod_map.py).
"""
import dataclasses
import importlib
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

# ---------------------------------------------------------------- settings
ROOT = PROJECT.parent
INPUT, OUTPUT = ROOT / "input", ROOT / "output"
OTHERS, MINE, OFFICIAL = INPUT / "mods_others", INPUT / "mods_mine", INPUT / "mods_official"
GAME, SPARE = INPUT / "game", INPUT / "duplicates"
TARGET = ROOT / "DATA.md"
NO_IMPORT = {"map_panel_ring", "relic_goldwork", "data_map"}    # run on import, or this script
LISTS = {"mod_map.py", "mod_status_groups.py"}  # they name mods of the game's list, not what they read
SHOWN = 8                                   # folders named for a side of a topic; the rest counted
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


def paths_in(value, seen):
    """Every Path inside a setting: itself, or in a table, a list, a dataclass."""
    if id(value) in seen:
        return
    seen.add(id(value))
    if isinstance(value, Path):
        yield value
    elif isinstance(value, dict):
        for v in list(value.keys()) + list(value.values()):
            yield from paths_in(v, seen)
    elif isinstance(value, (list, tuple, set, frozenset)):
        for v in value:
            yield from paths_in(v, seen)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        for f in dataclasses.fields(value):
            yield from paths_in(getattr(value, f.name), seen)


def under(path, folder):
    """The path's parts below a folder, or None."""
    try:
        return path.relative_to(folder).parts
    except ValueError:
        return None


def read_scripts(mods, events):
    """For every script: the topics it reads (input/game, or another script's output), the topics
    it writes (where its OUTPUT setting points), the mods it names (folders of mods_others and
    mods_mine by name; official ones by their path, or by name if it has a path among them)."""
    reads, writes, names, official = defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(set)
    for script in sorted(Path(__file__).resolve().parent.glob("*.py")):
        if script.stem in NO_IMPORT:
            continue
        module = importlib.import_module(script.stem)
        paths = [p for value in vars(module).values() for p in paths_in(value, set()) if p.is_absolute()]
        folders = getattr(module, "FOLDERS", None)          # unit_icons.py: its groups' folders
        if isinstance(folders, dict) and hasattr(module, "SOURCE"):
            for lies_in, goes_to in folders.values():
                paths += [module.SOURCE / lies_in, module.OUTPUT / goes_to]
        own = [p for name in ("OUTPUT", "TARGET") for p in [getattr(module, name, None)]
               if isinstance(p, Path) and under(p, OUTPUT)]
        if isinstance(folders, dict) and hasattr(module, "SOURCE"):
            own += [module.OUTPUT / goes_to for _, goes_to in folders.values()]
        writes[script.name] = {under(p, OUTPUT)[0] for p in own}
        among_official = False
        for path in paths:
            for folder in (GAME, OUTPUT):
                parts = under(path, folder)
                if parts and parts[0] not in writes[script.name]:
                    reads[script.name].add(parts[0])
            parts = under(path, OFFICIAL)
            if parts is not None:
                among_official = True
                if len(parts) >= 3:
                    official[script.name].add("/".join(parts[:3]))
        if script.name not in LISTS:
            text = script.read_text(encoding="utf-8")
            names[script.name] = {mod for mod in mods if named(mod, text)}
            if among_official:              # official mods it joins to that folder by name
                for name, places in events.items():
                    if named(name, text):
                        there = [place for place in places if place.split("/")[0] in text] or places[:1]
                        official[script.name].update(there)
    return reads, writes, names, official


def named(folder, text):
    """Is a mod's folder name in a script's text, as a name of its own (not the end of a longer
    one: "94072_Villager Event - Herdable Stew" in "[sempire] sld 94072_Villager Event ...")?"""
    return re.search(r"(?<![\w ])" + re.escape(folder) + r"(?![\w ])", text) is not None


def author(mod):
    """A mod's author by its info.json (some are not valid JSON: then by the text)."""
    try:
        text = (mod / "info.json").read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return "-"
    try:
        return str(json.loads(text).get("Author") or "-")
    except ValueError:
        found = re.search(r'"Author"\s*:\s*"([^"]*)"', text)
        return found.group(1) if found and found.group(1) else "-"


def built_mods():
    """topic -> the mod folders built in it (folders with an info.json)."""
    built = defaultdict(set)
    for info in OUTPUT.rglob("info.json"):
        parts = info.relative_to(OUTPUT).parts
        if len(parts) >= 3 and "org" not in parts:
            built[parts[0]].add(info.parent.name)
    return built


def main():
    kinds = {OTHERS: sorted(p for p in OTHERS.iterdir() if p.is_dir()),
             MINE: sorted(p for p in MINE.iterdir() if p.is_dir())}
    mods = {mod.name: mod for folder in kinds.values() for mod in folder}
    events = defaultdict(list)                      # an official mod's folder name -> where it lies
    for mod in sorted(OFFICIAL.glob("*/*/*")):
        if mod.is_dir():
            events[mod.name].append(mod.relative_to(OFFICIAL).as_posix())
    reads, writes, names, official = read_scripts(mods, events)
    built = built_mods()
    import mod_map
    loose = defaultdict(set)                        # topic -> game mods made of its loose SLD files
    for game, parts, _ in mod_map.LOOSE:
        for folder, _ in parts:
            loose[folder.split("/")[0]].add(game)

    topics = sorted({p.name for p in GAME.iterdir() if p.is_dir()} | {p.name for p in OUTPUT.iterdir() if p.is_dir()})
    totals = {}
    lines = [
        "# The data: what is where, and which script uses it", "",
        f"Made by `mandala/scripts/data_map.py` on {datetime.now():%Y-%m-%d %H:%M}; run it again after "
        "adding a mod, a topic or a script. Neither folder is in git.", "",
        "```",
        "input/",
        "  mods_others/     every mod by another author, as downloaded, one folder each",
        "  mods_mine/       your own mods as they were before this project",
        "  mods_official/   the official event mods by event (see EVENT_MODS.md)",
        "  game/<NN>_<topic>/   the game's files and the old tool's results a topic's scripts read",
        "  duplicates/      copies of mods that are above; no script reads them",
        "output/<NN>_<topic>/   what the scripts wrote; the same names as in input/game",
        "```", "",
        "The number in front of a topic is the order in which the topics were developed; a new "
        "topic takes the next one. Numbers missing in `input/game` are topics without input.", ""]
    body = ["## Topics", "",
            "| Topic | `input/game` | `output` | Scripts | Mods they read | Mods built |",
            "|---|---|---|---|---|---|"]
    for topic in topics:
        cells = []
        for side in (GAME, OUTPUT):
            folder = side / topic
            if not folder.is_dir():
                cells.append("-")
                continue
            count, size, too_long = measure(folder)
            totals.setdefault(side, [0, 0, 0])
            for i, value in enumerate((count, size, too_long)):
                totals[side][i] += value
            inside = first_level(folder)
            cells.append(f"{inside}<br>{amount(count, size)}" if inside else amount(count, size))
        scripts = sorted(s for s in set(reads) | set(writes) if topic in reads[s] | writes[s])
        read = sorted({mod for s in scripts if topic in writes[s] for mod in names[s]})
        read += sorted({mod.split("/")[-1] + " (official)" for s in scripts if topic in writes[s]
                        for mod in official[s]})
        made = [f"{len(built[topic])}: " + "; ".join(sorted(built[topic]))] if built[topic] else []
        made += [f"loose SLD files of: {name}" for name in sorted(loose[topic])]
        body.append(f"| `{topic}` | {cells[0]} | {cells[1]} | {', '.join(f'`{s}`' for s in scripts) or '-'} | "
                    f"{'; '.join(read) or '-'} | {'<br>'.join(made) or '-'} |")
    body.append("")
    for title, folder, whose in (("mods_others", OTHERS, "by other authors, as downloaded"),
                                 ("mods_mine", MINE, "your own, as they were before this project")):
        body += [f"## `input/{title}` - {len(kinds[folder])} mods {whose}", "",
                 "| Mod | Author | Size | Scripts that name it | Their topics in `output` |", "|---|---|---|---|---|"]
        total = [0, 0, 0]
        for mod in kinds[folder]:
            count, size, too_long = measure(mod)
            total = [a + b for a, b in zip(total, (count, size, too_long))]
            scripts = sorted(s for s in names if mod.name in names[s])
            where = sorted({topic for s in scripts for topic in writes[s]})
            body.append(f"| `{mod.name}` | {author(mod)} | {amount(count, size)} | "
                        f"{', '.join(f'`{s}`' for s in scripts) or '-'} | {', '.join(f'`{t}`' for t in where) or '-'} |")
        totals[folder] = total
        body.append("")
    events = sorted(p for p in OFFICIAL.iterdir() if p.is_dir())
    totals[OFFICIAL] = list(measure(OFFICIAL))
    used = sorted({mod for found in official.values() for mod in found})
    body += [f"## `input/mods_official` - the official event mods, {len(events)} events", "",
             "Laid out by event, as `EVENT_MODS.md` describes. The ones scripts read:", ""]
    for mod in used:
        scripts = sorted(s for s in official if mod in official[s])
        body.append(f"- `{mod}` - {', '.join(f'`{s}`' for s in scripts)}")
    body.append("")
    if SPARE.is_dir():
        totals[SPARE] = list(measure(SPARE))
        body += ["## `input/duplicates` - copies of mods that are above", "",
                 "The same as a mod in one of the folders above, file for file or all but the game's "
                 "`CacheStatus` in `info.json`. No script reads them.", ""]
        for folder in sorted(p for p in SPARE.iterdir() if p.is_dir()):
            count, size, _ = measure(folder)
            body.append(f"- `{folder.name}/` - {amount(count, size)}")
        body.append("")
    for folder in (OTHERS, MINE, OFFICIAL, GAME, SPARE, OUTPUT):
        if folder in totals:
            count, size, too_long = totals[folder]
            lines.append(f"- `{folder.relative_to(ROOT).as_posix()}`: {amount(count, size)}"
                         + (f"; {too_long} paths longer than {LIMIT} characters" if too_long else ""))
    lines.append("")
    TARGET.write_text("\n".join(lines + body), encoding="utf-8")
    print(f"written {TARGET}: {len(topics)} topics, {len(mods)} mods of others and yours")


if __name__ == "__main__":
    main()
