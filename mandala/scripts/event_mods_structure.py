r"""EVENT_MODS.md: what is in input_data\9_event_mods\events, written from the folder itself.

input_data is not kept in git (game assets), so this file is the record of
how the event mods are sorted: every event's folder, the mods in it by side
(official, zetnus, another author), each mod's author as its info.json says
and what kinds of files it holds. With it the folder can be put together
again from the downloaded mods, or checked.

    .venv\Scripts\python.exe scripts\event_mods_structure.py

It reads MODS and writes OUTPUT (the project's EVENT_MODS.md). The text
around the listing - the rules, the sources, the special cases - is in this
script (HEAD, CASES); EVENTS names each event with its dates and the news
post on ageofempires.com that announced it. An event folder that EVENTS does
not name stops the script: add it there first.
"""
import json
import re
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
MODS = PROJECT.parent / "input_data" / "9_event_mods" / "events"
OUTPUT = PROJECT.parent / "EVENT_MODS.md"
NEWS = "https://www.ageofempires.com/news/"
NOT_MOD_FILES = {"info.json", "thumbnail.jpg", "thumbnail.png"}

# folder: (the event's name, when, the news post's last part of its address)
EVENTS = {
    "2019_12_Winter_Celebration": ("2019 Winter Celebration (a free mod, not a challenge event)", "17 Dec 2019", "2019-winter-celebration"),
    "2020_01_Lunar_New_Year": ("Lunar New Year", "21 Jan - 4 Feb 2020", "lny2019"),
    "2020_02_Age_of_Empires_DE_Anniversary": ("Age of Empires: DE Anniversary", "27 Feb - 12 Mar 2020", "aoede-anniversary-event"),
    "2020_03_Spring_Celebration": ("Spring Celebration", "31 Mar - 14 Apr 2020", "spring-celebration-event"),
    "2020_04_Greatest_Medieval_Technologies": ("The Greatest Medieval Technologies", "30 Apr - 13 May 2020", "medieval-technology-event-2020"),
    "2020_05_Mayhem": ("May-Hem", "28 May - 9 Jun 2020", "may-hem-event"),
    "2020_07_Mongolian_Civ_Celebration": ("Mongolian Civ Celebration", "21 Jul - 3 Aug 2020", "mongolian-civ-celebration"),
    "2020_08_Summer_World_Tour": ("Summer World Tour (and a short encore)", "25 Aug - 7 Sep 2020", "summer-world-tour"),
    "2020_09_Teutons_Civ_Celebration": ("Teutons Civ Celebration", "from 23 Sep 2020", "the-teutons-event"),
    "2020_10_Age_of_Empires_III_DE_Launch": ("The Age of Kings Celebrates the Age of Exploration (AoE III: DE launch)", "21 Oct - 3 Nov 2020", "aoe3de-launch-event"),
    "2020_11_Anniversary_Event": ("Anniversary Event", "17 Nov - 1 Dec 2020", "november-anniversary-event"),
    "2020_12_Winter_Festival": ("Winter Festival", "from 9 Dec 2020", "winter-festival-2020"),
    "2021_02_Jan2021_New_Year_Celebration": ("2021 New Year Celebration (update of 25 Jan)", "from 2 Feb 2021", "2021-new-year-celebration"),
    "2021_02_Feb2021_Comp-Stomp-Extravaganza": ("Comp-Stomp-Extravaganza", "from 16 Feb 2021", "aoe2de-comp-stomp-2021"),
    "2021_03_Mar2021_Women_of_History": ("Women of History", "from 25 Mar 2021", "aoe2de-woh-2021"),
    "2021_05_Apr2021_Celebrating_the_Ages": ("Celebrating the Ages", "4 - 24 May 2021", "aoe2de-celebrate-ages-2021"),
    "2021_07_Lords_of_the_West": ("Lords of the West", "6 - 20 Jul 2021", "lotw-event-2021"),
    "2021_08_Jungle_Summer_Vacation": ("Jungle Summer Vacation", "10 - 24 Aug 2021", "aoe2de-jungle-event"),
    "2021_10_Halloween_October_Event": ("Halloween October Event", "6 - 31 Oct 2021", "halloween_october_event"),
    "2021_11_Second_Anniversary_Celebration": ("Second Anniversary Celebration (no new mods: it unlocked the 2020 ones again)", "17 Nov - 1 Dec 2021", "join-the-age-of-empires-ii-de-second-anniversary-celebration"),
    "2021_12_Dec2021_Summer_Wonderland": ("Summer Wonderland", "14 Dec 2021 - 4 Jan 2022", "aoe_ii_de_summer_wonderland_event"),
    "2022_01_Jolly_Co-operation": ("Jolly Co-operation", "31 Jan - 14 Feb 2022", "aoe-ii-de-update-58259"),
    "2022_02_Venetian_Ball": ("Venetian Ball", "23 Feb - 8 Mar 2022", "come-join-the-party-its-a-venetian-ball-event"),
    "2022_03_Women_of_History_return": ("Women of History, again (the rewards of 2021)", "from 22 Mar 2022", "women-of-history-event-is-back"),
    "2022_04_Dynasties_of_India": ("Dynasties of India", "27 Apr - 13 May 2022", "age-of-empires-ii-definitive-edition-update-61321"),
    "2022_05_Villager_Vacation": ("Villager Vacation", "31 May - 14 Jun 2022", "age-of-empires-ii-definitive-edition-update-62085"),
    "2022_07_Sun_Festival": ("Sun Festival", "7 - 21 Jul 2022", "summer-is-on-and-so-is-the-sun-festival-event"),
    "2022_08_Dress_to_Impress": ("Dress to Impress", "29 Aug - 12 Sep 2022", "age-of-empires-ii-definitive-edition-update-66692"),
    "2022_09_Penguin_Party": ("Penguin Party", "19 Sep - 3 Oct 2022", "penguinparty_event_ageii_de"),
    "2022_10_AoE25_25th_Anniversary": ("25th Anniversary of Age of Empires", "25 Oct - 8 Nov 2022", "celebrate-age-anniversary-three-events"),
    "2022_12_Frosty_Friends_from_the_North": ("Frosty Friends from the North", "7 Dec 2022 - 3 Jan 2023", "age-of-empires-ii-definitive-edition-update-73855"),
    "2023_01_Upside_Down": ("Upside Down", "9 - 23 Jan 2023", "2023-is-upside-down-in-age-of-empires-ii-definitive-edition"),
    "2023_03_Xbox_Celebration": ("Xbox Celebration", "7 - 21 Mar 2023", "age-of-empires-ii-definitive-edition-update-78174"),
    "2023_04_Spicy_Expeditions": ("Spicy Expeditions", "11 - 25 Apr 2023", "age-of-empires-ii-definitive-edition-update-81058"),
    "2023_06_Minecraft_Legends": ("Minecraft Legends", "27 Jun - 11 Jul 2023", "come-play-the-minecraft-legends-event-in-age-ii-de"),
    "2023_07_Star_Age": ("Star Age", "26 Jul - 7 Aug 2023", "star_age_event-aoe-ii-de"),
    "2023_09_Return_of_Rome": ("Return of Rome", "6 - 20 Sep 2023", "journey-back-with-the-return-of-rome-event"),
    "2023_10_The_Mountain_Royals": ("The Mountain Royals (an expansion's release, not an event: its menu)", "31 Oct 2023", "new-dlc-available-now-the-mountain-royals"),
    "2025_05_The_Three_Kingdoms": ("The Three Kingdoms (an expansion's release: its menu)", "6 May 2025", "new-dlc-available-now-the-three-kingdoms"),
    "2026_02_The_Last_Chieftains": ("The Last Chieftains (an expansion's release: its menu)", "17 Feb 2026", "new-dlc-available-now-the-last-chieftains"),
    "2026_09_The_Viking_Sagas": ("The Viking Sagas (an expansion's release: its menu music)", "22 Sep 2026", "the-viking-sagas-available-now-for-age-of-empires-ii-definitive-edition"),
}

