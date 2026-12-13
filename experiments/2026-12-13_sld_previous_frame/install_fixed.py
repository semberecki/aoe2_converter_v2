"""Put the rebuilt SLD files into the installed mods and mark the fixed mods "sld_fix".

    python install_fixed.py <mods\local> <output folder>           say what would be done
    python install_fixed.py <mods\local> <output folder> install   do it (the game closed)

Uses compare_builds.MODS (installed mod -> where its rebuilt files lie). A file is copied when
the rebuilt one exists and has other bytes; files in a mod's side folders are left alone. A mod
with a copied file - and those in ALREADY, fixed earlier the same day - gets MARK at the start
of the description in its info.json (and in the info.json of its folder in output, where there
is one of the same name), once. The text is changed in place: the rest of the file stays as
the game wrote it.
"""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare_builds import G, MODS, installed, long  # noqa: E402

MARK = "sld_fix 2026-12-13. "
EXTRA = {   # rebuilt the same day, not in compare_builds.MODS
    "[sempire] Ismail on Savar Horse as Elite Mameluke":
        ["33_ismail_on_savar/[sempire] Ismail on Savar Horse as Elite Mameluke/" + G],
    "[sempire] town center farms - mill": ["03_building_farms/mill", "03_building_farms/mill_other"],
}
ALREADY = ["[sempire] town center farms - mill"]        # its files were installed earlier
KEY = re.compile(r'"Description":\s*"')        # as the game writes it, or indented


def same(a, b):
    return os.path.getsize(a) == os.path.getsize(b) and open(a, "rb").read() == open(b, "rb").read()


def mark(path, do):
    """Put MARK at the start of the description; say what happened."""
    if not os.path.isfile(path):
        return "no info.json"
    text = open(path, encoding="utf-8").read()
    found = KEY.findall(text)
    if len(found) != 1:
        return "NOT MARKED: no single Description"
    key = found[0]
    if key + MARK in text:
        return "marked already"
    text = text.replace(key + "No Description", key, 1).replace(key, key + MARK, 1)
    if do:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    return "marked"


def main(mods, output, do):
    total = 0
    for mod, folders in {**MODS, **EXTRA}.items():
        graphics = long(os.path.join(installed(mods, mod), G))
        copied = missing = 0
        for f in sorted(os.listdir(graphics)):
            if not f.lower().endswith(".sld"):
                continue
            new = next((long(os.path.join(output, folder, f)) for folder in folders
                        if os.path.isfile(long(os.path.join(output, folder, f)))), None)
            if new is None:
                missing += 1
            elif not same(os.path.join(graphics, f), new):
                copied += 1
                if do:
                    shutil.copyfile(new, os.path.join(graphics, f))
                    assert same(os.path.join(graphics, f), new)
        total += copied
        line = f"{mod[:70]:70s} {copied:3d} files {'copied' if do else 'to copy'}, {missing} without a rebuilt file"
        if copied or mod in ALREADY:
            line += " | game: " + mark(long(os.path.join(installed(mods, mod), "info.json")), do)
            built = [os.path.join(output, folder[:-len(G) - 1], "info.json") for folder in folders
                     if folder.endswith(G) and os.path.basename(folder[:-len(G) - 1]) == mod]
            for path in built:
                line += " | output: " + mark(long(path), do)
        print(line)
    print(total, "files", "copied" if do else "to copy")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:] == ["install"])
