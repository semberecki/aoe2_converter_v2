r"""All the animal changes in one mod for the game: "[sempire] animal icons v8".

v2 (2026-12-02): the small hunt's and the unlurable hunt's icons with a thick dark-green
border instead of red. v3 (2026-12-03): the herd's icons - the sheep and the cow - with a
thick gold border too, and the javelina's icon a brighter brown.
v4 (2026-12-05): the campaigns' monkey boy without the warning sign - the mod no longer
holds his files, so he is the game's. v5 (2026-12-19): the small hunt's deer golden instead
of brown, brighter on the grass (the user's deer-gold.png). v6 (the same day): the deer
cream instead (deer-cream.png) and a quarter larger. v7 (2026-12-20): the white llama
(Llama B) is Alfred the alpaca too. v8 (2026-12-21): Alfred with a ring in his owner's
colour at his feet, standing and walking. The earlier versions, made before,
are left as they were in OUTPUT as "[sempire] animal icons" and "... v2" to "... v7"
(this script does not touch them).

    .venv\Scripts\python.exe scripts\animal_mod.py

Run it after unit_icons.py, stand_in_animals.py and golden_sheep_icons.py (on
super, then the SLD files fetched): it only copies what they wrote, and stops
if a file is missing. Written to OUTPUT/MOD_NAME, a folder that goes as it is
into the game's mods\local:

    resources/_common/drs/graphics/   the SLD files
    info.json                         what the mod does
    thumbnail.png                     each kind of animal with its icon

The mod holds, in this order, each later one in place of what is already there:

    1. every animal of output/05_animals/icons (unit_icons.py): an icon above every
       hunted, herded and dangerous animal, the unlurable hunt half again as
       large, the herded chickens with a ring in their owner's colour;
    2. STAND_INS - other animals in place of the game's, with the same icons:
       Santa's reindeer for the deer and golden sheep for the sheep (the official
       mods' files, the standing, walking and running ones in x2 with the icon),
       Alfred the alpaca for the llama and the white llama (stand_in_animals.py).

Only the high-resolution graphics (x2) have the icons; at standard graphics
(x1) the animals are the game's - or the official mods' reindeer and golden
sheep, which the mod holds in x1 too.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from mandala import sld
from mandala import modinfo  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animal_previews  # noqa: E402 - how a frame looks on grass
import unit_icons  # noqa: E402 - the groups and their results

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
ANIMALS = PROJECT.parent / "output" / "05_animals" / "icons"         # what unit_icons.py wrote
ANIMALS2 = PROJECT.parent / "output" / "05_animals" / "stand_ins"       # reindeer/, alfred/, alfred_white/ (stand_in_animals.py),
                                                        # golden_sheep/ (golden_sheep_icons.py)
OFFICIAL = PROJECT.parent / "input" / "mods_official"   # the official mods: <event>/official/<mod>
REINDEERS = OFFICIAL / "2022_12_Frosty_Friends_from_the_North" / "official" / "126035_[FrostyFriends] Reindeers"
GOLDEN_SHEEP = OFFICIAL / "2022_08_Dress_to_Impress" / "official" / "96732_[DressToImpress] Golden Sheep"
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"
OUTPUT = PROJECT.parent / "output" / "05_animals" / "mod"
MOD_NAME = "[sempire] animal icons v8"
DATE = "2026-12-21"

STAND_INS = [
    # (in place of, the official mod whose files all go in first (None: none),
    #  the files with the icon that go in after them, how many there are)
    ("the deer", REINDEERS, ANIMALS2 / "reindeer", 6),
    ("the llama", None, ANIMALS2 / "alfred", 4),
    ("the white llama", None, ANIMALS2 / "alfred_white", 4),
    ("the sheep", GOLDEN_SHEEP, ANIMALS2 / "golden_sheep", 3),
]

DESCRIPTION = (
    "An icon above every hunted, herded and dangerous animal, so you can tell at a glance what "
    f"it is ({DATE}):\n"
    "- big hunt: a pig's head above the boar and the tapir; the elk, walrus, rhino, elephant "
    "and javelina their own\n"
    "- small hunt (deer, zebra, ostrich, ibex, gazelle, argali, mouflon, guanaco, rhea, seal): "
    "a cream deer with a dark green border, a quarter larger than the other icons\n"
    "- hunt that cannot be lured (wild chickens, hares, peacock, pheasant): a chicken with a "
    "dark green border; these animals are also drawn half again as large, dying and dead too\n"
    "- foxes, which give gold: a golden fox's head\n"
    "- herdables (sheep, goat, llamas, turkey, pig, goose, capybara): a white sheep with a gold "
    "border; the cows and the water buffalo a cow with a gold border\n"
    "- herded chickens: a ring in their owner's colour at their feet, and the sheep\n"
    "- predators (wolves, bears, big cats, crocodiles, komodo dragon, snakes): a warning "
    "sign\n\n"
    "And three animals in place of the game's, with the same icons:\n"
    "- the deer are Santa's reindeer, with scarf and red nose (the official mod "
    "\"[FrostyFriends] Reindeers\", 126035, by AoE Official)\n"
    "- the sheep have a golden fleece (the official mod \"[DressToImpress] Golden Sheep\", "
    "96732, by AoE Official)\n"
    "- the llama and the white llama are Alfred the alpaca, of the campaigns, his animations "
    "given as many frames as the game expects of a llama, with a ring in his owner's colour at "
    "his feet, as only the band of his crown shows it otherwise\n\n"
    "The icons are drawn into the animals' own graphics, every one just on top of the health "
    "bar the game shows over a selected animal, on every frame of standing, walking, running "
    "and attacking; dying and dead animals have none. v2: the small hunt's and the unlurable "
    "hunt's icons have a thick dark green border instead of red. v3: the herd's, a thick gold "
    "one, and the javelina's icon a brighter brown. v4: the campaigns' monkey boy has no "
    "warning sign any more. v5: the small hunt's deer is golden instead of brown, easier to "
    "see. v6: it is cream and a quarter larger. v7: the white llama is Alfred too. v8: Alfred has a ring in his owner's colour. "
    "High-resolution graphics (x2) only: at standard graphics the animals are the game's, or "
    "the official mods' reindeer and golden sheep. Turn off other mods that change the same "
    "animals, the two official ones among them.")
AUTHOR = "[sempire]; reindeer and golden sheep by AoE Official"

# the thumbnail: these animals, each with its icon, and what it stands for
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


def font(size):
    try:
        return ImageFont.truetype(str(FONT), size)
    except OSError:
        return ImageFont.load_default()


def thumbnail(graphics, columns=4, rows=2, scale=1.5):
    """The mod's own animals with their icons on grass, each with a label below."""
    width, height = THUMBNAIL
    cell_w, cell_h = width // columns, height // rows
    picture = Image.new("RGB", THUMBNAIL, GRASS)
    draw = ImageDraw.Draw(picture)
    for index, (label, stem) in enumerate(THUMBNAIL_ANIMALS):
        frames = sld.read_frames(graphics / f"{stem}.sld")
        frame = frames[2 * (len(frames) // 16)]
        x0, y0 = (index % columns) * cell_w, (index // columns) * cell_h
        image = Image.fromarray(animal_previews.on_grass(frame))
        image = image.resize((round(image.width * scale), round(image.height * scale)),
                             Image.LANCZOS)
        ground = y0 + cell_h - 62                   # where the anchor goes
        picture.paste(image, (x0 + cell_w // 2 - round(frame.anchor_x * scale),
                              ground - round(frame.anchor_y * scale)))
        size = draw.textbbox((0, 0), label, font=font(30))
        draw.text((x0 + (cell_w - size[2]) // 2, y0 + cell_h - 44), label, fill=(255, 255, 255),
                  font=font(30))
    return picture


def copy_all(paths, graphics):
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise SystemExit(f"missing, run the scripts that make them first: {missing[:5]}")
    for path in paths:
        shutil.copy2(path, graphics / path.name)


def main(output=OUTPUT):
    mod = output / MOD_NAME
    graphics = mod / GRAPHICS
    if graphics.exists():
        shutil.rmtree(graphics)
    graphics.mkdir(parents=True)
    # 1. the animals of unit_icons.py
    wanted = sorted({source.name for group in unit_icons.GROUPS if group.folder == "animals"
                     for source in unit_icons.sources(group.folder, group.pattern)})
    extra = sorted({path.name for path in ANIMALS.glob("*.sld")} - set(wanted))
    if extra:
        print(f"left out, made by no group of unit_icons.py: {extra}")
    copy_all([ANIMALS / name for name in wanted], graphics)
    print(f"{len(wanted)} files of output/05_animals/icons")
    # 2. the stand-ins, in place of the game's animals
    for place, official, ours, count in STAND_INS:
        files = sorted((official / GRAPHICS).glob("*.sld")) if official else []
        with_icon = sorted(ours.glob("*.sld"))
        if len(with_icon) != count:
            raise SystemExit(f"{ours}: {len(with_icon)} SLD files, not {count}")
        names = {path.name for path in files} | {path.name for path in with_icon}
        replaced = sum((graphics / name).is_file() for name in names)
        copy_all(files, graphics)
        copy_all(with_icon, graphics)
        source = f"{len(files)} of {official.name}, " if official else ""
        print(f"in place of {place}: {len(names)} files ({source}{len(with_icon)} of "
              f"output/05_animals/stand_ins/{ours.name}), {replaced} of them in place of the above")
    thumbnail(graphics).save(mod / "thumbnail.png")
    modinfo.write(mod / "info.json", {
        "Author": AUTHOR, "CacheStatus": 0, "Description": DESCRIPTION, "Title": MOD_NAME})
    files = list(graphics.glob("*.sld"))
    print(f"{mod}: {len(files)} files, {sum(p.stat().st_size for p in files) / 2**20:.0f} MB")


if __name__ == "__main__":
    main()
