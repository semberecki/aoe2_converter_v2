r"""Three "Unit Icon Highlighter" mods of the [sempire] set: villagers and trade, herd animals, monks (2026-12-01).

The mods in INPUT (Pasatho's Unit Icon Highlighter, Guaymallen2276's animals
and monks, HeavenlyChorus's Monks - Updated) put a plain colour behind a
unit's icon in the selection panel. Each file is the game's icon
widgetui/textures/ingame/units/NNN_50730.dds under the same number, so a mod
of them replaces the game's icon for every unit that uses that number.

Each of the three mods here takes the icons of its group from those mods as
they are and adds the ones they lack, made from the game's current icon by
``mandala.highlight`` in the same colours:

* villagers and trade - the villagers of the Chronicles civs and Puru (their
  own icons, 675-680 and 695-700; Pasatho redrew the other civs' task icons
  with a large resource, these keep the game's small one), the Donkey and the
  Junk and the Merchant Ship (trade units in no tech tree), the Ox Cart beside
  Pasatho's Ox Wagon; the fishing ship goes along in its green;
* herd animals - the Capybara;
* monks and priests - the monk of the Chronicles civs and Puru (629), the
  heroes of the monk class the mods lack (Imam, Jadwiga, Tamar, Yu Ji,
  Zhang Jue) with the gold band of the mods' heroes, and Friar Tuck /
  Archbishop (311) made anew: the mods' picture is an older one of the game's
  (a black tunic where the game's icon now has the light one that takes the
  player's colour). Of the monks both Pasatho and HeavenlyChorus drew,
  HeavenlyChorus's are taken: newer cut-outs, and the Warrior Priest on the
  same purple as the others (Pasatho's is darker).

Which units use a number comes from the game's data (empires2_x2_p1.dat):
the icon of every unit, civ by civ. The mods replace different files, so all
three can be on at once; not together with Pasatho's own mod, which replaces
the same files.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\icon_highlighter_mods.py

It writes OUTPUT/<mod>, each a folder that goes as it is into the game's
mods\local (info.json, thumbnail.png, the icons), and OUTPUT/<mod>.png, a
sheet of every icon in it beside the game's own with the units it is for.
Folders already there are replaced.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import dds                     # noqa: E402
from mandala import highlight as hl         # noqa: E402

# ---------------------------------------------------------------- settings
INPUT = PROJECT.parent / "input_data" / "portraits-from-mods"
GAME_ICONS = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\widgetui\textures\ingame\units")
OUTPUT = PROJECT.parent / "output" / "icon_highlighter_mods"
ICONS = Path("widgetui/textures/ingame/units")

PASATHO = "182390_Unit Icon Highlighter"
UPDATED = "351796_Unit Icon Highlighter (Monks) - Updated"
SOURCE_NAMES = {PASATHO: "Pasatho", UPDATED: "Monks - Updated (HeavenlyChorus)"}


def made(colour, halo=False):
    """An icon made from the game's own by mandala.highlight."""
    return ("made", colour, halo)


CHRONICLES = "Achaemenids, Athenians, Spartans, Macedonians, Thracians, Puru"
OTHERS = "All civs but " + CHRONICLES
SCENARIO = "In no tech tree (scenarios, editor)"

