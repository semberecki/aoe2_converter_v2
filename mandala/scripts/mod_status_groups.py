r"""Mod list in groups: the game's mod-status.json sorted by what each mod changes.

    .venv\Scripts\python.exe scripts\mod_status_groups.py

Reads a copy of the game's mod list (SOURCE) and writes the same list in the
order of GROUPS to OUTPUT, priorities renumbered 1, 2, 3 ... Nothing else
changes: same entries, same fields, the game's compact format, and the same
on/off but for the mods named in SWITCH_OFF, which are written switched off.
Copy the game's current mods\mod-status.json to SOURCE before a run (the
copy there goes stale: the game rewrites its list whenever mods change), and
the result over the game's file with the game closed.

Where two mods carry the same file, the one nearer priority 1 wins. Before
writing, the script reads every listed mod's files from MODS (read only) and
prints, for each file, any mod that wins it in the new order but did not in
the old. Pairs whose order was kept on purpose are marked in GROUPS. The one
change made on purpose: each v2 stands above the v1 it replaces - new mods
arrive at the bottom of the list, so the v2s had been hidden by their v1s
(Minimap v2 entirely, Clear Villager v2, six no-sand Grid v2 textures). The
v1s, still switched on, sit in the last group, where they win nothing.

A mod the game lists but GROUPS does not name stops the script: put it in a
group first (the game adds new mods at the bottom of mod-status.json).

GROUPS as of 2026-12-04: the v1 mods and the official mods the user has
unsubscribed from are gone from the list (Paprika Gunpowder, the official
Calculating Research FX and Confetti FX, the first Minimap, GABES and Grid
mods); in their places stand the v3 of the interface, the minimap, the laser
arrows, the priests' sunbeam and the animal icons, and the v2 of the two
official particle mods.
"""
import json
import os
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input_data" / "0_mod_list" / "mod_status" / "mod-status.json"
OUTPUT = PROJECT.parent / "output" / "0_mod_list" / "mod_status" / "mod-status.json"
MODS = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods")
NOT_GAME_FILES = {"info.json", "thumbnail.jpg", "thumbnail.png"}

# Mods by folder name (the Path after "local//" or "subscribed//"), top first.
GROUPS = [
    ("Interface: HUD, icons, cursors, tooltips", [
        "[sempire] ui 100-40 bottom - cropped -mix - 4k v3",
        "[sempire] icon highlighter - villagers and trade",
        "[sempire] icon highlighter - monks and priests",
        "[sempire] icon highlighter - herd animals",
        "3259_Better Civ Emblems",
        "[sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers",
        "[sempire] Tooltip Background faint - from 15311_Tooltip Background Remover",
        "[sempire] short tooltips v2",
        "17159_[KoBHV] Knock Out Area Attack Cursor",  # above the cursor set: its area-attack cursor wins
        "[sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set",
    ]),
    ("Menus and loading screen", [
        "2416_No Intro",
        "15618_Zetnus No Embers",
        "[sempire] Mr. Bean Loading Screen v2",
    ]),
    ("Terrain, player colours, minimap", [
        "[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2",
        "[sempire] 14940_GABES Vibrant Color Palette v2",
        "[sempire] map 21749_Simplified Minimap Colors v3",
    ]),
    ("Units and animals", [
        "[sempire] units as heroes resynced",  # above the festive spearman: its pikeman wins
        "[sempire] official 52159_[Carnival2022] Festive Spearman Line - fixed",
        "[sempire] official 14787_[AoE25] Golden Bombard Cannons - fixed",
        "[sempire] official 52155_[Carnival2022] Colorful Siege Ram - fixed",
        "[sempire] official 21735_[WomensHistory] Gbeto to Princess Yodit - fixed",
        "96741_[PenguinParty] Winter Eagle Warriors",
        "94223_[SunFestival] Elite Eagle Warrior Incan Halberd",
        "57504_[India] Battle Elephant Death Machines",
        "127197_[UpsideDown] PetardBarrel",
        "[sempire] priests with relic sunbeam v3",
        "[sempire] jarl mameluke_range and mule cart",
        "[sempire] manadala mango",
        "[sempire] sld 94071_Villager Event - Boxer Villagers",
        "[sempire] sld 94070_Villager Event - Boar Banquet",
        "[sempire] sld 94072_Villager Event - Herdable Stew",  # above animal icons: its llama death wins
        "[sempire] animal icons v3",
    ]),
    ("Buildings and walls", [
        "[sempire] town center farms",
        "[sempire] town center farms - mill",
        "[sempire] Building Foundation Label (with Player Colors) regenerated",
        "[sempire] sld 55841_Anne_HK - New Palisade Wall (with Player Color) No Flags version",
        "[sempire] Short Walls (proper SLD, RoomOnFire height) - from 604137_[RoomOnFire] - Short Walls",
        "211153_Anne_HK - New Dock for Fish Boom",
    ]),
    ("Trees, plants, berries, fish", [
        "[sempire] Small Trees (proper SLD) - from 22781_Anne_HK - Selected Small Trees with Grid Shadow",
        "[sempire] No more plants v2 - from 2553_No more plants",
        "[sempire] berries dark 50 210",
        "[sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - Bold Fish Border",
    ]),
    ("Projectiles and effects", [
        "14786_[GreatestTech] Larger Onager Projectiles",
        "[sempire] Laser Beam Arrows v3",
        "[sempire] photon-laser v3 aligned",
        "[sempire]Lightning Conversion plus fx v2",
        "[sempire] relic glow sun light v3 fast beam",
        "57501_[India] Unit Fire Footstep Particles",
        "48132_[Dec2021] Unit Upgrade Sunshine Particles",
        "[sempire] official 15544_[Mayhem] Calculating Research FX v2",
        "[sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2",
    ]),
    ("Sounds: single sounds above the full pack", [  # each of them wins over Original Sounds v2
        "[sempire] 14329_Clear Villager Creation Sound v2",
        "3635_[AOEDE] Wololo Sound for Monks",
        "18719_[Age3DE] Age 3 DE Gunpowder Sound",
        "27921_Apr2021 - Age 1 DE Military Unit Creation SFX",
        "27925_Apr2021 - Age 3 DE Shipment Available Age Up SFX",
        "[sempire] 2397_Original Sounds v2",
    ]),
    ("Switched off, or replaced by a v2 above", [
        "2548_Original Music",
        "[sempire] dat mod",
        "14329_Clear Villager Creation Sound",
    ]),
    ("Event main menus, switched off (the user, 2026-12-04: at the bottom and disabled)", [
        "[sempire] Fixed Anniversary 2021 Main Menu night",
        "47104_Fixed Anniversary 2021 Main Menu",
    ]),
]

