r"""The animals as mods for the game: everything unit_icons.py and stand_in_animals.py made for them.

    .venv\Scripts\python.exe scripts\animal_mods.py

Run it after unit_icons.py, stand_in_animals.py and golden_sheep_icons.py (on
super, then the SLD files fetched): it only copies what they wrote, and stops
if a file is missing. Written to OUTPUT, one folder for each mod, each going as
it is into the game's mods\local:

    [sempire] animal icons                  the full mod: every animal of output/animals
    [sempire] official 126035_[FrostyFriends] Reindeers - with icon
    [sempire] Alfred the alpaca as the llama - with icon
    [sempire] official 96732_[DressToImpress] Golden Sheep - with icon

The full mod has an icon above every hunted, herded and dangerous animal, the
unlurable hunt half again as large, and the herded chickens' ring in their
owner's colour. The other three are add-ons: each puts another animal in the
place of one of the game's - the reindeer for the deer, Alfred for the llama,
the golden sheep for the sheep - with the same icon, and so replaces files of
the full mod. Put those that are wanted above it in the game's mod list.

Every mod gets an info.json and a thumbnail (thumbnail.png, drawn from its own
files, or the official mod's). Only the high-resolution graphics (x2) have the
icons; at standard graphics (x1) the game's animals are shown as they are.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from mandala import sld

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unit_icons  # noqa: E402 - the groups and their results

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
ANIMALS = PROJECT.parent / "output" / "animals"         # what unit_icons.py wrote
STAND_INS = PROJECT.parent / "output" / "animals2"      # reindeer/, alfred/ (stand_in_animals.py),
                                                        # golden_sheep/ (golden_sheep_icons.py)
OUTPUT = PROJECT.parent / "output" / "animal_mods"
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"
SPECIAL = PROJECT.parent / "input_data" / "animals_special"     # the official mods
REINDEER_MOD = SPECIAL / "126035_[FrostyFriends] Reindeers"
GOLDEN_SHEEP_MOD = SPECIAL / "96732_[DressToImpress] Golden Sheep"
DATE = "2026-12-02"

FULL = "[sempire] animal icons"
REINDEER = "[sempire] official 126035_[FrostyFriends] Reindeers - with icon"
ALFRED = "[sempire] Alfred the alpaca as the llama - with icon"
GOLDEN_SHEEP = "[sempire] official 96732_[DressToImpress] Golden Sheep - with icon"

FULL_DESCRIPTION = (
    "An icon above every hunted, herded and dangerous animal, so you can tell at a glance what "
    f"it is ({DATE}):\n"
    "- big hunt: a pig's head above the boar, tapir, walrus and elk; the rhino and the elephant "
    "their own; the javelina its own, level with the rhino's\n"
    "- small hunt (deer, zebra, ostrich, ibex, gazelle, argali, mouflon, guanaco, rhea, seal): "
    "a deer, all at one height\n"
    "- hunt that cannot be lured (wild chickens, hares, peacock, pheasant): a chicken; these "
    "animals are also drawn half again as large, dying and dead too\n"
    "- foxes, which give gold: a golden fox's head\n"
    "- herdables (sheep, goat, llamas, turkey, pig, goose, capybara): a white sheep; the cows "
    "and the water buffalo a cow; all at one height\n"
    "- herded chickens: a ring in their owner's colour at their feet, and the sheep\n"
    "- predators (wolves, bears, big cats, crocodiles, komodo dragon, snakes) and the "
    "campaigns' monkey boy: a warning sign\n\n"
    "The icons are drawn into the animals' own graphics, at a fixed place above each kind, "
    "on every frame of standing, walking, running and attacking; dying and dead animals have "
    "none. High-resolution graphics (x2) only: at standard graphics the animals are the "
    "game's. Turn off other mods that change the same animals. Add-ons with the same icons: "
    "the reindeer for the deer, Alfred the alpaca for the llama, the golden sheep for the "
    "sheep - put them above this one in the mod list.")
REINDEER_DESCRIPTION = (
    "Gaia deer replaced by Santa's reindeer, with scarf and red nose - and a deer icon above "
    "them.\n\n"
    "The official mod \"[FrostyFriends] Reindeers\" (126035, by AoE Official) with the icon "
    f"that \"[sempire] animal icons\" draws above all small hunt, at the same size and height "
    f"({DATE}), on every standing, walking and running reindeer. The icon is in the "
    "high-resolution graphics (x2) only; at standard graphics (x1), and dying and dead, the "
    "reindeer are the official mod's, file for file. Turn the official one off when using "
    "this one, and put it above \"[sempire] animal icons\": both replace the deer.")
ALFRED_DESCRIPTION = (
    "Alfred the alpaca, of the campaigns, in place of the llama - with the sheep icon that "
    "\"[sempire] animal icons\" draws above all herd animals, at the same size and height "
    f"({DATE}).\n\n"
    "Alfred's own animations, with as many frames as the game expects of a llama: he walks "
    "with 45 of his 60 frames a direction, dies and decays with 30 of his 60, his frames as "
    "they are. High-resolution graphics (x2) only: at standard graphics the llama is the "
    "game's. The white llama stays a llama. Put this mod above \"[sempire] animal icons\": "
    "both replace the llama.")
GOLDEN_SHEEP_DESCRIPTION = (
    "Sheep have a golden fleece - and a sheep icon above them.\n\n"
    "The official mod \"[DressToImpress] Golden Sheep\" (96732, by AoE Official) with the icon "
    "that \"[sempire] animal icons\" draws above all herd animals, at the same size and height "
    f"({DATE}), on every standing and walking sheep. The icon is in the high-resolution "
    "graphics (x2) only; at standard graphics (x1), and dying and dead, the sheep are the "
    "official mod's, file for file. Turn the official one off when using this one, and put it "
    "above \"[sempire] animal icons\": both replace the sheep.")

# the full mod's thumbnail: these animals, each with its icon, and what it stands for
THUMBNAIL_ANIMALS = [
    ("big hunt", "a_hunt_boar_idleA_x2"), ("medium hunt", "a_hunt_javelina_idleA_x2"),
    ("small hunt", "a_hunt_deer_idleA_x2"), ("unlurable hunt", "a_hunt_chicken_A_idleA_x2"),
    ("gold hunt", "a_hunt_fox_red_idleA_x2"), ("herdables", "a_herd_sheep_idleA_x2"),
    ("herded chickens", "a_herd_chicken_brown_idleA_x2"), ("predators", "a_pred_wolf_idleA_x2"),
]
THUMBNAIL = (1280, 720)
GRASS = (92, 122, 60)
FONT = Path("C:/Windows/Fonts/arial.ttf")
# -------------------------------------------------------------------------


def on_grass(frame):
    """A frame as the game shows it to the blue player, on grass (see animal_previews.py)."""
    import animal_previews
    return animal_previews.on_grass(frame)


def font(size):
    try:
        return ImageFont.truetype(str(FONT), size)
    except OSError:
        return ImageFont.load_default()


def standing_frame(path, direction=2):
    """One frame of an animation: its ``direction`` of 16, the first frame of it."""
    frames = sld.read_frames(path)
    return frames[direction * (len(frames) // 16)]


def thumbnail(cells, columns, rows, scale):
    """Animals with their icons on grass, ``columns`` x ``rows``, each with a label below."""
    width, height = THUMBNAIL
    cell_w, cell_h = width // columns, height // rows
    picture = Image.new("RGB", THUMBNAIL, GRASS)
    draw = ImageDraw.Draw(picture)
    for index, (label, frame) in enumerate(cells):
        x0, y0 = (index % columns) * cell_w, (index // columns) * cell_h
        image = Image.fromarray(on_grass(frame))
        image = image.resize((round(image.width * scale), round(image.height * scale)),
                             Image.LANCZOS)
        ground = y0 + cell_h - 62                   # where the anchor goes
        left = x0 + cell_w // 2 - round(frame.anchor_x * scale)
        top = ground - round(frame.anchor_y * scale)
        picture.paste(image, (left, top))
        if label:
            size = draw.textbbox((0, 0), label, font=font(30))
            draw.text((x0 + (cell_w - size[2]) // 2, y0 + cell_h - 44), label,
                      fill=(255, 255, 255), font=font(30))
    return picture


def write_info(mod, title, description, author):
    (mod / "info.json").write_text(json.dumps({
        "Author": author, "CacheStatus": 0, "Description": description, "Title": title},
        indent=1), encoding="utf-8")


def fresh_graphics(mod):
    graphics = mod / GRAPHICS
    if graphics.exists():
        shutil.rmtree(graphics)
    graphics.mkdir(parents=True)
    return graphics


def copy_all(paths, graphics):
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise SystemExit(f"missing, run the scripts that make them first: {missing[:5]}")
    for path in paths:
        shutil.copy2(path, graphics / path.name)


def full_mod(output):
    """Every animal of output/animals that a group of unit_icons.py writes there."""
    mod = output / FULL
    graphics = fresh_graphics(mod)
    wanted = sorted({source.name for group in unit_icons.GROUPS if group.folder == "animals"
                     for source in unit_icons.sources(group.folder, group.pattern)})
    there = {path.name for path in ANIMALS.glob("*.sld")}
    extra = sorted(there - set(wanted))
    if extra:
        print(f"  left out, made by no group of unit_icons.py: {extra}")
    copy_all([ANIMALS / name for name in wanted], graphics)
    cells = [(label, standing_frame(ANIMALS / f"{stem}.sld")) for label, stem in THUMBNAIL_ANIMALS]
    thumbnail(cells, 4, 2, 1.5).save(mod / "thumbnail.png")
    write_info(mod, FULL, FULL_DESCRIPTION, "[sempire]")
    return mod, len(wanted)


def official_with_icons(output, title, official, results, description, at_least):
    """An official mod's files, with the SLD files of ``results`` - the same animals with
    the icon - in place of its own, its thumbnail and an info.json of our own."""
    mod = output / title
    graphics = fresh_graphics(mod)
    files = sorted((official / GRAPHICS).glob("*.sld"))
    ours = sorted(results.glob("*.sld"))
    unknown = [path.name for path in ours if not (official / GRAPHICS / path.name).is_file()]
    if len(ours) < at_least or unknown:
        raise SystemExit(f"{title}: {len(ours)} files in {results} (wanted {at_least} or more), "
                         f"not in the official mod: {unknown}")
    copy_all(files, graphics)
    copy_all(ours, graphics)
    picture = next(official.glob("thumbnail.*"))
    shutil.copy2(picture, mod / picture.name)
    write_info(mod, title, description, "AoE Official; icon by [sempire]")
    return mod, len(files)


def reindeer_mod(output):
    """The official reindeer mod, its living x2 reindeer with the icon (stand_in_animals.py
    writes those, and copies the dying and dead as they are)."""
    return official_with_icons(output, REINDEER, REINDEER_MOD, STAND_INS / "reindeer",
                               REINDEER_DESCRIPTION, at_least=4)


def golden_sheep_mod(output):
    """The official golden sheep mod, its living x2 sheep with the icon (golden_sheep_icons.py)."""
    return official_with_icons(output, GOLDEN_SHEEP, GOLDEN_SHEEP_MOD, STAND_INS / "golden_sheep",
                               GOLDEN_SHEEP_DESCRIPTION, at_least=3)


def alfred_mod(output):
    """Alfred's files as the llama's (stand_in_animals.py), dying and dead too."""
    mod = output / ALFRED
    graphics = fresh_graphics(mod)
    files = sorted((STAND_INS / "alfred").glob("a_herd_llama_*_x2.sld"))
    if len(files) != 4:
        raise SystemExit(f"Alfred: {len(files)} files in {STAND_INS / 'alfred'}, not 4: "
                         f"run stand_in_animals.py first")
    copy_all(files, graphics)
    idle = STAND_INS / "alfred" / "a_herd_llama_idleA_x2.sld"
    cells = [(None, standing_frame(idle, direction)) for direction in (2, 6, 10)]
    picture = thumbnail(cells, 3, 1, 2.2)
    ImageDraw.Draw(picture).text((40, 30), "Alfred the alpaca as the llama", fill=(255, 255, 255),
                                 font=font(48))
    picture.save(mod / "thumbnail.png")
    write_info(mod, ALFRED, ALFRED_DESCRIPTION, "[sempire]")
    return mod, len(files)


def main(output=OUTPUT):
    output.mkdir(parents=True, exist_ok=True)
    for make in (full_mod, reindeer_mod, alfred_mod, golden_sheep_mod):
        mod, count = make(output)
        size = sum(path.stat().st_size for path in (mod / GRAPHICS).iterdir()) / 2**20
        print(f"{mod.name}: {count} files, {size:.0f} MB")
    print(f"-> {output}")


if __name__ == "__main__":
    main()