HEAD = r"""# Event mods: what is in `input_data\9_event_mods\events`

Written by `mandala/scripts/event_mods_structure.py` from the folder as it
is; run it again after changing the folder. `input_data` is not in git, so
this file is the record of the layout: with it the folder can be put together
again from the downloaded mods, or checked against.

The official in-game events of Age of Empires II: Definitive Edition ran from
December 2019 to September 2023 (no update post since announces one). Each
gave two to six mods, published by the game's team as "AoE Official"; Zetnus,
of the game's team, also published a copy of nearly every one under his own
name "in case you missed it", with the event's main menu as a mod of its own.

## The layout

```
input_data\9_event_mods\events\
  <year>_<month>_<Event_Name>\        the month the event began; words joined by _
    official\<mod folders>             mods whose info.json says "AoE Official"
    zetnus\<mod folders>               Zetnus's copies
    <another author>\<mod folders>     a version by somebody else, under that author's name
    *.txt                              notes on that event, where it needs them
```

* A mod folder is the folder as the game downloads it into `mods\subscribed`:
  `<mod id>_<title>`, unchanged, with its `info.json`.
* The event's name follows the news post. Where the mods carry a month tag of
  their own that differs from the event's name, the tag is part of the folder
  name: `2021_02_Jan2021_New_Year_Celebration` holds the `[Jan2021]` mods.
  May-Hem is `Mayhem`, as its mods spell it.
* Official mods are told by the tag in their title, `[Spring]`, `[Mayhem]`,
  ...; Zetnus's by `<year> <event> - <what>` or `<Event> Event - <what>`.

## Where the mods came from (2026-12-04)

* `official`: the 84 mods of `input_data\9_event_mods\earlier_copies\official_mods` (collected earlier,
  partly from another player), and those the user subscribed to that day in
  the game. Where both had a mod, the files were the same.
* `zetnus`: the mods by Zetnus in the game's `mods\subscribed`, downloaded
  that day.
* Everything was copied, not moved. Folder names were not changed.

## Formats by time

| Events | official | zetnus |
|--------|----------|--------|
| Lunar New Year, AoE: DE Anniversary (early 2020) | SMX, never converted | SMX, the same bytes |
| Spring 2020 to the 25th Anniversary (October 2022) | SLD | SMX |
| Frosty Friends (December 2022) to Return of Rome | SLD | SLD, the same bytes |

Files that are not sprites (particle effects, sounds, terrain, lighting) are
the same bytes on both sides in every event. The game's own graphics went to
SLD with update 66692 (29 August 2022); the official mods were converted
between November 2022 and January 2023, so Zetnus's copies of the three
events after that update are still SMX.
"""

