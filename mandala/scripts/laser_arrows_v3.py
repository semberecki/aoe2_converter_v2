r"""Laser Beam Arrows v3: v2 rebuilt on the official SLD release of the mod.

v2 (laser_arrows_v2.py) was built on Zetnus's copy of the 2021 event mod, 16
SMX files. The official mod itself, "[Feb2021] Laser Beam Arrows" by AoE
Official (16 SLD files, in input_data\9_event_mods\earlier_copies\official_mods\shanavii), has the same
pictures in the game's present format - but for one file: its p_spear
(x1 and x2) is a grey beam in the player's colour that flies the same arc
whichever way it is shot, 40 % longer than the spear. So v3 takes:

* 14 files of the official mod, byte for byte (OFFICIAL);
* p_spear from Zetnus's SMX, the blue laser, written anew as SLD (FROM_SMX);
* the Blackwood Archer's files as copies of the official arrow files (COPIES
  of v2, now .sld);
* the War Chariot's files shrunk as in v2 (SHRUNK, SMALL): the spear from
  Zetnus's SMX, its fire and shadow from the official SLDs.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\laser_arrows_v3.py          build the mod and the check picture

The mod goes to OUTPUT / NAME, the check picture next to it. A second folder,
OUTPUT / OFFICIAL_SPEAR, is the same mod with the official p_spear files put
back (the user's wish, 2026-12-04, to try them in the game): skirmishers and
genitours throw p_spear.
"""
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import sld  # noqa: E402
from mandala import modinfo  # noqa: E402
import official_mods_review as review  # noqa: E402
import laser_arrows_v2 as v2  # noqa: E402

# ---------------------------------------------------------------- settings
OFFICIAL = (PROJECT.parent / "input_data" / "9_event_mods" / "earlier_copies" / "official_mods" / "shanavii"
            / "21037_[Feb2021] Laser Beam Arrows")
SMX = review.MODS / review.LASER            # Zetnus's copy, for the spear
OUTPUT = PROJECT.parent / "output" / "7_effects" / "laser_arrows"
NAME = "[sempire] Laser Beam Arrows v3"
TITLE = NAME
DESCRIPTION = ("Laser beam arrows from the February 2021 event, on the official SLD files. "
               "v3 (2026-12-04): the spear laser is the blue one of the event again (the "
               "official SLD file is grey and flies one way only); the Blackwood Archer, its "
               "elite and the War Chariot shoot lasers too, as in v2.")
FROM_SMX = ("p_spear",)         # the official file of these is broken: taken from the SMX
COPIES = v2.COPIES
SHRUNK = v2.SHRUNK              # at v2.SMALL
# the same mod with the official files of FROM_SMX put back, to try them in the game
OFFICIAL_SPEAR = NAME + " official spear"
OFFICIAL_SPEAR_DESCRIPTION = ("Laser beam arrows from the February 2021 event: all 16 official SLD files "
                              "as they are, the spear of the skirmishers included (grey, player colour). "
                              "The Blackwood Archer, its elite and the War Chariot shoot lasers too, as in v2.")
OVERWRITE = True
# -------------------------------------------------------------------------

GRAPHICS = review.GRAPHICS
SIZES = ("x1", "x2")


def source(name, size):
    """The file a picture is taken from: Zetnus's SMX for FROM_SMX, else the official SLD."""
    if name in FROM_SMX:
        return SMX / GRAPHICS / f"{name}_{size}.smx"
    return OFFICIAL / GRAPHICS / f"{name}_{size}.sld"


def write_plain(job):
    """An SMX file's picture and shadow as an SLD, nothing else of it carried over."""
    path, target = job
    frames = [type(f)(f.anchor_x, f.anchor_y, f.rgb, f.alpha, shadow=f.shadow)
              for f in sld.read_sprite_frames(path)]
    written = sld.write_frames(target, frames, overwrite=OVERWRITE)
    return f"{target.name}: {written.frames} frames, {written.blocks} blocks (from {path.name})"


