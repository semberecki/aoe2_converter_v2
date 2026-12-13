"""Write the pairs of list.tsv as a tar stream to stdout: mods/<number>.sld, game/<name>, list.tsv."""
import os, sys, tarfile
listing = sys.argv[1]
base = "new_mandala/experiments/2026-12-13_sld_previous_frame/data/"
with tarfile.open(fileobj=sys.stdout.buffer, mode="w|") as tar:
    tar.add(listing, base + "list.tsv")
    seen = set()
    for line in open(listing, encoding="utf-8"):
        number, mod, path, original = line.rstrip("\n").split("\t")
        tar.add("\\\\?\\" + path, base + f"mods/{number}.sld")
        name = os.path.basename(original)
        if name not in seen:
            seen.add(name)
            tar.add(original, base + "game/" + name)