# number, where the icon comes from, the units, their civs or a note
VILLAGERS_AND_TRADE = [
    (15, PASATHO, "Villager (male)", OTHERS),
    (16, PASATHO, "Villager (female)", OTHERS),
    (329, PASATHO, "Builder, Repairer (female)", OTHERS),
    (330, PASATHO, "Builder, Repairer (male)", OTHERS),
    (331, PASATHO, "Farmer, Hunter, Fisherman, Forager, Shepherd, Herder (female)", OTHERS),
    (332, PASATHO, "Farmer, Hunter, Fisherman, Forager, Shepherd, Herder (male)", OTHERS),
    (333, PASATHO, "Gold Miner, Pearler (female)", OTHERS),
    (334, PASATHO, "Gold Miner, Pearler (male)", OTHERS),
    (335, PASATHO, "Stone Miner (female)", OTHERS),
    (336, PASATHO, "Stone Miner (male)", OTHERS),
    (338, PASATHO, "Lumberjack (female)", OTHERS),
    (339, PASATHO, "Lumberjack (male)", OTHERS),
    (675, made(hl.BLUE), "Villager (female)", CHRONICLES),
    (676, made(hl.BLUE), "Builder, Repairer (female)", CHRONICLES),
    (677, made(hl.BLUE), "Farmer, Hunter, Fisherman, Forager, Shepherd, Herder (female)", CHRONICLES),
    (678, made(hl.BLUE), "Gold Miner, Pearler (female)", CHRONICLES),
    (679, made(hl.BLUE), "Stone Miner (female)", CHRONICLES),
    (680, made(hl.BLUE), "Lumberjack (female)", CHRONICLES),
    (695, made(hl.BLUE), "Villager (male)", CHRONICLES),
    (696, made(hl.BLUE), "Builder, Repairer (male)", CHRONICLES),
    (697, made(hl.BLUE), "Farmer, Hunter, Fisherman, Forager, Shepherd, Herder (male)", CHRONICLES),
    (698, made(hl.BLUE), "Gold Miner, Pearler (male)", CHRONICLES),
    (699, made(hl.BLUE), "Stone Miner (male)", CHRONICLES),
    (700, made(hl.BLUE), "Lumberjack (male)", CHRONICLES),
    (34, PASATHO, "Trade Cart (empty, full)", "Every civ without a regional cart (155, 287, 288, 289)"),
    (155, PASATHO, "Trade Cart (empty, full)", "Ethiopians, Malians"),
    (287, PASATHO, "Trade Cart (empty, full)", "Aztecs, Mayans, Incas, Muisca, Mapuche, Tupi"),
    (288, PASATHO, "Trade Cart (empty, full)", "Japanese, Chinese, Mongols, Koreans, Khmer, Malay, Burmese, "
                                               "Vietnamese, Dravidians, Bengalis, Shu, Wu, Wei, Jurchens, Khitans"),
    (289, PASATHO, "Trade Cart (empty, full)", "Persians, Saracens, Turks, Indians, Berbers, Tatars, Gurjaras"),
    (23, PASATHO, "Trade Cog", ""),
    (158, made(hl.YELLOW), "Donkey (trade unit)", SCENARIO),
    (211, made(hl.YELLOW), "Junk (trade ship)", SCENARIO),
    (660, made(hl.YELLOW), "Merchant Ship (trade ship)", SCENARIO),
    (264, PASATHO, "Ox Wagon", SCENARIO),
    (263, made(hl.YELLOW), "Ox Cart", SCENARIO),
    (24, PASATHO, "Fishing Ship", "Also the Whaling Ship and the Oystering Ship"),
]

HERD_ANIMALS = [
    (96, PASATHO, "Sheep", ""),
    (115, PASATHO, "Turkey", ""),
    (150, PASATHO, "Cow (A-D, all four colours)", ""),
    (156, PASATHO, "Llama (A, B)", ""),
    (200, PASATHO, "Goat", ""),
    (224, PASATHO, "Water Buffalo", ""),
    (265, PASATHO, "Goose", ""),
    (269, PASATHO, "Pig", ""),
    (439, PASATHO, "Chicken (A, B, C)", ""),
    (558, made(hl.RED), "Capybara", ""),
]

