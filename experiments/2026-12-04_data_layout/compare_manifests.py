"""Compare two lists made by manifest.py.

    python compare_manifests.py <a.tsv> <b.tsv> [--moves moves.tsv] [--ignore PREFIX ...]

Without --moves the two lists must hold the same paths with the same hashes
(a copy against its original). With --moves (the log move_data.py writes:
`old TAB new` per line, folders and files) every path of the first list is
first rewritten by the moves, longest old path first; then the lists must
agree. Paths starting with an --ignore prefix are left out on both sides.
Exit code 0 when they agree.
"""
import sys


def read(path):
    entries = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line:
                h, size, rel = line.split("\t", 2)
                entries[rel] = (h, size)
    return entries


def moved(rel, moves):
    for old, new in moves:
        if rel == old or rel.startswith(old + "/"):
            return new + rel[len(old):]
    return rel


def main(argv):
    moves, ignore, files = [], [], []
    i = 0
    while i < len(argv):
        if argv[i] == "--moves":
            with open(argv[i + 1], encoding="utf-8") as fh:
                moves = [tuple(line.rstrip("\n").split("\t")) for line in fh if line.strip()]
            i += 2
        elif argv[i] == "--ignore":
            ignore.append(argv[i + 1])
            i += 2
        else:
            files.append(argv[i])
            i += 1
    moves.sort(key=lambda m: -len(m[0]))
    a, b = read(files[0]), read(files[1])

    def keep(entries):
        return {rel: v for rel, v in entries.items() if not any(rel.startswith(p) for p in ignore)}

    a, b = keep(a), keep(b)
    a = {moved(rel, moves): v for rel, v in a.items()}
    only_a = sorted(set(a) - set(b))
    only_b = sorted(set(b) - set(a))
    differ = sorted(rel for rel in set(a) & set(b) if a[rel] != b[rel])
    print(f"{files[0]}: {len(a)} entries; {files[1]}: {len(b)} entries")
    print(f"only in the first: {len(only_a)}; only in the second: {len(only_b)}; different content: {len(differ)}")
    for title, rels in (("only in the first", only_a), ("only in the second", only_b), ("different", differ)):
        for rel in rels[:40]:
            print(f"  {title}: {rel}")
    if only_a or only_b or differ:
        sys.exit(1)
    print("the two lists agree")


if __name__ == "__main__":
    main(sys.argv[1:])
