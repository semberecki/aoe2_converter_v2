"""A list of every file under a folder: hash, size, path. Reads only.

    python manifest.py <folder> <list.tsv> [subfolder ...]

Without subfolders the whole folder is listed; with them only those (for
example `input_data output`). One line per file, sorted by path:

    <blake2b-128 hash> TAB <size in bytes> TAB <path relative to the folder, with />

Empty folders are listed too, with the hash `-` and the size `dir`, so that a
move that loses an empty folder shows up. Two lists are compared with
`compare_manifests.py`.
"""
import hashlib
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

THREADS = 12
BLOCK = 1 << 20


def digest(path):
    h = hashlib.blake2b(digest_size=16)
    with open(path, "rb") as fh:
        while True:
            block = fh.read(BLOCK)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def long_path(path):
    """Windows opens paths beyond 260 characters only with this prefix."""
    path = os.path.abspath(path)
    if os.name == "nt" and not path.startswith("\\\\?\\"):
        return "\\\\?\\" + path
    return path


def main(argv):
    root = Path(long_path(argv[0]))
    target = Path(argv[1])
    tops = argv[2:] or [""]
    files, empty = [], []
    for top in tops:
        for here, folders, names in os.walk(root / top):
            if not folders and not names:
                empty.append(Path(here).relative_to(root).as_posix())
            for name in names:
                files.append(Path(here) / name)
    print(f"{len(files)} files, {len(empty)} empty folders under {argv[0]}", flush=True)

    def one(path):
        return digest(path), path.stat().st_size, path.relative_to(root).as_posix()

    lines = []
    with ThreadPoolExecutor(THREADS) as pool:
        for count, (h, size, rel) in enumerate(pool.map(one, files), 1):
            lines.append((rel, f"{h}\t{size}\t{rel}"))
            if count % 25000 == 0:
                print(count, flush=True)
    lines += [(rel, f"-\tdir\t{rel}") for rel in empty]
    lines.sort()
    target.write_text("\n".join(line for _, line in lines) + "\n", encoding="utf-8")
    total = sum(int(line.split("\t")[1]) for _, line in lines if "\tdir\t" not in line)
    print(f"written {target}: {len(files)} files, {total / 1e9:.2f} GB", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
