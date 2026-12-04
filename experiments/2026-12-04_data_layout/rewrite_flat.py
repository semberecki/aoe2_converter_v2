r"""The <group>/<topic> paths in scripts and documents rewritten to the flat layout.

    python rewrite_flat.py <file or folder> ...            what would change, nothing written
    python rewrite_flat.py --write <file or folder> ...    the same, written

The second step's counterpart of rewrite_paths.py. Its rules are the moves of
data/moves_flat.tsv (flatten_data.py's log), and beside them:

* READ_FROM: the official mods whose copies went to input/duplicates are
  named where the scripts read them now, in input/mods_official;
* MORE: folders that were emptied rather than moved (a topic that only held
  mods, a group), so that a path naming one of them still leads somewhere.

A rule is applied to a path written as text (/ or \ or \\ between its parts,
the same one throughout) and to one written as the parts of a Python path
(`"input" / "4_units_animals" / "mangonel"`, also with commas, also over a
line break after a \), the longest old path first. What still names an old
group afterwards is listed for a look by hand.
"""
import re
import sys
from pathlib import Path

from rewrite_paths import files_of, unraw_backslashes

HERE = Path(__file__).resolve().parent
OFFICIAL = "input/mods_official"
GROUPS = ["0_mod_list", "1_interface", "2_menus", "3_terrain", "4_units_animals", "5_buildings_walls",
          "6_trees_plants_fish", "7_effects", "8_sounds", "9_event_mods"]

READ_FROM = {
    "input/4_units_animals/animals/official_mods/96732_[DressToImpress] Golden Sheep":
        f"{OFFICIAL}/2022_08_Dress_to_Impress/official/96732_[DressToImpress] Golden Sheep",
    "input/4_units_animals/animals/official_mods/126035_[FrostyFriends] Reindeers":
        f"{OFFICIAL}/2022_12_Frosty_Friends_from_the_North/official/126035_[FrostyFriends] Reindeers",
    "input/4_units_animals/official_skins/mods/14787_[AoE25] Golden Bombard Cannons":
        f"{OFFICIAL}/2020_04_Greatest_Medieval_Technologies/official/14787_[AoE25] Golden Bombard Cannons",
    "input/4_units_animals/official_skins/mods/21735_[WomensHistory] Gbeto to Princess Yodit":
        f"{OFFICIAL}/2021_03_Mar2021_Women_of_History/official/21735_[WomensHistory] Gbeto to Princess Yodit",
    "input/4_units_animals/official_skins/mods/52155_[Carnival2022] Colorful Siege Ram":
        f"{OFFICIAL}/2022_02_Venetian_Ball/official/52155_[Carnival2022] Colorful Siege Ram",
    "input/4_units_animals/official_skins/mods/52159_[Carnival2022] Festive Spearman Line":
        f"{OFFICIAL}/2022_02_Venetian_Ball/official/52159_[Carnival2022] Festive Spearman Line",
    "input/4_units_animals/villager_event/60285_[Villager] Boxer Villagers":
        f"{OFFICIAL}/2022_05_Villager_Vacation/official/60285_[Villager] Boxer Villagers",
    "input/4_units_animals/villager_event/60286_[Villager] Herdable Stew":
        f"{OFFICIAL}/2022_05_Villager_Vacation/official/60286_[Villager] Herdable Stew",
    "input/4_units_animals/villager_event/60287_[Villager] Boar Banquet":
        f"{OFFICIAL}/2022_05_Villager_Vacation/official/60287_[Villager] Boar Banquet",
    "input/7_effects/laser_arrows/zetnus_mods/21548_Feb2021 - Laser Beam Arrows":
        f"{OFFICIAL}/2021_02_Feb2021_Comp-Stomp-Extravaganza/zetnus/21548_Feb2021 - Laser Beam Arrows",
    "input/7_effects/laser_arrows/zetnus_mods/27921_Apr2021 - Age 1 DE Military Unit Creation SFX":
        f"{OFFICIAL}/2021_05_Apr2021_Celebrating_the_Ages/zetnus/27921_Apr2021 - Age 1 DE Military Unit Creation SFX",
    "input/7_effects/laser_arrows/zetnus_mods/27925_Apr2021 - Age 3 DE Shipment Available Age Up SFX":
        f"{OFFICIAL}/2021_05_Apr2021_Celebrating_the_Ages/zetnus/27925_Apr2021 - Age 3 DE Shipment Available Age Up SFX",
    "input/9_event_mods/earlier_copies/official_mods/shanavii/21037_[Feb2021] Laser Beam Arrows":
        f"{OFFICIAL}/2021_02_Feb2021_Comp-Stomp-Extravaganza/official/21037_[Feb2021] Laser Beam Arrows",
}

