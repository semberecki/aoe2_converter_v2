"""How long the longest path under each data folder is, and how much room is left.

Windows long paths are off on this PC: a file whose full path passes 259
characters is skipped by Path.rglob and cannot be opened in Explorer. Run
this before a folder gets a longer name or another level.

    python path_lengths.py            the folders of input, input/game and output
    python path_lengths.py --add 3    the same, as if every folder's name grew by 3
"""
import os
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
LIMIT = 259
LONG = "\\\\?\\"


def longest(folder: Path):
    """(length, path) of the longest full path under the folder, and the number of paths."""
    best, count = (len(str(folder)), str(folder)), 0
    for root, folders, files in os.walk(LONG + str(folder)):
        for name in folders + files:
            path = os.path.join(root, name)[len(LONG):]
            count += 1
            if len(path) > best[0]:
                best = (len(path), path)
    return best, count


def folders():
    for top in ("input", "output"):
        for folder in sorted((PROJECT / top).iterdir()):
            if not folder.is_dir():
                continue
            if top == "input" and folder.name == "game":
                yield from sorted(p for p in folder.iterdir() if p.is_dir())
            else:
                yield folder


def main(arguments):
    add = int(arguments[arguments.index("--add") + 1]) if "--add" in arguments else 0
    over = 0
    for folder in folders():
        (length, path), count = longest(folder)
        length += add
        left = LIMIT - length
        over += left < 0
        name = folder.relative_to(PROJECT).as_posix()
        print(f"{name:42} {count:7} paths, longest {length:3}, room {left:4}{'   OVER' if left < 0 else ''}")
        if left < 12:
            print("    " + Path(path).relative_to(PROJECT).as_posix())
    print(f"{over} folders over the limit of {LIMIT}" + (f" with {add} more characters" if add else ""))
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
