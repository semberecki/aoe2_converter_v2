r"""Which game mod each mod built here is: output/0_mod_list/mod_map/MODS.md.

    .venv\Scripts\python.exe scripts\mod_map.py

Reads only: output/, the game's mods folder and the git history. Writes one
file, output/0_mod_list/mod_map/MODS.md, with, for every mod of the [sempire] set:

* where it is in the game (mods\local\<folder>), its place in the mod list
  (priority 1 wins) and whether it is on;
* where it is built (output/...) and by which scripts;
* whether the installed copy is the build, file by file (SHA-1; info.json by
  its title only, as the game rewrites that file);
* what it does (its info.json, or a line written here for mods without one);
* when the files were made, and its changelog: the commits of its scripts.

Then the mods built here that are not in the game (older versions, mostly)
and the game's mods that were not built here. Run it again after copying a
mod into the game, or after a new build.
"""
import hashlib
import json
import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parent

# ---------------------------------------------------------------- settings
MODS = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods")
OUTPUT = PROJECT.parent / "output"
TARGET = OUTPUT / "0_mod_list" / "mod_map" / "MODS.md"
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"

# the scripts behind each folder of output/ that holds mods (in mandala/scripts): by the start
# of the mod's path under output/, <group>/<topic> or deeper; the longest that fits is taken
SCRIPTS = {
    "1_interface/ui_mod": ["ui_mod.py", "map_panel_ring.py"],
    "1_interface/icon_highlighter": ["icon_highlighter_mods.py"],
    "1_interface/small_ui_mods": ["other_mods.py", "other_mods_review.py"],
    "1_interface/short_tooltips": ["short_tooltips_mod.py"],
    "2_menus/loading_screen": ["loading_screen_mod.py"],
    "3_terrain/grid_colours_minimap": ["other2_mods.py", "other2_mods_review.py"],
    "4_units_animals/units_as_heroes/conversions": ["unit_conversions.py", "read_frame_lists.py",
                                                    "check_unit_conversions.py"],
    "4_units_animals/units_as_heroes/mods": ["unit_conversions.py", "units_mods.py", "idle_survey.py",
                                             "read_frame_lists.py", "check_unit_conversions.py"],
    "4_units_animals/official_skins/fixed": ["official_mods_fixed.py"],
    "4_units_animals/priests/priest_sunbeam_mod": ["priest_sunbeam_mod.py", "relic_icon_propositions.py"],
    "4_units_animals/villager_event": ["villager_event_mods.py"],
    "4_units_animals/animals/mod": ["animal_mod.py", "unit_icons.py", "stand_in_animals.py",
                                    "golden_sheep_icons.py", "chicken_rings.py"],
    "4_units_animals/animals/stand_ins": ["golden_sheep_icons.py"],
    "5_buildings_walls/foundations": ["foundation_labels.py"],
    "5_buildings_walls/palisade": ["palisade_wall.py"],
    "5_buildings_walls/short_walls": ["short_walls.py"],
    "6_trees_plants_fish/small_trees": ["small_trees.py"],
    "6_trees_plants_fish/no_more_plants": ["no_more_plants.py"],
    "6_trees_plants_fish/fish_border": ["fish_border.py"],
    "7_effects/laser_arrows": ["laser_arrows_v2.py"],
    "7_effects/particle_mods": ["particle_mods.py"],
    "8_sounds/sound_mods": ["sound_mods.py"],
}
# a mod whose scripts are not its folder's (by its folder name)
SCRIPTS_OF_MOD = {
    "[sempire] relic glow sun light v3": ["relic_sun_mod.py"],
    "[sempire] relic glow sun light v3 fast beam": ["relic_sun_mod.py"],
    "[sempire] Laser Beam Arrows v3": ["laser_arrows_v3.py"],
    "[sempire] Laser Beam Arrows v3 official spear": ["laser_arrows_v3.py"],
    "[sempire] official 15544_[Mayhem] Calculating Research FX v2": ["official_particle_mods.py"],
    "[sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2":
        ["official_particle_mods.py"],
}
# where several mods share a script: only its commits whose subject has one of these words
# (all of them if none has)
KEYWORDS = {
    "Control Group Numbers": ["group number", "control group"],
    "Tooltip Background": ["tooltip"],
    "Mouse Cursor": ["cursor"],
    "Ten Five One Grid": ["grid", "review"],
    "GABES": ["gabes", "player colour", "review"],
    "Simplified Minimap": ["minimap", "review"],
    "Golden Bombard": ["bombard", "official"],
    "Princess Yodit": ["yodit", "gbeto", "official"],
    "Colorful Siege Ram": ["ram", "official"],
    "Festive Spearman": ["spearman", "official"],
    "photon-laser": ["photon", "particle"],
    "Lightning Conversion": ["lightning", "conversion", "particle"],
    "relic glow sun light v2": ["relic glow", "particle"],
    "Clear Villager": ["villager creation", "clear villager", "sound"],
    "Original Sounds": ["original sounds", "sound"],
    "Herdable Stew": ["stew", "villager event"],
    "Boar Banquet": ["banquet", "boar", "villager event"],
    "Boxer Villagers": ["boxer", "villager event"],
    "villagers and trade": ["villager", "trade", "highlighter"],
    "herd animals": ["herd", "highlighter"],
    "monks and priests": ["monk", "priest", "highlighter"],
}
# game mods put together from SLD files of several output folders, without a mod folder here:
# (game folder, [(output folder, script)], what it is)
LOOSE = [
    ("[sempire] jarl mameluke_range and mule cart",
     [("4_units_animals/mameluke", "mameluke_heroes.py"),
      ("4_units_animals/mule_cart", "mule_cart_smaller.py")],
     "The Mameluke shown as the old Jarl and the Elite Mameluke as Shah Ismail, both with a range "
     "ring; the mule cart at three quarters of its size. The folder also holds older work of the "
     "same mod (side folders the game does not read)."),
    ("[sempire] manadala mango", [("4_units_animals/mangonel", "mangonel_range.py")],
     "The mangonel with its range ring of 7 tiles (idle, walk, attack). The folder also holds "
     "older _old.sld and SMX files the game does not use."),
    ("[sempire] town center farms",
     [("5_buildings_walls/building_farms/town_center", "buildings_farms.py"),
      ("5_buildings_walls/town_center_dark/15_tc-dark-ranges-all-that-fits",
       "town_center_ring_halves.py")],
     "The outlines of the eight farms around every town center; the dark town center with its "
     "range rings, every sprite holding all that fits its width (version 15 in "
     "output/5_buildings_walls/town_center_dark, installed 2026-12-03; version 10 before)."),
    ("[sempire] town center farms - mill",
     [("5_buildings_walls/building_farms/mill", "mill_foundation.py"),
      ("5_buildings_walls/building_farms/mill_other", "buildings_farms.py")],
     "The farm outlines around every mill, folwark, settlement and granary; the mill's "
     "foundation with Anne HK's sign."),
    ("[sempire] berries dark 50 210", [("6_trees_plants_fish/berries", "berry_shadows.py")],
     "Berry bushes at half their size on a dark tile."),
]
# built mods that are not meant to be in the game: what replaced them
REPLACED_BY = {
    "[sempire] photon-laser v2": "[sempire] photon-laser v3 aligned",
    "[sempire] relic glow sun light v2": "[sempire] relic glow sun light v3 fast beam",
    "[sempire] relic glow sun light v3": "[sempire] relic glow sun light v3 fast beam (the same, "
                                         "slower beam)",
    "[sempire] Short Walls (proper SLD) - from 604137_[RoomOnFire] - Short Walls":
        "[sempire] Short Walls (proper SLD, RoomOnFire height)",
    "[sempire] ui 100-40 bottom - cropped -mix - 4k v2": "[sempire] ui 100-40 bottom - cropped -mix - 4k v3",
    "[sempire] units as heroes": "[sempire] units as heroes resynced",
    "[sempire] units as heroes earlier attacks": "[sempire] units as heroes resynced",
    "[sempire] official 96732_[DressToImpress] Golden Sheep - with icon":
        "[sempire] animal icons (the golden sheep is in it)",
}
# notes on game mods that were not built here (by their title in the mod list)
GAME_NOTES = {
    "[sempire] map 21749_Simplified Minimap Colors": "replaced by its [sempire] v2 above, still on",
    "[sempire] GABES Vibrant Color Palette": "replaced by its [sempire] v2 above, still on",
    "[sempire] 0xDB Ten Five One Grid": "replaced by its [sempire] v2 above, still on",
    "14329_Clear Villager Creation Sound": "replaced by the [sempire] v2 above, which has all its files; still on",
}
# -------------------------------------------------------------------------