MORE = {
    "input/1_interface/icon_highlighter": "input/mods_others",
    "input/1_interface/small_ui_mods/mods": "input/mods_others",
    "input/1_interface/small_ui_mods": "input/game/small_ui_mods",
    "input/1_interface/ui_mod/orbit_mods": "input/mods_others",
    "input/1_interface/ui_mod": "input/game/ui_mod",
    "input/2_menus/loading_screen": "input/mods_others",
    "input/2_menus/main_menus": "input/mods_others",
    "input/3_terrain/grid_colours_minimap/mods/map-grid/resources": "input/mods_others",
    "input/3_terrain/grid_colours_minimap/mods/map-grid/my-mod": "input/mods_mine",
    "input/3_terrain/grid_colours_minimap": "input/game/grid_colours_minimap",
    "input/3_terrain/maps": "input/mods_others",
    "input/4_units_animals/animals/old_boar_icon_mod": "input/mods_mine",
    "input/4_units_animals/animals": "input/game/animals",
    "input/4_units_animals/priests": "input/game/priests",
    "input/4_units_animals/villager_event": "input/game/villager_event",
    "input/5_buildings_walls/short_walls/mods": "input/mods_others",
    "input/5_buildings_walls/short_walls": "input/game/short_walls",
    "input/6_trees_plants_fish/old_visual_mods": "input/mods_others",
    "input/7_effects/laser_arrows": "input/game/laser_arrows",
    "input/7_effects/particle_mods/old_mods": "input/mods_mine",
    "input/7_effects/particle_mods/relic_sun": "input/game/particle_mods/relic_sun",
    "input/7_effects/particle_mods": "input/game/particle_mods",
    "input/8_sounds/sound_mods": "input/game/sound_mods",
    "input/9_event_mods": "input/mods_official",
}
MORE.update({f"input/{group}": "input/game" for group in GROUPS[:9]})
MORE.update({f"output/{group}": "output" for group in GROUPS})


def rules():
    table = {}
    for line in open(HERE / "data" / "moves_flat.tsv", encoding="utf-8"):
        old, new = line.rstrip("\n").split("\t")
        if new != "(removed, empty)":
            table[old] = new
    table.update(MORE)
    table.update(READ_FROM)
    return sorted(table.items(), key=lambda rule: -len(rule[0]))


NAME = r"[A-Za-z0-9_\-]"
JOIN = r"(\s*[/,]\s*(?:\\\r?\n\s*)?)"            # between the parts of a Python path


def patterns(old):
    parts = [re.escape(part) for part in old.split("/")]
    text = rf"(?<![A-Za-z0-9_]){parts[0]}(?P<sep>\\\\|\\|/)" + "(?P=sep)".join(parts[1:]) + rf"(?!{NAME})"
    quoted = rf"""(?P<q>["']){parts[0]}(?P=q)""" + "".join(
        (rf"(?P<join>{JOIN[1:-1]})" if i == 1 else JOIN) + rf"""["']{part}["']""" for i, part in enumerate(parts[1:], 1))
    return re.compile(text), re.compile(quoted)


def rewrite(text, compiled):
    changes = 0
    for (text_form, token_form), new in compiled:
        text, n = text_form.subn(lambda m: new.replace("/", m.group("sep")), text)
        changes += n

        def parts(m):
            q, join = m.group("q"), m.group("join")
            join = " / " if "\n" in join else join          # a line break is not carried over
            return join.join(q + part + q for part in new.split("/"))
        text, n = token_form.subn(parts, text)
        changes += n
    return text, changes


OLD_GROUP = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(map(re.escape, GROUPS)) + r")(?![A-Za-z0-9_])")


def main(argv):
    write = "--write" in argv
    compiled = [(patterns(old), new) for old, new in rules()]
    total, notes = 0, []
    for path in files_of(a for a in argv if a != "--write"):
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        new, changes = rewrite(text, compiled)
        if changes:
            total += changes
            print(f"{path}: {changes}")
            for before, after in zip(text.splitlines(), new.splitlines()):
                if before != after:
                    print(f"    - {before.strip()[:170]}\n    + {after.strip()[:170]}")
            if write:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
        for number, line in enumerate(new.splitlines(), 1):
            if OLD_GROUP.search(line):
                notes.append(f"{path}:{number}: {line.strip()[:170]}")
        if path.suffix == ".py":
            notes += [f"{path}:{number}: a single \\ before a digit outside a raw string"
                      for number in unraw_backslashes(new)]
    print(f"\n{total} places {'rewritten' if write else 'would be rewritten'}")
    print(f"\n{len(notes)} still name an old group:")
    for note in notes:
        print("   ", note)


if __name__ == "__main__":
    main(sys.argv[1:])
