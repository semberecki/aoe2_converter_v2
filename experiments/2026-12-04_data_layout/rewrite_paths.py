r"""The old data paths in scripts and documents rewritten to the new layout.

    python rewrite_paths.py <file or folder> ...            what would change, nothing written
    python rewrite_paths.py --write <file or folder> ...    the same, written

The table is move_data.py's. Two forms are rewritten, on both sides
(input_data, output):

* as text, with / or \ or \\ between the parts: `input_data/stew/game`,
  `output\tc-dark-versions` -> `input_data/4_units_animals/villager_event/game`,
  `output\5_buildings_walls\town_center_dark`; the old name must end there
  (`output/mango` is not rewritten inside `output/mango_from_sld`);
* as parts of a Python path or of os.path.join: `"output" / "mango"`,
  `"input_data", "stew"`.

Last, input_data itself is rewritten to input wherever the word stands: the
folder was renamed after the move (move_data.py's RENAMED).

What it cannot see is printed at the end for a look by hand: an old folder
name in quotes that was not rewritten (`SOURCE / "animals"`), an old name with
a - or a digit in it anywhere, and - in .py files - a rewritten path with a
single \ outside a raw string (there `\1_interface` would be read as an octal
escape).

Line ends are kept as they are. Folders are walked for .py .md .json .html
.sh .txt .ps1 files; __pycache__, .venv, .git and this experiment's own
folder are left out.
"""
import io
import re
import sys
import tokenize
from pathlib import Path

import move_data

HERE = Path(__file__).resolve().parent
KINDS = {".py", ".md", ".json", ".html", ".sh", ".txt", ".ps1"}
SKIP = {"__pycache__", ".venv", ".git", ".idea", HERE.name}


def folder_map(pairs):
    """old top name -> new path under the side; `other_mods/game -> x/game` gives other_mods -> x."""
    mapping = {}
    for old, new in pairs:
        if "/" in old:
            head, tail = old.split("/", 1)
            assert new.endswith("/" + tail), (old, new)
            mapping[head] = new[: -len(tail) - 1]
        else:
            mapping[old] = new
    return mapping


MAPS = {move_data.I: folder_map(move_data.INPUT), move_data.O: folder_map(move_data.OUTPUT)}
NAME = r"[A-Za-z0-9_\-]"
RENAMED = move_data.RENAMED     # input_data itself became input: rewritten wherever the word stands


def rewrite(text):
    changes = 0
    for side, mapping in MAPS.items():
        for old in sorted(mapping, key=len, reverse=True):
            new = mapping[old]
            # text form
            pattern = re.compile(rf"(?<![A-Za-z0-9_]){side}(\\\\|\\|/){re.escape(old)}(?!{NAME})")
            text, n = pattern.subn(lambda m: side + m.group(1) + new.replace("/", m.group(1)), text)
            changes += n
            # parts of a path
            pattern = re.compile(rf"""(["']){side}\1(\s*[/,]\s*)(["']){re.escape(old)}\3""")

            def parts(m):
                q, sep = m.group(3), m.group(2)
                return m.group(1) + side + m.group(1) + sep + sep.join(q + p + q for p in new.split("/"))
            text, n = pattern.subn(parts, text)
            changes += n
    # the folder's own new name, last: in the paths rewritten above and wherever else it is named
    text, n = re.subn(rf"(?<![A-Za-z0-9_]){RENAMED[0]}(?![A-Za-z0-9_])", RENAMED[1], text)
    return text, changes + n


def unraw_backslashes(text):
    """Lines of .py source where a string that is not raw holds `side\<digit>`."""
    found = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.STRING:
                prefix = re.match(r"[A-Za-z]*", token.string).group(0).lower()
                if "r" not in prefix and re.search(r"(input|input_data|output)\\(?!\\)\d", token.string):
                    found.append(token.start[0])
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return found


OLD_NAMES = sorted({old for mapping in MAPS.values() for old in mapping if "." not in old})
DISTINCT = [old for old in OLD_NAMES if re.search(r"[-0-9]", old) or old.startswith("mods_")]


def leftovers(text, is_python):
    notes = []
    for number, line in enumerate(text.splitlines(), 1):
        if is_python:
            for old in OLD_NAMES:
                if re.search(rf"""["']{re.escape(old)}["']""", line):
                    notes.append((number, f'quoted "{old}"', line.strip()))
        for old in DISTINCT:
            if re.search(rf"(?<!{NAME}){re.escape(old)}(?!{NAME})", line):
                notes.append((number, f"names {old}", line.strip()))
    return notes


def files_of(arguments):
    for argument in arguments:
        path = Path(argument)
        if path.is_file():
            yield path
        else:
            for found in sorted(path.rglob("*")):
                if found.is_file() and found.suffix in KINDS and not SKIP & set(found.parts):
                    yield found


def main(argv):
    write = "--write" in argv
    total = 0
    notes = []
    for path in files_of(a for a in argv if a != "--write"):
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        new, changes = rewrite(text)
        if changes:
            total += changes
            print(f"{path}: {changes}")
            for before, after in zip(text.splitlines(), new.splitlines()):
                if before != after:
                    print(f"    - {before.strip()[:150]}\n    + {after.strip()[:150]}")
            if write:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
        is_python = path.suffix == ".py"
        for number, what, line in leftovers(new, is_python):
            notes.append(f"{path}:{number}: {what}: {line[:140]}")
        if is_python:
            for number in unraw_backslashes(new):
                notes.append(f"{path}:{number}: a single \\ before a digit outside a raw string")
    print(f"\n{total} places {'rewritten' if write else 'would be rewritten'}")
    print(f"\n{len(notes)} for a look by hand:")
    for note in notes:
        print("   ", note)


if __name__ == "__main__":
    main(sys.argv[1:])