# Mods written as switched off whatever the list says (folder names, as in GROUPS).
SWITCH_OFF = {
    "[sempire] Fixed Anniversary 2021 Main Menu night",
    "47104_Fixed Anniversary 2021 Main Menu",
}


def dump(status):
    """The game's own layout: one line, no spaces, no trailing newline."""
    return json.dumps(status, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def folder(mod):
    return mod["Path"].split("//", 1)[1]


def game_files(mod):
    """The files a mod puts over the game's, lowercased, relative to the mod."""
    root = MODS / mod["Path"].replace("//", os.sep)
    found = set()
    for here, _, names in os.walk(root):
        for name in names:
            rel = (Path(here) / name).relative_to(root).as_posix().lower()
            if rel not in NOT_GAME_FILES:
                found.add(rel)
    return found


def winners(mods, files):
    """For each file, the title of the switched-on mod nearest priority 1 that has it."""
    won = {}
    for mod in sorted(mods, key=lambda m: m["Priority"]):
        if mod["Enabled"]:
            for f in files[mod["Path"]]:
                won.setdefault(f, mod["Title"])
    return won


def main():
    raw = SOURCE.read_bytes()
    status = json.loads(raw)
    if dump(status) != raw:
        raise SystemExit(f"{SOURCE} is not in the game's layout; refusing to rewrite it")
    by_folder = {folder(m): m for m in status["Mods"]}

    order = [name for _, names in GROUPS for name in names]
    unnamed = [name for name in by_folder if name not in order]
    gone = [name for name in order if name not in by_folder]
    twice = sorted({name for name in order if order.count(name) > 1})
    if unnamed or gone or twice:
        for label, names in (("not in GROUPS", unnamed), ("not in the list", gone), ("twice in GROUPS", twice)):
            for name in names:
                print(f"{label}: {name}")
        raise SystemExit("fix GROUPS first")

    old = status["Mods"]
    new, priority = [], 0
    for title, names in GROUPS:
        first = priority + 1
        for name in names:
            priority += 1
            entry = dict(by_folder[name], Priority=priority)
            if name in SWITCH_OFF:
                entry["Enabled"] = False
            new.append(entry)
        print(f"{first:3d}-{priority:3d}  {title}")

    unknown = SWITCH_OFF - set(by_folder)
    if unknown:
        raise SystemExit(f"SWITCH_OFF names mods that are not in the list: {sorted(unknown)}")
    files = {m["Path"]: game_files(m) for m in old}
    before, after = winners(old, files), winners(new, files)
    nobody = "(no mod: the game's own file)"
    changed = Counter((before[f], after.get(f, nobody)) for f in before if before[f] != after.get(f, nobody))
    print(f"{len(before)} game files replaced by mods; the winner changes for {sum(changed.values())}:")
    for (was, now), count in sorted(changed.items()):
        print(f"  {count:4d}  {was}  ->  {now}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(dump(dict(status, Mods=new)))
    print(f"written {OUTPUT}")


if __name__ == "__main__":
    main()