MONK = "Monk, Monk with Relic"
MONKS_AND_PRIESTS = [
    (33, UPDATED, MONK, "Britons, Franks, Goths, Teutons, Celts, Magyars, Lithuanians, Burgundians, Sicilians, "
                        "Poles, Bohemians, Romans, Saxons"),
    (122, UPDATED, MONK, "Ethiopians, Malians"),
    (131, UPDATED, MONK, "Aztecs, Mayans; also the Monk with Relic of Incas, Muisca, Mapuche, Tupi"),
    (169, UPDATED, MONK, "Persians, Saracens, Turks, Indians, Berbers, Tatars"),
    (218, UPDATED, MONK, "Japanese, Chinese, Koreans, Malay, Burmese, Vietnamese, Bengalis, Shu, Wu, Wei, Jurchens"),
    (290, UPDATED, MONK, "Khmer, Dravidians, Gurjaras"),
    (291, UPDATED, MONK, "Spanish, Italians, Portuguese"),
    (292, UPDATED, MONK, "Byzantines, Slavs, Bulgarians, Armenians, Georgians"),
    (293, UPDATED, MONK, "Mongols, Huns, Cumans, Khitans"),
    (556, UPDATED, MONK, "Incas, Muisca, Mapuche, Tupi"),
    (910, UPDATED, MONK, "Vikings, Varangians, Danes"),
    (629, made(hl.PURPLE), MONK, CHRONICLES),
    (107, UPDATED, "Missionary, Missionary with Relic", ""),
    (409, UPDATED, "Warrior Priest, Warrior Priest with Relic", ""),
    (294, UPDATED, "Priest, Priest with Relic", "Scenario unit"),
    (349, PASATHO, "Pagan Priest, Pagan Priest with Relic", ""),
    (130, UPDATED, "Pope Leo I (hero)", ""),
    (171, UPDATED, "Chand Bardai (hero)", ""),
    (235, UPDATED, "Bui Bi (hero)", ""),
    (311, made(hl.PURPLE, halo=True), "Friar Tuck, Archbishop (heroes)",
     "The mods' picture was an older icon of the game's (a black tunic)"),
    (324, made(hl.PURPLE, halo=True), "Imam (hero)", ""),
    (374, made(hl.PURPLE, halo=True), "Jadwiga (hero)", ""),
    (414, made(hl.PURPLE, halo=True), "Tamar (hero)", ""),
    (452, made(hl.PURPLE, halo=True), "Yu Ji (hero)", ""),
    (455, made(hl.PURPLE, halo=True), "Zhang Jue (hero)", ""),
]

MODS = {
    "[sempire] icon highlighter - villagers and trade": dict(
        icons=VILLAGERS_AND_TRADE, thumbnail=(15, 695, 34, 23),
        description="Villagers on blue, trade units on yellow, fishing ships on green in the selection panel. "
                    "From Pasatho's Unit Icon Highlighter; added (2026-12-01): the villagers of the Chronicles "
                    "civs and Puru, the Donkey, Junk, Merchant Ship and Ox Cart."),
    "[sempire] icon highlighter - herd animals": dict(
        icons=HERD_ANIMALS, thumbnail=(96, 150, 269, 558),
        description="Herd animals on red in the selection panel. From Pasatho's and Guaymallen2276's Unit Icon "
                    "Highlighter; added (2026-12-01): the Capybara."),
    "[sempire] icon highlighter - monks and priests": dict(
        icons=MONKS_AND_PRIESTS, thumbnail=(33, 218, 629, 324),
        description="Monks, missionaries, priests and the heroes among them on purple in the selection panel, "
                    "heroes with a gold band. From HeavenlyChorus's Unit Icon Highlighter (Monks) - Updated and "
                    "Pasatho's; added (2026-12-01): the monk of the Chronicles civs and Puru, the Imam, Jadwiga, "
                    "Tamar, Yu Ji and Zhang Jue; Friar Tuck made anew from the game's current icon."),
}


# ---------------------------------------------------------------- the work
def icon_file(folder, number):
    """The file of icon number in a folder, whatever the case of its extension."""
    name = f"{number:03d}_50730.dds"
    for path in folder.iterdir():
        if path.name.lower() == name:
            return path
    raise FileNotFoundError(folder / name)


def icon_bytes(number, source):
    if isinstance(source, str):
        return icon_file(INPUT / source / ICONS, number).read_bytes()
    _, colour, halo = source
    header, rgba = dds.decoded_rgba(icon_file(GAME_ICONS, number).read_bytes())
    return dds.rgba_file(header, hl.highlight(rgba, colour, halo))


