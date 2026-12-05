"""When each output topic was started: its oldest files, by creation time.

For numbering the topics in the order they were developed. A rename keeps a
file's creation time, a rerun of a script does not: so the date is the oldest
file that survived, to be read next to the first commit of the topic's script
(git log --reverse --diff-filter=A -- mandala/scripts).

    python topic_dates.py           output
    python topic_dates.py input     input/game
"""
import os
import sys
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
LONG = "\\\\?\\"
PROJECT_START = datetime(2026, 11, 28).timestamp()


def dates(folder: Path):
    """The three oldest (creation time, path) of the folder's files, and the oldest change made in this project."""
    created, changed = [], None
    for root, _, files in os.walk(LONG + str(folder)):
        for name in files:
            path = os.path.join(root, name)
            status = os.stat(path)
            created.append((status.st_ctime, path[len(LONG):]))
            if status.st_mtime >= PROJECT_START and (changed is None or status.st_mtime < changed):
                changed = status.st_mtime
    return sorted(created)[:3], changed


def text(seconds):
    return datetime.fromtimestamp(seconds).strftime("%Y-%m-%d %H:%M") if seconds else "-"


def main(arguments):
    top = PROJECT / "input" / "game" if "input" in arguments else PROJECT / "output"
    rows = []
    for folder in sorted(p for p in top.iterdir() if p.is_dir()):
        oldest, changed = dates(folder)
        rows.append((oldest[0][0] if oldest else 0, folder, oldest, changed))
    for _, folder, oldest, changed in sorted(rows):
        print(f"{folder.name:24} created {text(oldest[0][0]) if oldest else '-'}   oldest change {text(changed)}")
        for when, path in oldest:
            print(f"      {text(when)}  {Path(path).relative_to(folder).as_posix()}")


if __name__ == "__main__":
    main(sys.argv[1:])