_digests: Dict[Path, str] = {}


def digest(path: Path) -> str:
    if path not in _digests:
        h = hashlib.sha1()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        _digests[path] = h.hexdigest()
    return _digests[path]


def files(root: Path) -> Dict[str, Path]:
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}


def stamp(paths) -> str:
    times = [p.stat().st_mtime for p in paths]
    return datetime.fromtimestamp(max(times)).strftime("%Y-%m-%d %H:%M") if times else "-"


def read_info(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"), strict=False)
    except (OSError, ValueError):
        return {}


def commits(scripts: List[str]) -> List[Tuple[str, str, str]]:
    """(date, hash, subject) of every commit that changed one of the scripts, newest first."""
    paths = [f"mandala/scripts/{name}" for name in scripts]
    out = subprocess.run(["git", "-C", str(REPO), "log", "--date=format:%Y-%m-%d %H:%M",
                          "--format=%ad\t%h\t%s", "--"] + paths,
                         capture_output=True, text=True, encoding="utf-8").stdout
    return [tuple(line.split("\t", 2)) for line in out.splitlines() if line.count("\t") >= 2]


def changelog(name: str, scripts: List[str]) -> List[Tuple[str, str, str]]:
    found = commits(scripts)
    words = next((w for key, w in KEYWORDS.items() if key.lower() in name.lower()), None)
    if words:
        picked = [c for c in found if any(w in c[2].lower() for w in words)]
        if picked:
            return picked
    return found


@dataclass
class Entry:
    game: str                               # folder name in mods\local
    built: List[Path]                       # folders in output/
    scripts: List[str]
    description: str
    status: str = ""
    same: bool = False                      # the installed copy is the build
    details: List[str] = field(default_factory=list)
    built_date: str = "-"
    game_date: str = "-"


def compare_mod(built: Path, game: Path) -> Tuple[str, List[str]]:
    a, b = files(built), files(game)
    same, differ, missing = 0, [], []
    for name, path in a.items():
        if name not in b:
            missing.append(name)
        elif name == "info.json":
            if read_info(path).get("Title") == read_info(b[name]).get("Title"):
                same += 1
            else:
                differ.append("info.json (title)")
        elif digest(path) == digest(b[name]):
            same += 1
        else:
            differ.append(name)
    extra = sorted(set(b) - set(a))
    if not differ and not missing:
        status = f"**the same as the build** ({same} files)"
    else:
        status = (f"**differs from the build**: {len(differ)} files differ, {len(missing)} missing "
                  f"in the game, {same} the same")
    details = [f"differs: `{n.rsplit('/', 1)[-1]}`" for n in differ[:8]]
    details += [f"missing in the game: `{n.rsplit('/', 1)[-1]}`" for n in missing[:8]]
    if extra:
        details.append(f"{len(extra)} more files in the game folder only, e.g. `{extra[0]}`")
    return status, details


def compare_loose(folders: List[Path], game: Path) -> Tuple[str, List[str]]:
    graphics = game / GRAPHICS
    same, differ, missing = 0, [], []
    for folder in folders:
        for path in sorted(folder.glob("*.sld")):
            installed = graphics / path.name
            if not installed.is_file():
                missing.append(path.name)
            elif digest(path) == digest(installed):
                same += 1
            else:
                differ.append(path.name)
    built_names = {p.name for f in folders for p in f.glob("*.sld")}
    others = [p.name for p in graphics.iterdir() if p.is_file() and p.name not in built_names] \
        if graphics.is_dir() else []
    if not differ and not missing:
        status = f"**the same as the build** ({same} SLD files)"
    else:
        status = (f"**differs from the build**: {len(differ)} SLD files differ, {len(missing)} "
                  f"missing in the game, {same} the same")
    details = [f"differs: `{n}`" for n in differ[:8]] + [f"missing in the game: `{n}`" for n in missing[:8]]
    if others:
        details.append(f"{len(others)} more files in its graphics folder are not built here "
                       f"(older work), e.g. `{others[0]}`")
    return status, details


def first_paragraph(text: str) -> str:
    return text.split("\n\n")[0].strip() if text else ""


def main():
    status_list = json.loads((MODS / "mod-status.json").read_text(encoding="utf-8"))["Mods"]
    listed = {m["Path"].replace("//", "/"): m for m in status_list}
    entries: List[Entry] = []
    built_mods = sorted({p.parent for p in OUTPUT.rglob("info.json")
                         if "org" not in p.relative_to(OUTPUT).parts and p.parent.parent != OUTPUT})
    not_installed = []
    for mod in built_mods:
        where = mod.relative_to(OUTPUT).as_posix()
        fits = [folder for folder in SCRIPTS if where.startswith(folder + "/")]
        scripts = SCRIPTS_OF_MOD.get(mod.name, SCRIPTS[max(fits, key=len)] if fits else [])
        info = read_info(mod / "info.json")
        if not (MODS / "local" / mod.name).is_dir():
            not_installed.append((mod, scripts, info))
            continue
        entry = Entry(mod.name, [mod], scripts, first_paragraph(info.get("Description", "")))
        entry.status, entry.details = compare_mod(mod, MODS / "local" / mod.name)
        entry.same = entry.status.startswith("**the same")
        entry.built_date = stamp(files(mod).values())
        entries.append(entry)
    for game, parts, text in LOOSE:
        folders = [OUTPUT / folder for folder, _ in parts]
        entry = Entry(game, folders, sorted({s for _, s in parts}), text)
        entry.status, entry.details = compare_loose(folders, MODS / "local" / game)
        entry.same = entry.status.startswith("**the same")
        entry.built_date = stamp([p for f in folders for p in f.glob("*.sld")])
        entries.append(entry)
    for entry in entries:
        graphics = MODS / "local" / entry.game
        entry.game_date = stamp([p for p in files(graphics).values() if p.name != "info.json"])

    def place(entry):
        m = listed.get(f"local/{entry.game}")
        return (m["Priority"], m["Enabled"]) if m else (999, None)

    entries.sort(key=lambda e: place(e)[0])
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# The [sempire] mods: built here and in the game", "",
        f"Made by `mandala/scripts/mod_map.py` on {now}; run it again to bring it up to date. "
        "Game folder: `mods\\local\\<name>` under "
        f"`{MODS}`. Priority: the place in the game's mod list, 1 wins where two mods "
        "have the same file. \"The same as the build\" is checked file by file.", "",
        "| # | in the game | on | built in output/ | installed copy |", "|---|---|---|---|---|"]
    for entry in entries:
        priority, enabled = place(entry)
        state = "same" if entry.same else "**differs**"
        folders = ", ".join(f"`{f.relative_to(OUTPUT).as_posix()}`" for f in entry.built)
        lines.append(f"| {priority if priority != 999 else '-'} | {entry.game} | "
                     f"{'on' if enabled else 'off' if enabled is False else 'not listed'} | "
                     f"{folders} | {state} |")
    lines += ["", "## Each mod", ""]
    for entry in entries:
        priority, enabled = place(entry)
        folders = ", ".join(f"`output/{f.relative_to(OUTPUT).as_posix()}`" for f in entry.built)
        lines += [f"### {entry.game}", "",
                  f"- **In the game:** `mods\\local\\{entry.game}` - priority "
                  f"{priority if priority != 999 else '(not in the list)'}, "
                  f"{'on' if enabled else 'off'}; its files dated up to {entry.game_date}",
                  f"- **Built in:** {folders}, files dated up to {entry.built_date}",
                  f"- **Scripts:** " + (", ".join(f"`mandala/scripts/{s}`" for s in entry.scripts)
                                        or "-"),
                  f"- **Installed copy:** {entry.status}"]
        lines += [f"  - {d}" for d in entry.details]
        if entry.description:
            lines += ["", "> " + entry.description.replace("\n", "  \n> ")]
        log = changelog(entry.game, entry.scripts)
        if log:
            lines += ["", "Changelog (commits of its scripts):", ""]
            lines += [f"- {date} `{sha}` {subject}" for date, sha, subject in log]
        lines.append("")
    lines += ["## Built here, not in the game", ""]
    for mod, scripts, info in not_installed:
        why = REPLACED_BY.get(mod.name, "not installed")
        lines.append(f"- **{mod.name}** - `output/{mod.relative_to(OUTPUT).as_posix()}`, files dated up "
                     f"to {stamp(files(mod).values())}; replaced by: {why}")
    lines += ["", "## In the game, not built here", ""]
    mapped = {f"local/{e.game}" for e in entries}
    for m in sorted(status_list, key=lambda m: m["Priority"]):
        path = m["Path"].replace("//", "/")
        if path in mapped:
            continue
        kind = "Workshop (subscribed)" if path.startswith("subscribed/") else "local"
        note = GAME_NOTES.get(m["Title"])
        lines.append(f"- {m['Priority']}. {m['Title']} - {kind}, {'on' if m['Enabled'] else 'off'}"
                     + (f" ({note})" if note else ""))
    TARGET.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{TARGET}: {len(entries)} mods in the game from here, {len(not_installed)} built and not "
          f"installed")


if __name__ == "__main__":
    main()