def picture(data, size):
    _, rgba = dds.decoded_rgba(data)
    return Image.fromarray(rgba).convert("RGB").resize((size, size), Image.LANCZOS)


def thumbnail(icons, numbers):
    sheet = Image.new("RGB", (256, 256))
    for i, number in enumerate(numbers):
        sheet.paste(picture(icons[number], 128), (i % 2 * 128, i // 2 * 128))
    return sheet


def font(name, size):
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default()


def contents_sheet(title, entries, icons):
    """A picture of every icon of a mod beside the game's own, with the units it is for."""
    f_title, f_num, f_name = font("segoeuib.ttf", 18), font("segoeuib.ttf", 17), font("segoeuib.ttf", 15)
    f_text, f_small, f_head = font("segoeui.ttf", 13), font("segoeuii.ttf", 12), font("segoeuib.ttf", 12)
    size, gap, text_x, text_w = 64, 10, 64 + 2 * 74 + 10, 470
    width = text_x + text_w + 10
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))

    def wrap(text, f):
        lines, line = [], ""
        for word in text.split():
            if line and probe.textlength(f"{line} {word}", font=f) > text_w:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        return lines + ([line] if line else [])

    rows = []
    for number, source, units, note in entries:
        origin = SOURCE_NAMES[source] if isinstance(source, str) else "made from the game's icon"
        lines = [(t, f_name, 19, (255, 255, 255)) for t in wrap(units, f_name)]
        lines += [(t, f_text, 17, (205, 205, 210)) for t in wrap(note, f_text)]
        lines.append((origin, f_small, 16, (150, 200, 150) if not isinstance(source, str) else (150, 150, 160)))
        rows.append((number, lines, max(size, sum(h for _, _, h, _ in lines)) + 2 * gap))
    top = 70
    img = Image.new("RGB", (width, top + sum(r[2] for r in rows) + 10), (34, 34, 38))
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), title, font=f_title, fill=(255, 255, 255))
    for x, label in ((10, "No."), (64, "Game"), (138, "Mod"), (text_x, "Units, civs, where the icon comes from")):
        draw.text((x, 46), label, font=f_head, fill=(220, 220, 220))
    y = top
    for i, (number, lines, height) in enumerate(rows):
        if i % 2 == 0:
            draw.rectangle((0, y, width, y + height - 1), fill=(44, 44, 50))
        draw.text((10, y + height / 2), f"{number:03d}", font=f_num, fill=(255, 255, 255), anchor="lm")
        game = icon_file(GAME_ICONS, number).read_bytes()
        img.paste(picture(game, size), (64, y + (height - size) // 2))
        img.paste(picture(icons[number], size), (138, y + (height - size) // 2))
        ty = y + (height - sum(h for _, _, h, _ in lines)) / 2
        for text, f, h, colour in lines:
            draw.text((text_x, ty), text, font=f, fill=colour)
            ty += h
        y += height
    return img


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, mod in MODS.items():
        numbers = [number for number, *_ in mod["icons"]]
        if len(set(numbers)) != len(numbers):
            raise ValueError(f"{name}: a number twice")
        icons = {number: icon_bytes(number, source) for number, source, *_ in mod["icons"]}
        target = OUTPUT / name
        if target.exists():
            shutil.rmtree(target)
        (target / ICONS).mkdir(parents=True)
        for number, data in icons.items():
            (target / ICONS / f"{number:03d}_50730.dds").write_bytes(data)
        info = {"Author": "Unpublished", "CacheStatus": 0, "Description": mod["description"], "Title": name}
        (target / "info.json").write_text(json.dumps(info, separators=(",", ":"), ensure_ascii=False),
                                          encoding="utf-8")
        thumbnail(icons, mod["thumbnail"]).save(target / "thumbnail.png")
        contents_sheet(name, mod["icons"], icons).save(OUTPUT / f"{name}.png")
        new = sum(1 for _, source, *_ in mod["icons"] if not isinstance(source, str))
        print(f"{name}: {len(icons)} icons, {new} of them made from the game's")


if __name__ == "__main__":
    main()
