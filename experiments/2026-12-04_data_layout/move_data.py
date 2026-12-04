r"""input_data and output sorted into <group>/<topic>, the same on both sides.

    python move_data.py            dry run: checks the table, moves nothing
    python move_data.py --go       the moves, each written to data/moves.tsv
    python move_data.py --undo     the moves of data/moves.tsv taken back, last first

2026-12-04. Until then input_data held 46 folders and output 49 (and 25 loose
files), named as they arrived; the folder a script read and the one it wrote
often had different names (stew -> villager_event, tc-dark -> tc-dark-versions).
Now both sides are `<group>/<topic>`: the groups are those of the game's mod
list (scripts/mod_status_groups.py), a topic has the same name on both sides.

Only renames on the same drive: nothing is copied, deleted or overwritten, and
the inside of every old folder stays as it was. Where a topic takes several old
folders each becomes a subfolder of it. A move whose target exists stops the
run. The three old folders that held only one subfolder (`game`) are left
empty by its move and removed at the end; that is logged too.

The dry run also says how long the longest path becomes: the project lies
under a 50-character folder and some files are deep already.

Later the same day input_data itself was renamed to input (the user: "rename
the dir just input instead of input_data"): RENAMED, the last step of --go and
the last line of data/moves.tsv, so --undo takes that back first. The table
below names the folders as they were when it ran.

The groups did not last: see flatten_data.py for the third step, which has to
be undone before this one.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # new_mandala
LOG = HERE / "data" / "moves.tsv"
LIMIT = 259                                 # the longest path Windows programs without long-path support open

I, O = "input_data", "output"
# "3_terrain" stands for the mod list's "Terrain, player colours, minimap": with the longer name
# 72 more files of the grid mod's work folders would pass 259 characters (Windows long paths are off)
G1, G2, G3 = "1_interface", "2_menus", "3_terrain"
G4, G5, G6 = "4_units_animals", "5_buildings_walls", "6_trees_plants_fish"
G7, G8, G9, G0 = "7_effects", "8_sounds", "9_event_mods", "0_mod_list"

# (old, new) under input_data: in this order (a topic's folder before what goes into it)
INPUT = [
    ("ui", f"{G1}/ui_mod"),
    ("mods_other-orbit", f"{G1}/ui_mod/orbit_mods"),
    ("panels", f"{G1}/panels"),
    ("portraits-from-mods", f"{G1}/icon_highlighter"),
    ("mods_for_inverstigation4_other", f"{G1}/small_ui_mods/mods"),
    ("other_mods/game", f"{G1}/small_ui_mods/game"),
    ("mods_for_inverstigation7_menus", f"{G2}/loading_screen"),
    ("menu", f"{G2}/main_menus"),
    ("mods_for_inverstigation8_other2", f"{G3}/grid_colours_minimap/mods"),
    ("other2_mods/game", f"{G3}/grid_colours_minimap/game"),
    ("mods_other2-maps", f"{G3}/maps"),
    ("mango", f"{G4}/mangonel"),
    ("mameluke", f"{G4}/mameluke"),
    ("mule_cart", f"{G4}/mule_cart"),
    ("units", f"{G4}/units_as_heroes/units"),
    ("portraits", f"{G4}/units_as_heroes/portraits"),
    ("ninja-portrait", f"{G4}/units_as_heroes/ninja-portrait"),
    ("priests", f"{G4}/priests/game"),
    ("priests_carry", f"{G4}/priests/carry_2022"),
    ("old_priest_mod_recovery", f"{G4}/priests/old_priest_mod_recovery"),
    ("animals", f"{G4}/animals/game"),
    ("animals_special", f"{G4}/animals/official_mods"),
    ("animals-new-icons", f"{G4}/animals/animals-new-icons"),
    ("boar", f"{G4}/animals/old_boar_icon_mod"),
    ("stew", f"{G4}/villager_event"),
    ("official_skins", f"{G4}/official_skins"),
    ("tc-dark", f"{G5}/town_center_dark"),
    ("town_center", f"{G5}/building_farms/town_center"),
    ("mill", f"{G5}/building_farms/mill"),
    ("mill_other", f"{G5}/building_farms/mill_other"),
    ("foundations", f"{G5}/foundations"),
    ("palisade", f"{G5}/palisade"),
    ("short_walls", f"{G5}/short_walls"),
    ("mods_for_inverstigation2-walls", f"{G5}/short_walls/mods"),
    ("mods_for_inverstigation3_anne_visual", f"{G6}/old_visual_mods"),
    ("small_trees", f"{G6}/small_trees"),
    ("fish_border", f"{G6}/fish_border"),
    ("mods_for_inverstigation", f"{G7}/particle_mods/old_mods"),
    ("relic_sun", f"{G7}/particle_mods/relic_sun"),
    ("mods_for_inverstigation5_official-not", f"{G7}/laser_arrows/zetnus_mods"),
    ("official_review/game", f"{G7}/laser_arrows/game"),
    ("mods_for_inverstigation6_sounds", f"{G8}/sound_mods"),
    ("event_mods", f"{G9}/events"),
    ("official_mods", f"{G9}/earlier_copies/official_mods"),
    ("subs-official", f"{G9}/earlier_copies/subs-official"),
    ("layout", f"{G0}/mod_status"),
]

# (old, new) under output; the loose files of output's top level last
OUTPUT = [
    ("ui", f"{G1}/ui_mod"),
    ("panels", f"{G1}/panels"),
    ("icon_highlighter_mods", f"{G1}/icon_highlighter"),
    ("portraits_from_mods", f"{G1}/icon_highlighter/previews"),
    ("other_mods", f"{G1}/small_ui_mods"),
    ("other_mods_review", f"{G1}/small_ui_mods/review"),
    ("strings_mod", f"{G1}/short_tooltips"),
    ("menu_mods", f"{G2}/loading_screen"),
    ("other2_mods", f"{G3}/grid_colours_minimap"),
    ("other2_mods_review", f"{G3}/grid_colours_minimap/review"),
    ("mango", f"{G4}/mangonel"),
    ("mango_from_sld", f"{G4}/mangonel/from_sld_test"),
    ("mameluke", f"{G4}/mameluke"),
    ("mule_cart", f"{G4}/mule_cart"),
    ("units", f"{G4}/units_as_heroes/conversions"),
    ("units-mods", f"{G4}/units_as_heroes/mods"),
    ("cav_compare", f"{G4}/units_as_heroes/cav_compare"),
    ("priests", f"{G4}/priests/icons"),
    ("priests_carry", f"{G4}/priests/carry_2022"),
    ("relic_icons", f"{G4}/priests/relic_icons"),
    ("priest_sunbeam_mod", f"{G4}/priests/priest_sunbeam_mod"),
    ("animals", f"{G4}/animals/icons"),
    ("animals2", f"{G4}/animals/stand_ins"),
    ("animal_mod", f"{G4}/animals/mod"),
    ("animal_previews", f"{G4}/animals/animal_previews"),
    ("review", f"{G4}/animals/review"),
    ("chickens", f"{G4}/animals/chickens"),
    ("villager_event", f"{G4}/villager_event"),
    ("official_mods_fixed", f"{G4}/official_skins/fixed"),
    ("official_skins_review", f"{G4}/official_skins/review"),
    ("tc-dark-versions", f"{G5}/town_center_dark"),
    ("town_center", f"{G5}/building_farms/town_center"),
    ("mill", f"{G5}/building_farms/mill"),
    ("mill_other", f"{G5}/building_farms/mill_other"),
    ("foundations", f"{G5}/foundations"),
    ("palisade", f"{G5}/palisade"),
    ("short_walls", f"{G5}/short_walls"),
    ("old_mods_review", f"{G6}/old_visual_mods"),
    ("small_trees", f"{G6}/small_trees"),
    ("fish_border", f"{G6}/fish_border"),
    ("no_more_plants", f"{G6}/no_more_plants"),
    ("berries", f"{G6}/berries"),
    ("particle_mods", f"{G7}/particle_mods"),
    ("laser_beam_arrows", f"{G7}/laser_arrows"),
    ("official_mods_review", f"{G7}/laser_arrows/review"),
    ("sound_mods", f"{G8}/sound_mods"),
    ("event_mods_smx_sld", f"{G9}/events"),
    ("mod_status", f"{G0}/mod_status"),
    ("progress_slides", f"{G0}/mod_map/progress_slides"),
    # the loose files
    ("MODS.md", f"{G0}/mod_map/MODS.md"),
    ("event_mods_files.txt", f"{G9}/events/event_mods_files.txt"),
    ("event_mods_tree.txt", f"{G9}/events/event_mods_tree.txt"),
    ("berries_old_vs_new.png", f"{G6}/berries/previews/berries_old_vs_new.png"),
    ("berries_preview.png", f"{G6}/berries/previews/berries_preview.png"),
    ("berries_preview_papaya_pineapple.png", f"{G6}/berries/previews/berries_preview_papaya_pineapple.png"),
    ("fish_border_run.log", f"{G6}/fish_border/logs/fish_border_run.log"),
    ("small_trees_run.log", f"{G6}/small_trees/logs/small_trees_run.log"),
    ("mule_cart_preview.png", f"{G4}/mule_cart/previews/mule_cart_preview.png"),
    ("villager_event.log", f"{G4}/villager_event/logs/villager_event.log"),
    # the first run of unit_icons.py (2026-11-29): 95 priest files and 13 animal files
    ("unit_icons.log", f"{G4}/priests/logs/unit_icons.log"),
    ("unit_icons_check.log", f"{G4}/priests/logs/unit_icons_check.log"),
    ("unit_icons_preview_priests.png", f"{G4}/priests/previews/unit_icons_preview_priests.png"),
    ("relic_icons.log", f"{G4}/priests/logs/relic_icons.log"),
    ("unit_icons_preview_animals.png", f"{G4}/animals/previews/unit_icons_preview_animals.png"),
    ("chickens_preview.png", f"{G4}/animals/previews/chickens_preview.png"),
    ("unit_icons_animals2.log", f"{G4}/animals/logs/unit_icons_animals2.log"),
    ("unit_icons_animals2_check.log", f"{G4}/animals/logs/unit_icons_animals2_check.log"),
    ("unit_icons_foxes.log", f"{G4}/animals/logs/unit_icons_foxes.log"),
    ("icons_big_hunt.log", f"{G4}/animals/logs/icons_big_hunt.log"),
    ("icons_big_hunt.time", f"{G4}/animals/logs/icons_big_hunt.time"),
    ("icons_herdables.log", f"{G4}/animals/logs/icons_herdables.log"),
    ("icons_small_hunt.log", f"{G4}/animals/logs/icons_small_hunt.log"),
    ("icons_small_hunt.time", f"{G4}/animals/logs/icons_small_hunt.time"),
    ("icons_small_hunt_check.log", f"{G4}/animals/logs/icons_small_hunt_check.log"),
]

RENAMED = (I, "input")      # the last step: the input folder's own name

# left empty by the move of their only subfolder; removed (os.rmdir: only if empty)
SHELLS = [f"{I}/other_mods", f"{I}/other2_mods", f"{I}/official_review"]

MOVES = [(f"{I}/{old}", f"{I}/{new}") for old, new in INPUT] + \
        [(f"{O}/{old}", f"{O}/{new}") for old, new in OUTPUT]
GROUPS = {G0, G1, G2, G3, G4, G5, G6, G7, G8, G9}


def long(rel):
    """The path for the system calls: Windows wants this prefix beyond 260 characters."""
    path = str(ROOT / rel)
    return "\\\\?\\" + path if os.name == "nt" else path


def after(rel, moves):
    """Where a path of today lies once `moves` are made."""
    for old, new in sorted(moves, key=lambda m: -len(m[0])):
        if rel == old or rel.startswith(old + "/"):
            return new + rel[len(old):]
    return rel


def dry_run():
    problems = []
    # what is on disk now, and where each entry would be
    today = set()
    for top in (I, O):
        for here, folders, names in os.walk(long(top)):
            rel_here = Path(here.replace("\\\\?\\", "")).relative_to(ROOT).as_posix()
            for name in folders + names:
                today.add(f"{rel_here}/{name}")
    for old, new in MOVES:
        if old not in today:
            problems.append(f"source missing: {old}")
    then = {}
    for rel in today:
        target = after(after(rel, MOVES), [RENAMED])
        if target in then:
            problems.append(f"two things would be {target}: {then[target]} and {rel}")
        then[target] = rel
    # nothing left at the top but the groups (and the shells, removed at the end)
    for top in (I, O):
        for name in sorted(os.listdir(ROOT / top)):
            rel = f"{top}/{name}"
            if after(rel, MOVES) == rel and name not in GROUPS and rel not in SHELLS:
                problems.append(f"not in the table: {rel}")
    for shell in SHELLS:
        left = [rel for rel in today if rel.startswith(shell + "/") and after(rel, MOVES) == rel]
        if left:
            problems.append(f"{shell} would not be empty: {left[:3]}")
    # path lengths, as absolute paths
    base = len(str(ROOT)) + 1
    now_long = [rel for rel in today if base + len(rel) > LIMIT]
    then_long = [rel for rel in then if base + len(rel) > LIMIT]
    print(f"{len(MOVES)} moves; {len(today)} files and folders under {I} and {O}")
    print(f"longest path now {base + max(map(len, today))}, after {base + max(map(len, then))} characters")
    print(f"paths over {LIMIT} characters: {len(now_long)} now, {len(then_long)} after")
    by_top = {}
    for rel in then_long:
        key = "/".join(rel.split("/")[:4])
        by_top[key] = by_top.get(key, 0) + 1
    for key, count in sorted(by_top.items(), key=lambda kv: -kv[1])[:12]:
        print(f"    {count:5d} under {key}")
    for problem in problems:
        print("PROBLEM:", problem)
    print("the table is fine" if not problems else f"{len(problems)} problems: nothing may be moved")
    return not problems


def go(resume=False):
    """--go --resume goes on after a move that failed (a folder held open by another program):
    the moves already in the log are skipped, and the dry run, which wants every source, is too."""
    done = set()
    if resume:
        done = {tuple(line.rstrip("\n").split("\t")) for line in open(LOG, encoding="utf-8") if line.strip()}
    else:
        if not dry_run():
            sys.exit(1)
        LOG.parent.mkdir(exist_ok=True)
        if LOG.exists():
            sys.exit(f"{LOG} exists: the moves were made already (--undo them, or --go --resume)")
    with open(LOG, "a", encoding="utf-8") as log:
        for old, new in MOVES:
            if (old, new) in done:
                continue
            if os.path.lexists(long(new)):
                sys.exit(f"stopped: {new} exists (the moves so far are in {LOG})")
            os.makedirs(os.path.dirname(long(new)), exist_ok=True)
            try:
                os.rename(long(old), long(new))
            except OSError as error:
                sys.exit(f"stopped at {old} -> {new}: {error}\nthe moves so far are in {LOG}; "
                         f"close what holds the folder and run --go --resume")
            log.write(f"{old}\t{new}\n")
            log.flush()
        for shell in SHELLS:
            if (shell, "(removed, empty)") not in done:
                os.rmdir(long(shell))               # fails unless empty
                log.write(f"{shell}\t(removed, empty)\n")
        if RENAMED not in done:
            os.rename(long(RENAMED[0]), long(RENAMED[1]))
            log.write(f"{RENAMED[0]}\t{RENAMED[1]}\n")
    print(f"{len(MOVES)} moves made, {len(SHELLS)} empty folders removed; log: {LOG}")


def undo():
    lines = [line.rstrip("\n").split("\t") for line in open(LOG, encoding="utf-8") if line.strip()]
    for old, new in reversed(lines):
        if new == "(removed, empty)":
            os.makedirs(long(old), exist_ok=True)
        else:
            os.makedirs(os.path.dirname(long(old)), exist_ok=True)
            os.rename(long(new), long(old))
    LOG.rename(LOG.with_suffix(".undone.tsv"))
    print(f"{len(lines)} steps taken back; folders the moves made (groups, topics) are left, empty")


if __name__ == "__main__":
    if "--go" in sys.argv:
        go(resume="--resume" in sys.argv)
    elif "--undo" in sys.argv:
        undo()
    else:
        dry_run()
