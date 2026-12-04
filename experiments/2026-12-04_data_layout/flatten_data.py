r"""The second step, the same evening: the groups taken out again, the mods in lists of their own.

    python flatten_data.py            dry run: plays the table through, moves nothing
    python flatten_data.py --go       the moves, each written to data/moves_flat.tsv
    python flatten_data.py --undo     the moves of that log taken back, last first

The user, on seeing <group>/<topic>: "too nested and there are too much
groups, I would like to have the input mods in less deep structure and in
fewer dirs so I can recover the pre new-mandala versions if possible,
especially the mods that I do not created". So:

    input/
      mods_others/     every mod by another author, as downloaded, one folder each
      mods_mine/       the user's own mods as they were before new mandala
      mods_official/   the official event mods by event (was 9_event_mods/events)
      game/<topic>/    the game's files and the old tool's results a topic's scripts read
      duplicates/      copies that are the same as a mod above (file for file, or all but
                       the game's CacheStatus in info.json); no script reads them
    output/<topic>/    no groups; the same topic names as input/game

Where a topic held nothing but a `game` folder once its mods were out, that
level is dropped too (input/game/sound_mods, not input/game/sound_mods/game).

Only renames on the same drive again. The folders the moves leave empty (the
groups, and the topic folders that only held mods) are removed at the end;
the dry run names them and stops if one of them holds a file or was an empty
folder before the move. It also says how long the longest path becomes.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # new_mandala
LOG = HERE / "data" / "moves_flat.tsv"
LIMIT = 259
OTHERS, MINE, OFFICIAL, GAME, SPARE = (f"input/{name}" for name in (
    "mods_others", "mods_mine", "mods_official", "game", "duplicates"))

MOVES = []                                  # (old, new), in the order they are made


def move(old, new):
    MOVES.append((old, new))


def each(folder, target, names):
    for name in names:
        move(f"{folder}/{name}", f"{target}/{name}")


# ---------------------------------------------------------------- the mods of other authors
each("input/1_interface/icon_highlighter", OTHERS, [
    "182390_Unit Icon Highlighter",
    "18443_[Guaymallen] - Unit Icon Highlighter (Controllable Animales)",
    "18446_[Guaymallen] - Unit Icon Highlighter (Monks)",
    "351796_Unit Icon Highlighter (Monks) - Updated"])
each("input/1_interface/small_ui_mods/mods", OTHERS, [
    "15311_Tooltip Background Remover", "17159_[KoBHV] Knock Out Area Attack Cursor",
    "17305_[KoBHV] Mouse Cursor Set", "3259_Better Civ Emblems",
    "3526_Improved Control Group Numbers"])
each("input/1_interface/ui_mod", OTHERS, [
    "313241_Transparent Bigger Center Minimap and In Game Tech Tree UI"])
each("input/1_interface/ui_mod/orbit_mods", OTHERS, [
    "206298_Mini TC Orbit By LNT", "561971_Red Phosphorus UI ModPack", "95931_TC Orbit Green"])
each("input/2_menus/loading_screen", OTHERS, [
    "15618_Zetnus No Embers", "2416_No Intro", "37430_Mr. Bean Loading Screen"])
each("input/2_menus/main_menus", OTHERS, [
    "1174_Otto Osteras Menu Art", "21905_[UFS] Original Main Menu UI Theme (Night)"])
each("input/3_terrain/grid_colours_minimap/mods/map-grid/resources", OTHERS, [
    "1238_Green Arabia", "17205_0xDB Ten Five One Grid",
    "17248_0xDB Ten Five One Grid - Dark Snow And Ice (addonpatch)"])
each("input/3_terrain/maps", OTHERS, [
    "384815_Ayn Jalut - Official Louvre Scenario - English", "409484_Legacy ES Maps"])
each("input/5_buildings_walls/short_walls/mods", OTHERS, [
    "550811_[Likurg] Short Walls Civ Style", "604137_[RoomOnFire] - Short Walls"])
each("input/6_trees_plants_fish/old_visual_mods", OTHERS, [
    "14493_DauT Castle", "20572_Clickable Felled Trees", "211153_Anne_HK - New Dock for Fish Boom",
    "22781_Anne_HK - Selected Small Trees with Grid Shadow", "2553_No more plants", "2638_No Stumps",
    "72359_Anne_HK - Bold Fish Border"])
each("input/8_sounds/sound_mods", OTHERS, [
    "14329_Clear Villager Creation Sound", "2397_Original Sounds", "2548_Original Music"])

# ---------------------------------------------------------------- the user's own, as they were
each("input/1_interface/ui_mod", MINE, ["[sempire] ui 100-40 bottom - cropped -mix - 4k"])
each("input/3_terrain/grid_colours_minimap/mods", MINE, [
    "[sempire] 14940_GABES Vibrant Color Palette", "[sempire] map 21749_Simplified Minimap Colors"])
each("input/3_terrain/grid_colours_minimap/mods/map-grid/my-mod", MINE, [
    "[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia"])
each("input/4_units_animals/animals/old_boar_icon_mod", MINE, ["[sempire] boar icon"])
# the mod deleted by accident and put together again on 2026-12-01: under its title
move("input/4_units_animals/priests/old_priest_mod_recovery", f"{MINE}/[sempire] priest with cart (recovered)")
each("input/4_units_animals/villager_event", MINE, [
    "[sempire] sld 94070_Villager Event - Boar Banquet",
    "[sempire] sld 94071_Villager Event - Boxer Villagers",
    "[sempire] sld 94072_Villager Event - Herdable Stew"])
each("input/7_effects/particle_mods/old_mods", MINE, [
    "[sempire] photon-laser", "[sempire] relic glow sun light", "[sempire]Lightning Conversion plus fx"])

# ---------------------------------------------------------------- the official event mods
move("input/9_event_mods/events", OFFICIAL)

# ---------------------------------------------------------------- copies of mods that are above
move("input/9_event_mods/earlier_copies", f"{SPARE}/earlier_copies")
move("input/4_units_animals/animals/official_mods", f"{SPARE}/animals")
move("input/4_units_animals/official_skins/mods", f"{SPARE}/official_skins")
each("input/4_units_animals/villager_event", f"{SPARE}/villager_event", [
    "60285_[Villager] Boxer Villagers", "60286_[Villager] Herdable Stew", "60287_[Villager] Boar Banquet"])
each("input/2_menus/main_menus", f"{SPARE}/main_menus", [
    "170214_[MinecraftLegends] Main Menu", "206924_[TheMountainRoyals] Main Menu",
    "456649_[TheLastChieftains] Main Menu"])
move("input/7_effects/laser_arrows/zetnus_mods", f"{SPARE}/laser_arrows")
each("input/3_terrain/grid_colours_minimap/mods", f"{SPARE}/grid_colours_minimap", ["3259_Better Civ Emblems"])

# ---------------------------------------------------------------- what is left, by topic
move("input/0_mod_list/mod_status", f"{GAME}/mod_status")
move("input/1_interface/panels", f"{GAME}/panels")
move("input/1_interface/small_ui_mods/game", f"{GAME}/small_ui_mods")
move("input/1_interface/ui_mod/map_panels_orbit", f"{GAME}/ui_mod/map_panels_orbit")
move("input/3_terrain/grid_colours_minimap/game", f"{GAME}/grid_colours_minimap")
move("input/4_units_animals/animals/game", f"{GAME}/animals")
move("input/4_units_animals/animals/animals-new-icons", f"{GAME}/animals/animals-new-icons")
move("input/4_units_animals/mameluke", f"{GAME}/mameluke")
move("input/4_units_animals/mangonel", f"{GAME}/mangonel")
move("input/4_units_animals/mule_cart", f"{GAME}/mule_cart")
move("input/4_units_animals/official_skins", f"{GAME}/official_skins")
move("input/4_units_animals/priests/game", f"{GAME}/priests")
move("input/4_units_animals/priests/carry_2022", f"{GAME}/priests/carry_2022")
move("input/4_units_animals/units_as_heroes", f"{GAME}/units_as_heroes")
move("input/4_units_animals/villager_event/game", f"{GAME}/villager_event")
move("input/5_buildings_walls/building_farms", f"{GAME}/building_farms")
move("input/5_buildings_walls/foundations", f"{GAME}/foundations")
move("input/5_buildings_walls/palisade", f"{GAME}/palisade")
move("input/5_buildings_walls/short_walls/org", f"{GAME}/short_walls/org")
move("input/5_buildings_walls/town_center_dark", f"{GAME}/town_center_dark")
move("input/6_trees_plants_fish/fish_border", f"{GAME}/fish_border")
move("input/6_trees_plants_fish/small_trees", f"{GAME}/small_trees")
move("input/7_effects/laser_arrows/game", f"{GAME}/laser_arrows")
move("input/7_effects/particle_mods/relic_sun/game", f"{GAME}/particle_mods/relic_sun")
move("input/8_sounds/sound_mods/game", f"{GAME}/sound_mods")

# ---------------------------------------------------------------- output: the groups out
for group, topics in {
        "0_mod_list": ["mod_map", "mod_status"],
        "1_interface": ["icon_highlighter", "panels", "short_tooltips", "small_ui_mods", "ui_mod"],
        "2_menus": ["loading_screen"],
        "3_terrain": ["grid_colours_minimap"],
        "4_units_animals": ["animals", "mameluke", "mangonel", "mule_cart", "official_skins", "priests",
                            "units_as_heroes", "villager_event"],
        "5_buildings_walls": ["building_farms", "foundations", "palisade", "short_walls", "town_center_dark"],
        "6_trees_plants_fish": ["berries", "fish_border", "no_more_plants", "old_visual_mods", "small_trees"],
        "7_effects": ["laser_arrows", "particle_mods"],
        "8_sounds": ["sound_mods"]}.items():
    each(f"output/{group}", "output", topics)
move("output/9_event_mods/events", "output/event_mods")
# -------------------------------------------------------------------------


def long(rel):
    path = str(ROOT / rel)
    return "\\\\?\\" + path if os.name == "nt" else path


def old_layout(rel):
    """Is a path inside one of the old group folders (0_mod_list ... 9_event_mods)?"""
    parts = rel.split("/")
    return len(parts) > 1 and parts[1][:1].isdigit() and parts[1][1:2] == "_"


def played():
    """The table played through on a list of today's paths: where everything ends up, the
    folders left empty, and what is wrong."""
    kind = {}                                           # path -> "f" or "d"
    for top in ("input", "output"):
        for here, folders, names in os.walk(long(top)):
            rel_here = Path(here.replace("\\\\?\\", "")).relative_to(ROOT).as_posix()
            for name in folders:
                kind[f"{rel_here}/{name}"] = "d"
            for name in names:
                kind[f"{rel_here}/{name}"] = "f"
    parents = {rel.rsplit("/", 1)[0] for rel in kind}
    empty_before = {rel for rel, k in kind.items() if k == "d" and rel not in parents}
    problems = []
    now = dict(kind)
    for old, new in MOVES:
        if old not in now:
            problems.append(f"source missing: {old}")
            continue
        if new in now:
            problems.append(f"target exists: {new}")
            continue
        moved = [rel for rel in now if rel == old or rel.startswith(old + "/")]
        for rel in moved:
            now[new + rel[len(old):]] = now.pop(rel)
        parent = new.rsplit("/", 1)[0]
        while parent not in now and "/" in parent:      # folders the move makes
            now[parent] = "d"
            parent = parent.rsplit("/", 1)[0]
    left = sorted(rel for rel in now if old_layout(rel))
    for rel in left:
        if now[rel] == "f":
            problems.append(f"a file would be left behind: {rel}")
        elif rel in empty_before:
            problems.append(f"an empty folder of before would be removed: {rel}")
    final = {rel: k for rel, k in now.items() if not old_layout(rel)}
    return kind, final, left, problems


def dry_run():
    kind, final, left, problems = played()
    base = len(str(ROOT)) + 1
    print(f"{len(MOVES)} moves; {len(kind)} files and folders now, {len(final)} after, "
          f"{len(left)} emptied folders removed")
    for top in ("input", "output"):
        names = sorted({rel.split("/")[1] for rel in final if rel.startswith(top + "/")})
        print(f"{top}/: {len(names)} entries: {', '.join(names)}")
    for folder in (OTHERS, MINE, GAME, SPARE):
        names = sorted({rel.split("/")[2] for rel in final if rel.startswith(folder + "/")})
        print(f"{folder}/: {len(names)} folders")
    now_long = [rel for rel in kind if base + len(rel) > LIMIT]
    then_long = sorted(rel for rel in final if base + len(rel) > LIMIT)
    print(f"longest path now {base + max(map(len, kind))}, after {base + max(map(len, final))}; "
          f"over {LIMIT} characters: {len(now_long)} now, {len(then_long)} after")
    for rel in then_long[:6]:
        print("    ", rel[:150])
    for problem in problems:
        print("PROBLEM:", problem)
    print("the table is fine" if not problems else f"{len(problems)} problems: nothing may be moved")
    return (left if not problems else None)


def go():
    left = dry_run()
    if left is None:
        sys.exit(1)
    if LOG.exists():
        sys.exit(f"{LOG} exists: the moves were made already (--undo them first)")
    with open(LOG, "w", encoding="utf-8") as log:
        for old, new in MOVES:
            if os.path.lexists(long(new)):
                sys.exit(f"stopped: {new} exists (the moves so far are in {LOG})")
            os.makedirs(os.path.dirname(long(new)), exist_ok=True)
            try:
                os.rename(long(old), long(new))
            except OSError as error:
                sys.exit(f"stopped at {old} -> {new}: {error}\nthe moves so far are in {LOG}")
            log.write(f"{old}\t{new}\n")
            log.flush()
        for rel in sorted(left, key=len, reverse=True):         # the deepest first
            os.rmdir(long(rel))                                 # fails unless empty
            log.write(f"{rel}\t(removed, empty)\n")
    print(f"{len(MOVES)} moves made, {len(left)} emptied folders removed; log: {LOG}")


def undo():
    lines = [line.rstrip("\n").split("\t") for line in open(LOG, encoding="utf-8") if line.strip()]
    for old, new in reversed(lines):
        if new == "(removed, empty)":
            os.makedirs(long(old), exist_ok=True)
        else:
            os.makedirs(os.path.dirname(long(old)), exist_ok=True)
            os.rename(long(new), long(old))
    LOG.rename(LOG.with_suffix(".undone.tsv"))
    print(f"{len(lines)} steps taken back; folders the moves made are left, empty")


if __name__ == "__main__":
    if "--go" in sys.argv:
        go()
    elif "--undo" in sys.argv:
        undo()
    else:
        dry_run()
