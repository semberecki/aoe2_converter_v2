r"""The topic folders in scripts and documents rewritten to their numbered names.

    python rewrite_numbers.py <file or folder> ...            what would change, nothing written
    python rewrite_numbers.py --write <file or folder> ...    the same, written

The third step's counterpart of rewrite_flat.py; the table is
number_topics.py's. A topic is rewritten where it stands as a folder of
`output` or of `input/game`, as text (`output/animals/icons`,
`input\game\priests`) or as the parts of a Python path
(`"output" / "animals"`). It is not rewritten where the name stands alone
(`"animals"` as a group of unit_icons.py, `scripts/animal_mod.py`).

Listed for a look by hand afterwards:

* in .py files, a quoted string that starts with a topic's old name (the
  tables of mod_map.py and unit_icons.py hold paths below `output` that way);
* in .py files, a string that is not raw and holds a single \ before a digit
  (`"output\05_animals"` would be read as an octal escape);
* anywhere, `output/<name>` or `input/game/<name>` whose name has no number.
"""
import io
import re
import sys
import tokenize
from pathlib import Path

from number_topics import NUMBERED, SIDES
from rewrite_flat import patterns, rewrite
from rewrite_paths import files_of

OLD = "|".join(sorted(map(re.escape, NUMBERED), key=len, reverse=True))
QUOTED = re.compile(rf"""["'](?:{OLD})["'/\\]""")
BARE = re.compile(r"(?<![A-Za-z0-9_])(?:output|input(?:\\\\|\\|/)game)(?:\\\\|\\|/)(?!\d\d_)[a-z][a-z_]+")
PLACEHOLDER = re.compile(r"(?:output|game)(?:\\\\|\\|/)(?:topic|name)\b")


def rules():
    table = {f"{side}/{topic}": f"{side}/{name}" for topic, name in NUMBERED.items() for side in SIDES}
    return sorted(table.items(), key=lambda rule: -len(rule[0]))


def octal_hazards(text):
    """Lines of .py source where a string that is not raw holds a single \\ before a digit."""
    found = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.STRING:
                prefix = re.match(r"[A-Za-z]*", token.string).group(0).lower()
                if "r" not in prefix and re.search(r"(?<!\\)\\\d\d_", token.string):
                    found.append(token.start[0])
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return found


def main(argv):
    write = "--write" in argv
    compiled = [(patterns(old), new) for old, new in rules()]
    total, notes = 0, []
    for path in files_of(a for a in argv if a != "--write"):
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        new, changes = rewrite(text, compiled)
        if changes:
            total += changes
            print(f"{path}: {changes}")
            for before, after in zip(text.splitlines(), new.splitlines()):
                if before != after:
                    print(f"    - {before.strip()[:170]}\n    + {after.strip()[:170]}")
            if write:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
        python = path.suffix == ".py"
        for number, line in enumerate(new.splitlines(), 1):
            if python and QUOTED.search(line):
                notes.append(f"{path}:{number}: quoted: {line.strip()[:160]}")
            if BARE.search(line) and not PLACEHOLDER.search(line):
                notes.append(f"{path}:{number}: no number: {line.strip()[:160]}")
        if python:
            notes += [f"{path}:{number}: a single \\ before a digit outside a raw string"
                      for number in octal_hazards(new)]
    print(f"\n{total} places {'rewritten' if write else 'would be rewritten'}")
    print(f"\n{len(notes)} for a look by hand:")
    for note in notes:
        print("   ", note)


if __name__ == "__main__":
    main(sys.argv[1:])