CASES = r"""## Special cases

* **Winter 2019** has no copy by Zetnus. `DayCrayfish9977` holds mod 3522, a
  copy of the official mod in SMX with the author's own changes mixed in,
  split into `- basic` (the same pictures as the official mod), `- modified`
  (all trees at half size, ten more stump and felled-tree files, every
  terrain texture with a tile grid) and `- not sure` (the snowball and the
  burning present, which today's official mod does not have).
  `about_this_split.txt` in `- basic` says how each was checked.
* **25th Anniversary** reused three mods of 2020 under a new title: the mod
  ids are the old ones (3632 Scout, 14787 Golden Bombard Cannons, 18715
  Musketeers). Each is in its first event's folder and a second time here;
  `aoe25_reused_mods.txt` says which is from where. Only 110117 is new.
* **Second Anniversary** gave no new mods; the folder holds its main menu:
  the official one (it has no id of its own here, it came inside mod 52205),
  Zetnus's copy and `Gaudio3342`'s moved version. `about_this_folder.txt`.
* **Women of History, again** (March 2022) repeated the rewards of 2021: its
  folder is empty on purpose.
* **Celebrating the Ages** also gave the Musketeer skin, which is 18715, in
  the AoE III launch's folder.
* **Star Age** has a third water mod, `Slava7263`'s 182852 "[Star Age] Dark
  Water" (its folder is named `..._modified`), beside the official one and
  Zetnus's copy.
* The four last folders are not events but releases of expansions, kept for
  their menus; their month is the release's.
* Not here, because they were never published as mods: the Spring event's
  saturated player colours and the Mongol event's yurt houses (both only
  "during the event"), and every cheat code.

## What is known about these mods

`experiments/2026-12-04_event_mods_smx_sld` (its README, and the tables in
`data/`) holds the comparison of the official SLD mods with the SMX copies
and of both with the game's files of 2026-12-04. In short, wrong in the
official SLD and right in the SMX copy: the Boar Banquet (no fall), the
Colorful Siege Ram's idle (961 frames for 16), the Laser Beam Arrows' spear
(one direction), the King to Queen's death (60 frames a direction on kings of
30 or 45), the Snow Man-At-Arms' idle (961 for 481), the New Year decoration
(grey), the Penguin Knights (a dark bear), the Winter 2019 gift piles
(swapped) and snowball (missing), the Herdable Stew's goat and goose decay
(a frame late). Wrong in both: the Golden Bombard Cannons' decay (30 frames a
direction for 20).
"""
# -------------------------------------------------------------------------


