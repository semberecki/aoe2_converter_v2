"""Every path the scripts of mandala/scripts name under input_data, output or dds: is it there?

    python path_constants.py > data/constants_before.tsv      (before the move)
    python path_constants.py > data/constants_after.tsv       (after the scripts were fixed)
    python path_constants.py --compare data/constants_before.tsv data/constants_after.tsv

Imports every script (they do nothing on import; the two without a `__main__`
guard are left out and named) and prints, for each module-level Path under
the project's data folders: script, name of the constant, the path, whether
it exists. For the two scripts that build their folders from a table
(unit_icons.py, buildings_farms.py) it prints how many source files each
group finds, and for unit_icons.py how many of each group's results exist.

--compare: every constant that existed before must exist after, and every
group must find as many files; the paths themselves are expected to differ.
"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "mandala" / "scripts"
DATA = ("input", "input_data", "output", "dds")     # input_data: the folder's name until the rename
NO_GUARD = {"map_panel_ring", "relic_goldwork"}      # they run on import


def collect():
    sys.path.insert(0, str(SCRIPTS))
    sys.path.insert(0, str(ROOT / "mandala"))
    rows = []
    for script in sorted(SCRIPTS.glob("*.py")):
        if script.stem in NO_GUARD:
            rows.append((script.name, "(not imported: runs on import)", "-", "-"))
            continue
        try:
            module = importlib.import_module(script.stem)
        except Exception as error:                                  # noqa: BLE001
            rows.append((script.name, "IMPORT FAILED", repr(error)[:120], "no"))
            continue
        for name, value in sorted(vars(module).items()):
            if isinstance(value, Path) and value.is_absolute() and ROOT in value.parents:
                rel = value.relative_to(ROOT).as_posix()
                if rel.split("/")[0] in DATA:
                    rows.append((script.name, name, rel, "yes" if value.exists() else "no"))
        if script.stem == "unit_icons":
            for group in module.GROUPS:
                found = module.sources(group.folder, group.pattern)
                rows.append((script.name, f"group {group.name}: sources", "-", str(len(found))))
        if script.stem == "buildings_farms":
            for folder, pattern, _ in module.GROUPS:
                found = module.sources(folder, pattern)
                rows.append((script.name, f"group {folder} {pattern}: sources", "-", str(len(found))))
    return rows


def read(path):
    rows = {}
    for line in open(path, encoding="utf-8"):
        script, name, rel, state = line.rstrip("\n").split("\t")
        rows[(script, name)] = (rel, state)
    return rows


def compare(before, after):
    a, b = read(before), read(after)
    bad = 0
    for key, (rel, state) in sorted(a.items()):
        if key not in b:
            print("gone:", *key, rel)
            bad += 1
        elif state != "no" and b[key][1] != state:
            print(f"was {state}, now {b[key][1]}:", *key, "|", rel, "->", b[key][0])
            bad += 1
    for key in sorted(set(b) - set(a)):
        print("new:", *key, *b[key])
    same = sum(1 for key in a if key in b and a[key][0] == b[key][0] and a[key][0] != "-")
    print(f"{len(a)} constants before, {len(b)} after; {bad} problems; {same} paths unchanged")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if "--compare" in sys.argv:
        compare(sys.argv[2], sys.argv[3])
    else:
        for row in collect():
            print("\t".join(row))
