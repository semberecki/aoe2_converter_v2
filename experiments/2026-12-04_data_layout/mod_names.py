"""Every mod folder a script names by its name alone: is it in one of the folders the script reads?

    python mod_names.py

path_constants.py checks the Paths at the top of each script. Many scripts
join a mod's folder name to such a Path only when they run
(`MODS / "72359_Anne_HK - Bold Fish Border"`), and after the flat move those
names have to be found in other folders than before. This looks through
every script's settings - strings, and strings inside its tables, lists and
dataclasses - for names that look like a mod folder (`<number>_<title>` or
`[sempire]...`), and for each says where it is: under one of the script's own
folder settings, under output (a mod the script writes), or nowhere. Paths
inside tables are checked too.
"""
import dataclasses
import importlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "mandala" / "scripts"
NO_IMPORT = {"map_panel_ring", "relic_goldwork"}
MOD = re.compile(r"^(\d{3,6}_.+|\[sempire\].+)$")


def walk(value, seen):
    """Every string and Path inside a value (tables, lists, dataclasses)."""
    if id(value) in seen:
        return
    seen.add(id(value))
    if isinstance(value, (str, Path)):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from walk(k, seen)
            yield from walk(v, seen)
    elif isinstance(value, (list, tuple, set, frozenset)):
        for v in value:
            yield from walk(v, seen)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        for f in dataclasses.fields(value):
            yield from walk(getattr(value, f.name), seen)


def main():
    sys.path.insert(0, str(SCRIPTS))
    sys.path.insert(0, str(ROOT / "mandala"))
    nowhere = 0
    for script in sorted(SCRIPTS.glob("*.py")):
        if script.stem in NO_IMPORT:
            continue
        module = importlib.import_module(script.stem)
        own = {k: v for k, v in vars(module).items() if not k.startswith("__")
               and getattr(v, "__module__", script.stem) in (script.stem, "builtins", "pathlib")
               and not callable(v) and not isinstance(v, type(sys))}
        folders = [v for v in own.values() if isinstance(v, Path) and v.is_absolute() and ROOT in v.parents
                   and v.is_dir()]
        names, paths = set(), set()
        for value in own.values():
            for found in walk(value, set()):
                if isinstance(found, Path):
                    if found.is_absolute() and ROOT in found.parents:
                        paths.add(found)
                elif MOD.match(found) and "\n" not in found and len(found) < 140:
                    names.add(found)
        for path in sorted(paths):
            if not path.exists() and "output" not in path.relative_to(ROOT).parts[:1]:
                print(f"{script.name}\tPATH MISSING\t{path.relative_to(ROOT).as_posix()}")
                nowhere += 1
        for name in sorted(names):
            where = [f for f in folders if (f / name).is_dir()]
            if where:
                print(f"{script.name}\t{name}\t{where[0].relative_to(ROOT).as_posix()}")
            else:
                hits = [p for p in (ROOT / "output").glob(f"*/{glob_escape(name)}")] + \
                       [p for p in (ROOT / "output").glob(f"*/*/{glob_escape(name)}")]
                if hits:
                    print(f"{script.name}\t{name}\t(written) {hits[0].parent.relative_to(ROOT).as_posix()}")
                else:
                    print(f"{script.name}\t{name}\tNOWHERE")
                    nowhere += 1
    print(f"\n{nowhere} names or paths found nowhere")


def glob_escape(name):
    return re.sub(r"([\[\]*?])", r"[\1]", name)


if __name__ == "__main__":
    main()