def author(mod: Path) -> str:
    """The Author of the mod's info.json; the game leaves some of these files not
    quite JSON (a line break or a bare quote inside the description), so the
    field is then read by its own."""
    try:
        text = (mod / "info.json").read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return "no info.json"
    try:
        return json.loads(text).get("Author", "?")
    except ValueError:
        found = re.search(r'"Author"\s*:\s*"([^"]*)"', text)
        return found.group(1) if found else "?"


def kinds(mod: Path) -> str:
    """'sld 12, dds 1': the mod's files by ending, most first."""
    count = Counter(p.suffix.lower().lstrip(".") or "?" for p in mod.rglob("*")
                    if p.is_file() and p.name.lower() not in NOT_MOD_FILES)
    return ", ".join(f"{ending} {n}" for ending, n in count.most_common()) or "no files"


def mod_id(name: str):
    head = name.split("_", 1)[0]
    return (0, int(head), name) if head.isdigit() else (1, 0, name.lower())


def main():
    events = sorted(p for p in MODS.iterdir() if p.is_dir())
    unknown = [p.name for p in events if p.name not in EVENTS]
    if unknown:
        raise SystemExit("not in EVENTS: " + ", ".join(unknown))
    lines = [HEAD.rstrip(), "", "## The events", "",
             "| Folder | Event | When | official | zetnus |", "|--------|-------|------|---------:|-------:|"]
    total = Counter()
    for event in events:
        name, when, post = EVENTS[event.name]
        n = {side: len([d for d in (event / side).iterdir() if d.is_dir()]) if (event / side).is_dir() else 0
             for side in ("official", "zetnus")}
        total.update(n)
        lines.append(f"| `{event.name}` | [{name}]({NEWS}{post}/) | {when} | {n['official']} | {n['zetnus']} |")
    lines.append(f"| {len(events)} folders | | | {total['official']} | {total['zetnus']} |")
    # mods that sit on a side their info.json does not name
    expected = {"official": "AoE Official", "zetnus": "Zetnus"}
    odd = []
    for event in events:
        for side, who in expected.items():
            if (event / side).is_dir():
                odd += [f"- `{event.name}\\{side}\\{mod.name}`: author {author(mod)}"
                        for mod in sorted(d for d in (event / side).iterdir() if d.is_dir()) if author(mod) != who]
    lines += ["", "## Mods whose author is not their folder's", "",
              "By `info.json`; worth a look when sorting further.", ""] + (odd or ["None."])
    lines += ["", CASES.rstrip(), "", "## Every folder", "",
              "Each mod with its author, as its `info.json` says, and its files by kind", "(without `info.json` and the thumbnail).", ""]
    for event in events:
        lines.append(f"### `{event.name}`")
        lines.append("")
        notes = sorted(p.name for p in event.iterdir() if p.is_file())
        sides = sorted((d for d in event.iterdir() if d.is_dir()),
                       key=lambda d: (d.name != "official", d.name != "zetnus", d.name.lower()))
        for side in sides:
            mods = sorted((d for d in side.iterdir() if d.is_dir()), key=lambda d: mod_id(d.name))
            lines.append(f"- **{side.name}**" + ("" if mods else ": empty"))
            for mod in mods:
                lines.append(f"  - `{mod.name}` - {author(mod)}; {kinds(mod)}")
        for note in notes:
            lines.append(f"- note: `{note}`")
        lines.append("")
    text = "\n".join(lines).rstrip() + "\n"
    OUTPUT.write_bytes(text.encode("utf-8"))
    print(f"written {OUTPUT}: {len(events)} events, {total['official']} official and {total['zetnus']} Zetnus mods, "
          f"{len(text.splitlines())} lines")


if __name__ == "__main__":
    main()