def build():
    folder = OUTPUT / NAME
    graphics = folder / GRAPHICS
    if folder.exists() and OVERWRITE:
        shutil.rmtree(folder)
    graphics.mkdir(parents=True)
    plain, copied = [], 0
    for path in sorted((OFFICIAL / GRAPHICS).glob("*.sld")):
        name, size = path.stem.rsplit("_", 1)
        if name in FROM_SMX:
            plain.append((source(name, size), graphics / path.name))
        else:
            shutil.copy2(path, graphics / path.name)
            copied += 1
    print(f"{copied} files of the official mod copied")
    for new, old in COPIES.items():
        for size in SIZES:
            shutil.copy2(source(old, size), graphics / f"{new}_{size}.sld")
            print(f"{new}_{size}.sld = {old}_{size}.sld")
    shrunk = [(source(old, size), graphics / f"{new}_{size}.sld")
              for new, old in SHRUNK.items() for size in SIZES]
    with ProcessPoolExecutor(len(plain) + len(shrunk)) as pool:
        for line in pool.map(write_plain, plain):
            print(line)
        for line in pool.map(v2.write_shrunk, shrunk):
            print(line)
    shutil.copy2(OFFICIAL / "thumbnail.jpg", folder / "thumbnail.jpg")
    info = json.loads((OFFICIAL / "info.json").read_text(encoding="utf-8"))
    info.update({"Title": TITLE, "Description": DESCRIPTION, "CacheStatus": 0})
    modinfo.write(folder / "info.json", info, compact=True)
    return graphics


def build_official_spear(built):
    """A copy of the built mod with the official files of FROM_SMX in place of ours."""
    folder = OUTPUT / OFFICIAL_SPEAR
    shutil.copytree(built, folder, dirs_exist_ok=True)      # the same file names every time
    for name in FROM_SMX:
        for size in SIZES:
            official = OFFICIAL / GRAPHICS / f"{name}_{size}.sld"
            shutil.copy2(official, folder / GRAPHICS / official.name)
            print(f"{OFFICIAL_SPEAR}: {official.name} = the official file")
    info = json.loads((folder / "info.json").read_text(encoding="utf-8"))
    info.update({"Title": OFFICIAL_SPEAR, "Description": OFFICIAL_SPEAR_DESCRIPTION})
    modinfo.write(folder / "info.json", info, compact=True)
    return folder


def check(graphics):
    """v3's files next to the official ones, v2's and the game's."""
    v2_graphics = v2.OUTPUT / v2.NAME / GRAPHICS

    def of(folder, name):
        for ending in (".sld", ".smx"):
            if (folder / f"{name}{ending}").is_file():
                return folder / f"{name}{ending}"
        return None

    bands = []
    for x in ("x2", "x1"):
        for kind in review.KINDS + list(COPIES)[:1] + list(SHRUNK):
            rows = [("v3", of(graphics, f"{kind}_{x}")),
                    ("official SLD", of(OFFICIAL / GRAPHICS, f"{kind}_{x}")),
                    ("v2", of(v2_graphics, f"{kind}_{x}")),
                    ("game", review.game_file(f"{kind}_{x}"))]
            bands.append(review.band(f"{kind}_{x}, frame 6", rows, review.directions(rows[0][1], 5)))
            if kind in FROM_SMX or kind in SHRUNK:
                bands.append(review.band(f"{kind}_{x}, direction 5", rows, review.flight(rows[0][1], 4)))
    return review.stack(bands, OUTPUT / "check_v3.png")


def main():
    graphics = build()
    build_official_spear(OUTPUT / NAME)
    for path in sorted(graphics.iterdir()):
        game = review.game_file(path.stem)
        count = len(sld.read_sprite_frames(path))
        expected = len(sld.read_sprite_frames(game)) if game else None
        mark = "" if count == expected else f"  <-- the game's has {expected}"
        print(f"{path.name:32s} {count:4d} frames{mark}")
    print(check(graphics))


if __name__ == "__main__":
    main()
