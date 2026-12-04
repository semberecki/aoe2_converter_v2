# Event mods: what is in `input_data\9_event_mods\events`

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

## The events

| Folder | Event | When | official | zetnus |
|--------|-------|------|---------:|-------:|
| `2019_12_Winter_Celebration` | [2019 Winter Celebration (a free mod, not a challenge event)](https://www.ageofempires.com/news/2019-winter-celebration/) | 17 Dec 2019 | 1 | 0 |
| `2020_01_Lunar_New_Year` | [Lunar New Year](https://www.ageofempires.com/news/lny2019/) | 21 Jan - 4 Feb 2020 | 3 | 4 |
| `2020_02_Age_of_Empires_DE_Anniversary` | [Age of Empires: DE Anniversary](https://www.ageofempires.com/news/aoede-anniversary-event/) | 27 Feb - 12 Mar 2020 | 4 | 5 |
| `2020_03_Spring_Celebration` | [Spring Celebration](https://www.ageofempires.com/news/spring-celebration-event/) | 31 Mar - 14 Apr 2020 | 5 | 7 |
| `2020_04_Greatest_Medieval_Technologies` | [The Greatest Medieval Technologies](https://www.ageofempires.com/news/medieval-technology-event-2020/) | 30 Apr - 13 May 2020 | 3 | 4 |
| `2020_05_Mayhem` | [May-Hem](https://www.ageofempires.com/news/may-hem-event/) | 28 May - 9 Jun 2020 | 3 | 4 |
| `2020_07_Mongolian_Civ_Celebration` | [Mongolian Civ Celebration](https://www.ageofempires.com/news/mongolian-civ-celebration/) | 21 Jul - 3 Aug 2020 | 1 | 2 |
| `2020_08_Summer_World_Tour` | [Summer World Tour (and a short encore)](https://www.ageofempires.com/news/summer-world-tour/) | 25 Aug - 7 Sep 2020 | 3 | 5 |
| `2020_09_Teutons_Civ_Celebration` | [Teutons Civ Celebration](https://www.ageofempires.com/news/the-teutons-event/) | from 23 Sep 2020 | 2 | 3 |
| `2020_10_Age_of_Empires_III_DE_Launch` | [The Age of Kings Celebrates the Age of Exploration (AoE III: DE launch)](https://www.ageofempires.com/news/aoe3de-launch-event/) | 21 Oct - 3 Nov 2020 | 5 | 5 |
| `2020_11_Anniversary_Event` | [Anniversary Event](https://www.ageofempires.com/news/november-anniversary-event/) | 17 Nov - 1 Dec 2020 | 3 | 4 |
| `2020_12_Winter_Festival` | [Winter Festival](https://www.ageofempires.com/news/winter-festival-2020/) | from 9 Dec 2020 | 3 | 4 |
| `2021_02_Feb2021_Comp-Stomp-Extravaganza` | [Comp-Stomp-Extravaganza](https://www.ageofempires.com/news/aoe2de-comp-stomp-2021/) | from 16 Feb 2021 | 3 | 4 |
| `2021_02_Jan2021_New_Year_Celebration` | [2021 New Year Celebration (update of 25 Jan)](https://www.ageofempires.com/news/2021-new-year-celebration/) | from 2 Feb 2021 | 3 | 4 |
| `2021_03_Mar2021_Women_of_History` | [Women of History](https://www.ageofempires.com/news/aoe2de-woh-2021/) | from 25 Mar 2021 | 3 | 3 |
| `2021_05_Apr2021_Celebrating_the_Ages` | [Celebrating the Ages](https://www.ageofempires.com/news/aoe2de-celebrate-ages-2021/) | 4 - 24 May 2021 | 2 | 3 |
| `2021_07_Lords_of_the_West` | [Lords of the West](https://www.ageofempires.com/news/lotw-event-2021/) | 6 - 20 Jul 2021 | 2 | 4 |
| `2021_08_Jungle_Summer_Vacation` | [Jungle Summer Vacation](https://www.ageofempires.com/news/aoe2de-jungle-event/) | 10 - 24 Aug 2021 | 3 | 4 |
| `2021_10_Halloween_October_Event` | [Halloween October Event](https://www.ageofempires.com/news/halloween_october_event/) | 6 - 31 Oct 2021 | 3 | 4 |
| `2021_11_Second_Anniversary_Celebration` | [Second Anniversary Celebration (no new mods: it unlocked the 2020 ones again)](https://www.ageofempires.com/news/join-the-age-of-empires-ii-de-second-anniversary-celebration/) | 17 Nov - 1 Dec 2021 | 1 | 1 |
| `2021_12_Dec2021_Summer_Wonderland` | [Summer Wonderland](https://www.ageofempires.com/news/aoe_ii_de_summer_wonderland_event/) | 14 Dec 2021 - 4 Jan 2022 | 3 | 4 |
| `2022_01_Jolly_Co-operation` | [Jolly Co-operation](https://www.ageofempires.com/news/aoe-ii-de-update-58259/) | 31 Jan - 14 Feb 2022 | 1 | 1 |
| `2022_02_Venetian_Ball` | [Venetian Ball](https://www.ageofempires.com/news/come-join-the-party-its-a-venetian-ball-event/) | 23 Feb - 8 Mar 2022 | 4 | 4 |
| `2022_03_Women_of_History_return` | [Women of History, again (the rewards of 2021)](https://www.ageofempires.com/news/women-of-history-event-is-back/) | from 22 Mar 2022 | 0 | 0 |
| `2022_04_Dynasties_of_India` | [Dynasties of India](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-61321/) | 27 Apr - 13 May 2022 | 4 | 4 |
| `2022_05_Villager_Vacation` | [Villager Vacation](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-62085/) | 31 May - 14 Jun 2022 | 3 | 4 |
| `2022_07_Sun_Festival` | [Sun Festival](https://www.ageofempires.com/news/summer-is-on-and-so-is-the-sun-festival-event/) | 7 - 21 Jul 2022 | 5 | 5 |
| `2022_08_Dress_to_Impress` | [Dress to Impress](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-66692/) | 29 Aug - 12 Sep 2022 | 5 | 5 |
| `2022_09_Penguin_Party` | [Penguin Party](https://www.ageofempires.com/news/penguinparty_event_ageii_de/) | 19 Sep - 3 Oct 2022 | 4 | 4 |
| `2022_10_AoE25_25th_Anniversary` | [25th Anniversary of Age of Empires](https://www.ageofempires.com/news/celebrate-age-anniversary-three-events/) | 25 Oct - 8 Nov 2022 | 5 | 2 |
| `2022_12_Frosty_Friends_from_the_North` | [Frosty Friends from the North](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-73855/) | 7 Dec 2022 - 3 Jan 2023 | 4 | 4 |
| `2023_01_Upside_Down` | [Upside Down](https://www.ageofempires.com/news/2023-is-upside-down-in-age-of-empires-ii-definitive-edition/) | 9 - 23 Jan 2023 | 4 | 4 |
| `2023_03_Xbox_Celebration` | [Xbox Celebration](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-78174/) | 7 - 21 Mar 2023 | 4 | 4 |
| `2023_04_Spicy_Expeditions` | [Spicy Expeditions](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-81058/) | 11 - 25 Apr 2023 | 4 | 4 |
| `2023_06_Minecraft_Legends` | [Minecraft Legends](https://www.ageofempires.com/news/come-play-the-minecraft-legends-event-in-age-ii-de/) | 27 Jun - 11 Jul 2023 | 4 | 4 |
| `2023_07_Star_Age` | [Star Age](https://www.ageofempires.com/news/star_age_event-aoe-ii-de/) | 26 Jul - 7 Aug 2023 | 4 | 4 |
| `2023_09_Return_of_Rome` | [Return of Rome](https://www.ageofempires.com/news/journey-back-with-the-return-of-rome-event/) | 6 - 20 Sep 2023 | 3 | 4 |
| `2023_10_The_Mountain_Royals` | [The Mountain Royals (an expansion's release, not an event: its menu)](https://www.ageofempires.com/news/new-dlc-available-now-the-mountain-royals/) | 31 Oct 2023 | 1 | 0 |
| `2025_05_The_Three_Kingdoms` | [The Three Kingdoms (an expansion's release: its menu)](https://www.ageofempires.com/news/new-dlc-available-now-the-three-kingdoms/) | 6 May 2025 | 1 | 0 |
| `2026_02_The_Last_Chieftains` | [The Last Chieftains (an expansion's release: its menu)](https://www.ageofempires.com/news/new-dlc-available-now-the-last-chieftains/) | 17 Feb 2026 | 1 | 1 |
| `2026_09_The_Viking_Sagas` | [The Viking Sagas (an expansion's release: its menu music)](https://www.ageofempires.com/news/the-viking-sagas-available-now-for-age-of-empires-ii-definitive-edition/) | 22 Sep 2026 | 1 | 0 |
| 41 folders | | | 121 | 136 |

## Mods whose author is not their folder's

By `info.json`; worth a look when sorting further.

- `2020_10_Age_of_Empires_III_DE_Launch\official\18714_[Age3DE] Main Menu`: author no info.json

## Special cases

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

## Every folder

Each mod with its author, as its `info.json` says, and its files by kind
(without `info.json` and the thumbnail).

### `2019_12_Winter_Celebration`

- **official**
  - `2245_2019 Winter Celebration Mod` - AoE Official; sld 106, dds 70, json 1
- **DayCrayfish9977**
  - `3522_Winter Celebration Mod - basic` - DayCrayfish9977; smx 34, dds 5, txt 1, json 1
  - `3522_Winter Celebration Mod - modified` - DayCrayfish9977; smx 78, dds 54
  - `3522_Winter Celebration Mod - not sure` - DayCrayfish9977; smx 4

### `2020_01_Lunar_New_Year`

- **official**
  - `3104_[LNY2020] Mandarin Resources` - AoE Official; smx 12
  - `3105_[LNY2020] Town Center Decorations` - AoE Official; smx 2
  - `3106_[LNY2020] Fireworks` - AoE Official; json 7, dds 1
- **zetnus**
  - `3340_2020 Lunar New Year - Main Menu` - Zetnus; jpg 1, png 1, dds 1
  - `3404_2020 Lunar New Year - Fireworks` - Zetnus; json 7, dds 1
  - `3405_2020 Lunar New Year - Mandarin Resources` - Zetnus; smx 12
  - `3415_2020 Lunar New Year - Town Center Decorations` - Zetnus; smx 2

### `2020_02_Age_of_Empires_DE_Anniversary`

- **official**
  - `3632_[AoE25] Scout` - AoE Official; smx 12
  - `3633_[AOEDE] Legionary Champions` - AoE Official; smx 10
  - `3634_[AOEDE] Priests` - AoE Official; smx 28
  - `3635_[AOEDE] Wololo Sound for Monks` - AoE Official; wem 3
- **zetnus**
  - `15286_2020 AoE1DE Anniversary - Main Menu` - Zetnus; png 9, jpg 1, dds 1
  - `15287_2020 AoE1DE Anniversary - AoE Scout Skin` - Zetnus; smx 12
  - `15288_2020 AoE1DE Anniversary - Legionary Skin for Champions` - Zetnus; smx 10
  - `15289_2020 AoE1DE Anniversary - Priest Skin for Monks` - Zetnus; smx 28
  - `15290_2020 AoE1DE Anniversary - Wololo Sounds for Monks` - Zetnus; wem 3

### `2020_03_Spring_Celebration`

- **official**
  - `3900_[Spring] Berry Bushes` - AoE Official; sld 12
  - `3901_[Spring] Floral Explosions` - AoE Official; json 4, dds 1
  - `3902_[Spring] Flower Arrows` - AoE Official; sld 12
  - `3903_[Spring] Lush Terrains` - AoE Official; dds 6
  - `3904_[Spring] Town Center` - AoE Official; sld 2
- **zetnus**
  - `4167_2020 Spring - Lush Terrains Grid` - Zetnus; dds 5
  - `4168_2020 Spring - Main Menu` - Zetnus; jpg 1, dds 1
  - `14298_2020 Spring - Lush Terrains` - Zetnus; dds 6
  - `14299_2020 Spring - Berry Bushes` - Zetnus; smx 12, png 1
  - `14300_2020 Spring - Town Center` - Zetnus; smx 2
  - `14301_2020 Spring - Flower Arrows` - Zetnus; smx 12
  - `14303_2020 Spring - Floral Explosions` - Zetnus; json 4, dds 1

### `2020_04_Greatest_Medieval_Technologies`

- **official**
  - `14786_[GreatestTech] Larger Onager Projectiles` - AoE Official; sld 6
  - `14787_[AoE25] Golden Bombard Cannons` - AoE Official; sld 10
  - `14788_[GreatestTech] Gunpowder Tracer FX` - AoE Official; json 1
- **zetnus**
  - `15185_2020 GreatestTech - Main Menu` - Zetnus; jpg 1, png 1, dds 1
  - `15283_2020 GreatestTech - Larger Onager Projectiles` - Zetnus; smx 6
  - `15284_2020 GreatestTech - Gunpowder Tracer FX` - Zetnus; json 1
  - `15285_2020 GreatestTech - Golden Bombard Cannons` - Zetnus; smx 10

### `2020_05_Mayhem`

- **official**
  - `15542_[Mayhem] Town Center Trophies Decoration` - AoE Official; sld 8
  - `15543_[Mayhem] Monk Unit Conversion FX` - AoE Official; json 4, dds 1
  - `15544_[Mayhem] Calculating Research FX` - AoE Official; json 4, dds 1
- **zetnus**
  - `15944_2020 Mayhem - Main Menu` - Zetnus; jpg 1, png 1, dds 1
  - `15945_2020 Mayhem - Calculating Research FX` - Zetnus; json 4, dds 1
  - `15946_2020 Mayhem - Monk Unit Conversation FX` - Zetnus; json 4, dds 1
  - `15947_2020 Mayhem - Town Center Trophies Decoration` - Zetnus; smx 8

### `2020_07_Mongolian_Civ_Celebration`

- **official**
  - `16458_[Mongols] Town Center Statue` - AoE Official; sld 2
- **zetnus**
  - `16654_2020 Mongols - Main Menu` - Zetnus; jpg 1, png 1, dds 1
  - `16968_2020 Mongols - Town Center Statue` - Zetnus; smx 2

### `2020_08_Summer_World_Tour`

- **official**
  - `17069_[Summer] Town Center Beach Scene` - AoE Official; sld 2
  - `17070_[Summer] Beach Terrain` - AoE Official; dds 1
  - `17071_[Summer] Beach Ball Projectiles` - AoE Official; sld 6
- **zetnus**
  - `17172_2020 Summer - Beach Terrain Grid` - Zetnus; dds 1
  - `17318_2020 Summer - Beach Terrain` - Zetnus; dds 1
  - `17319_2020 Summer - Beach Ball Projectiles` - Zetnus; smx 6
  - `17320_2020 Summer - Town Center Beach Scene` - Zetnus; smx 2
  - `17321_2020 Summer - Main Menu` - Zetnus; jpg 1, png 1, dds 1

### `2020_09_Teutons_Civ_Celebration`

- **official**
  - `18268_[Teutons] Town Center Decoration` - AoE Official; sld 2
  - `18269_[Teutons] Pretzel Projectiles` - AoE Official; sld 6
- **zetnus**
  - `18602_2020 Teutons - Town Center Decoration` - Zetnus; smx 2
  - `18604_2020 Teutons - Main Menu` - Zetnus; jpg 1, png 1, dds 1
  - `18606_2020 Teutons - Pretzel Projectiles` - Zetnus; smx 6

### `2020_10_Age_of_Empires_III_DE_Launch`

- **official**
  - `18714_[Age3DE] Main Menu` - no info.json; jpg 1, png 1, dds 1
  - `18715_[AoE25] Musketeers` - AoE Official; sld 10
  - `18716_[Age3DE] Town Center Decoration` - AoE Official; sld 2
  - `18717_[Age3DE] Capybara Cannonballs` - AoE Official; sld 4
  - `18719_[Age3DE] Age 3 DE Gunpowder Sound` - AoE Official; wem 9
- **zetnus**
  - `18960_2020 Age3DE - Main Menu` - Zetnus; jpg 1, png 1, dds 1
  - `18961_2020 Age3DE - Town Center Decoration` - Zetnus; smx 2
  - `18962_2020 Age3DE - Musketeers` - Zetnus; smx 10
  - `18963_2020 Age3DE - Capybara Cannonballs` - Zetnus; smx 4
  - `18964_2020 Age3DE - Age 3 DE Gunpowder Sound` - Zetnus; wem 9

### `2020_11_Anniversary_Event`

- **official**
  - `19317_[Anniversary2020] Town Center Birthday Decoration` - AoE Official; sld 2
  - `19318_[Anniversary2020] 1 Firework Explosions` - AoE Official; json 4, dds 1
  - `19319_[Anniversary2020] Research Complete Confetti FX` - AoE Official; json 7, dds 1
- **zetnus**
  - `19668_2020 Anniversary - Town Center Birthday Decoration` - Zetnus; smx 2
  - `19669_2020 Anniversary - Research Complete Confetti FX` - Zetnus; json 7, dds 1
  - `19670_2020 Anniversary - Firework Explosions` - Zetnus; json 4, dds 1
  - `19671_2020 Anniversary - Main Menu` - Zetnus; dds 2, jpg 1, png 1

### `2020_12_Winter_Festival`

- **official**
  - `19430_[Winter2020] Town Center Snowman Decoration` - AoE Official; sld 2
  - `19431_[Winter2020] Snow Man-At-Arms` - AoE Official; sld 10
  - `19432_[Winter2020] Gold Bells Resource` - AoE Official; sld 6
- **zetnus**
  - `20161_2020 Winter - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `20162_2020 Winter - Snow Man-At-Arms` - Zetnus; smx 10
  - `20163_2020 Winter - Town Center Snowman Decoration` - Zetnus; smx 2
  - `20164_2020 Winter - Gold Bells Resource` - Zetnus; smx 6

### `2021_02_Feb2021_Comp-Stomp-Extravaganza`

- **official**
  - `21036_[Feb2021] Binary Code Research FX` - AoE Official; json 4, dds 1
  - `21037_[Feb2021] Laser Beam Arrows` - AoE Official; sld 16
  - `21038_[Feb2021] Standard AI Recognition` - AoE Official; per 1
- **zetnus**
  - `21547_Feb2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `21548_Feb2021 - Laser Beam Arrows` - Zetnus; smx 16
  - `21549_Feb2021 - Binary Code Research FX` - Zetnus; json 4, dds 1
  - `21550_Feb2021 - Standard AI Recognition` - Zetnus; per 1

### `2021_02_Jan2021_New_Year_Celebration`

- **official**
  - `20537_[Jan2021] NYE Town Center Decoration` - AoE Official; sld 2
  - `20538_[Jan2021] NYE Age UP SFX` - AoE Official; wem 1
  - `20539_[Jan2021] NYE Age Up Particles` - AoE Official; json 7, dds 1
- **zetnus**
  - `21057_Jan2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `21544_Jan2021 - Age Up Particles` - Zetnus; json 7, dds 1
  - `21545_Jan2021 - Age UP SFX` - Zetnus; wem 1
  - `21546_Jan2021 - Town Center Decoration` - Zetnus; smx 2

### `2021_03_Mar2021_Women_of_History`

- **official**
  - `21733_[WomensHistory] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `21735_[WomensHistory] Gbeto to Princess Yodit` - AoE Official; sld 12
  - `21737_[WomensHistory] King to Queen` - AoE Official; sld 60, txt 17, png 7, dds 7
- **zetnus**
  - `22518_Mar2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `22519_Mar2021 - Gbeto to Princess Yodit` - Zetnus; smx 12
  - `22520_Mar2021 - King to Queen` - Zetnus; smx 60, dds 7

### `2021_05_Apr2021_Celebrating_the_Ages`

- **official**
  - `22306_[Apr2021] Age 1 DE Military Unit Creation SFX` - AoE Official; wem 7
  - `22307_[Apr2021] Age 3 DE Shipment Available Age Up SFX` - AoE Official; wem 1
- **zetnus**
  - `27917_Apr2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `27921_Apr2021 - Age 1 DE Military Unit Creation SFX` - Zetnus; wem 7
  - `27925_Apr2021 - Age 3 DE Shipment Available Age Up SFX` - Zetnus; wem 1

### `2021_07_Lords_of_the_West`

- **official**
  - `28899_[LOTW] Coustillier Town Center Decoration` - AoE Official; sld 2
  - `28901_[LOTW] Sand Donjons on Beach Terrain` - AoE Official; dds 1
- **zetnus**
  - `40340_2021 LotW - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `40341_2021 LotW - Coustillier Town Center Decoration` - Zetnus; smx 2
  - `40342_2021 LotW - Sand Donjons on Beach Terrain` - Zetnus; dds 1
  - `40344_2021 LotW - Roger Bosso Knight` - Zetnus; smx 12
- note: `about_roger_bosso.txt`

### `2021_08_Jungle_Summer_Vacation`

- **official**
  - `28881_[Jungle2021] Replace all Birds with Macaws` - AoE Official; sld 32
  - `28884_[Jungle2021] Banana Trebuchet Projectiles` - AoE Official; sld 6
  - `28889_[Jungle2021] Amazon Arbalesters` - AoE Official; sld 10, dds 1
- **zetnus**
  - `42849_Jungle2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `42851_Jungle2021 - Replace all Birds with Macaws` - Zetnus; smx 32
  - `42852_Jungle2021 - Banana Trebuchet Projectiles` - Zetnus; smx 6
  - `42853_Jungle2021 - Amazon Arbalesters` - Zetnus; smx 10, dds 1

### `2021_10_Halloween_October_Event`

- **official**
  - `44562_[Halloween2021] Pumpkin Patch Farm` - AoE Official; dds 2
  - `44563_[Halloween2021] Town Center Scarecrow` - AoE Official; sld 2
  - `44564_[Halloween2021] Pumpkin Knight` - AoE Official; sld 12
- **zetnus**
  - `46452_Halloween2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `46453_Halloween2021 - Pumpkin Knight` - Zetnus; smx 12
  - `46454_Halloween2021 - Pumpkin Patch Farm` - Zetnus; dds 2
  - `46455_Halloween2021 - Town Center Scarecrow` - Zetnus; smx 2

### `2021_11_Second_Anniversary_Celebration`

- **official**
  - `[Anniversary2021] Main Menu` - AoE Official; dds 2, jpg 1, png 1
- **zetnus**
  - `52279_Anniversary2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
- **Gaudio3342**
  - `47104_Fixed Anniversary 2021 Main Menu` - Gaudio3342; dds 2, jpg 1, png 1
- note: `about_this_folder.txt`

### `2021_12_Dec2021_Summer_Wonderland`

- **official**
  - `48130_[Dec2021] Town Center Decoration` - AoE Official; sld 2
  - `48131_[Dec2021] Pineapple Resource Bushes` - AoE Official; sld 12
  - `48132_[Dec2021] Unit Upgrade Sunshine Particles` - AoE Official; json 2, dds 1
- **zetnus**
  - `50470_December2021 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `50471_Dec2021 - Pineapple Resource Bushes` - Zetnus; smx 12
  - `50472_Dec2021 - Unit Upgrade Sunshine Particles` - Zetnus; json 2, dds 1
  - `50473_Dec2021 - Town Center Decoration` - Zetnus; smx 2

### `2022_01_Jolly_Co-operation`

- **official**
  - `43014_[Co-op] Town Center Decoration` - AoE Official; sld 2
- **zetnus**
  - `52244_2022 Co-op - Town Center Decoration` - Zetnus; smx 2

### `2022_02_Venetian_Ball`

- **official**
  - `52154_[Carnival2022] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `52155_[Carnival2022] Colorful Siege Ram` - AoE Official; sld 10
  - `52157_[Carnival2022] Jester Queen Town Center Decoration` - AoE Official; sld 2
  - `52159_[Carnival2022] Festive Spearman Line` - AoE Official; sld 30
- **zetnus**
  - `54751_Carnival2022 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `54752_Carnival2022 - Jester Queen Town Center Decoration` - Zetnus; smx 2
  - `54755_Carnival2022 - Festive Spearman Line` - Zetnus; smx 30
  - `54756_Carnival2022 - Colorful Siege Ram` - Zetnus; smx 10

### `2022_03_Women_of_History_return`

- **official**: empty
- **zetnus**: empty

### `2022_04_Dynasties_of_India`

- **official**
  - `57497_[India] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `57501_[India] Unit Fire Footstep Particles` - AoE Official; json 5, dds 1
  - `57504_[India] Battle Elephant Death Machines` - AoE Official; sld 10
  - `57505_[India] Town Center Decoration` - AoE Official; sld 2
- **zetnus**
  - `72461_India - Battle Elephant Death Machines` - Zetnus; smx 10
  - `72462_India - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `72463_India - Town Center Decoration` - Zetnus; smx 2
  - `72464_India - Unit Fire Footstep Particles` - Zetnus; json 5, dds 1

### `2022_05_Villager_Vacation`

- **official**
  - `60285_[Villager] Boxer Villagers` - AoE Official; sld 4
  - `60286_[Villager] Herdable Stew` - AoE Official; sld 44
  - `60287_[Villager] Boar Banquet` - AoE Official; sld 8
- **zetnus**
  - `94069_Villager Event - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `94070_Villager Event - Boar Banquet` - Zetnus; smx 4
  - `94071_Villager Event - Boxer Villagers` - Zetnus; smx 4
  - `94072_Villager Event - Herdable Stew` - Zetnus; smx 44

### `2022_07_Sun_Festival`

- **official**
  - `94221_[SunFestival] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `94222_[SunFestival] Moonlit Night Lighting` - AoE Official; json 1
  - `94223_[SunFestival] Elite Eagle Warrior Incan Halberd` - AoE Official; sld 10
  - `94224_[SunFestival] Scorching Sun Lighting` - AoE Official; json 1
  - `94225_[SunFestival] Relic Sun Marker` - AoE Official; json 2, dds 1
- **zetnus**
  - `97905_SunFestival - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `97906_SunFestival - Relic Sun Marker` - Zetnus; json 2, dds 1
  - `97907_SunFestival - Elite Eagle Warrior Incan Halberd` - Zetnus; smx 10
  - `97908_SunFestival - Scorching Sun Lighting` - Zetnus; json 1
  - `97909_SunFestival - Moonlit Night Lighting` - Zetnus; json 1

### `2022_08_Dress_to_Impress`

- **official**
  - `96731_[DressToImpress] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `96732_[DressToImpress] Golden Sheep` - AoE Official; sld 10
  - `96733_[DressToImpress] Man-At-Arms with Xoloti Sword` - AoE Official; sld 10
  - `96734_[DressToImpress] Crusader Knight replaces Paladin` - AoE Official; sld 12
  - `96735_[DressToImpress] Black Knight` - AoE Official; sld 12
- **zetnus**
  - `109600_DressToImpress - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `109601_DressToImpress - Golden Sheep` - Zetnus; smx 10
  - `109602_DressToImpress - Black Knight` - Zetnus; smx 12
  - `109603_DressToImpress - Crusader Knight replaces Paladin` - Zetnus; smx 12
  - `109604_DressToImpress - Man-At-Arms with Xolotl Sword` - Zetnus; smx 10

### `2022_09_Penguin_Party`

- **official**
  - `96738_[PenguinParty] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `96739_[PenguinParty] Town Center Decoration` - AoE Official; sld 2
  - `96741_[PenguinParty] Winter Eagle Warriors` - AoE Official; sld 10
  - `96742_[PenguinParty] Penguin Knights` - AoE Official; sld 12
- **zetnus**
  - `112769_PenguinParty - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `112770_PenguinParty - Town Center Decoration` - Zetnus; smx 2
  - `112771_PenguinParty - Winter Eagle Warriors` - Zetnus; smx 10
  - `112772_PenguinParty - Penguin Knights` - Zetnus; smx 12

### `2022_10_AoE25_25th_Anniversary`

- **official**
  - `3632_[AoE25] Scout` - AoE Official; smx 12
  - `14787_[AoE25] Golden Bombard Cannons` - AoE Official; sld 10
  - `18715_[AoE25] Musketeers` - AoE Official; sld 10
  - `110116_[AoE25] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `110117_[AoE25] Town Center Decoration` - AoE Official; sld 2
- **zetnus**
  - `126737_AoE25 - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `126738_AoE25 - Town Center Decoration` - Zetnus; smx 2
- note: `aoe25_reused_mods.txt`

### `2022_12_Frosty_Friends_from_the_North`

- **official**
  - `126034_[FrostyFriends] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `126035_[FrostyFriends] Reindeers` - AoE Official; sld 12
  - `126036_[FrostyFriends] Christmas Tree Projectile` - AoE Official; sld 4
  - `126037_[FrostyFriends] Hrimfaxi the frost-maned horse` - AoE Official; sld 12
- **zetnus**
  - `128261_FrostyFriends - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `128262_FrostyFriends - Christmas Tree Projectile` - Zetnus; sld 4
  - `128263_FrostyFriends - Reindeers` - Zetnus; sld 12
  - `128265_FrostyFriends - Hrimfaxi the frost-maned horse` - Zetnus; sld 12

### `2023_01_Upside_Down`

- **official**
  - `127194_[UpsideDown] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `127195_[UpsideDown] MonkCart` - AoE Official; sld 4
  - `127197_[UpsideDown] PetardBarrel` - AoE Official; sld 4
  - `127198_[UpsideDown] ParthianTactics` - AoE Official; sld 12
- **zetnus**
  - `129994_UpsideDown Event - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `129996_UpsideDown Event - MonkCart` - Zetnus; sld 4
  - `129998_UpsideDown Event - ParthianTactics` - Zetnus; sld 12
  - `166943_UpsideDown Event - PetardBarrel` - Zetnus; sld 4

### `2023_03_Xbox_Celebration`

- **official**
  - `150775_[XboxCelebration] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `150776_[XboxCelebration] Xbox Trebuchet Projectiles` - AoE Official; sld 6
  - `150777_[XboxCelebration] Xbox Controller Relic` - AoE Official; sld 2
  - `150778_[XboxCelebration] Xbox Fridge Siege Tower` - AoE Official; sld 8
- **zetnus**
  - `165929_XboxCelebration Event - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `165930_XboxCelebration Event - Xbox Controller Relic` - Zetnus; sld 2
  - `165931_XboxCelebration Event - Xbox Fridge Siege Tower` - Zetnus; sld 8
  - `165932_XboxCelebrationEvent - Xbox Trebuchet Projectiles` - Zetnus; sld 6

### `2023_04_Spicy_Expeditions`

- **official**
  - `125102_[SpicyExpeditions] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `125103_[SpicyExpeditions] Saffron Farms` - AoE Official; dds 4
  - `125104_[SpicyExpeditions] Colorful Shop` - AoE Official; sld 2
  - `125105_[SpicyExpeditions] Paprika Gunpowder` - AoE Official; dds 12, png 1
- **zetnus**
  - `167357_SpicyExpeditions Event - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `167358_SpicyExpeditions Event - Colorful Shop` - Zetnus; sld 2
  - `167359_SpicyExpeditions Event - Paprika Gunpowder` - Zetnus; dds 12, png 1
  - `167360_SpicyExpeditions Event - Saffron Farms` - Zetnus; dds 4

### `2023_06_Minecraft_Legends`

- **official**
  - `170214_[MinecraftLegends] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `170215_[MinecraftLegends] Warboars` - AoE Official; sld 12
  - `170216_[MinecraftLegends] Militia Piglins` - AoE Official; sld 10
  - `170217_[MinecraftLegends] Creeper Petards` - AoE Official; sld 4
- **zetnus**
  - `171335_MinecraftLegends Event - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `171336_MinecraftLegends Event - Creeper Petards` - Zetnus; sld 4
  - `171337_MinecraftLegends Event - Militia Piglins` - Zetnus; sld 10
  - `171338_MinecraftLegends Event - Warboars` - Zetnus; sld 12

### `2023_07_Star_Age`

- **official**
  - `171787_[StarAge] Main Menu` - AoE Official; dds 2, jpg 1, png 1
  - `171788_[Star Age] Champion Photon Man` - AoE Official; sld 10
  - `171789_[Star Age] Water Replacement` - AoE Official; dds 5, json 1
  - `171791_[Star Age] Town Center decoration` - AoE Official; sld 2
- **zetnus**
  - `184632_Star Age Event - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `184633_Star Age Event - Town Center decoration` - Zetnus; sld 2
  - `184634_Star Age Event - Champion Photon Man` - Zetnus; sld 10
  - `184635_Star Age Event - Water Replacement` - Zetnus; dds 5, json 1
- **Slava7263**
  - `182852_[Star Age] Dark Water_modified` - Slava7263; dds 8, json 1

### `2023_09_Return_of_Rome`

- **official**
  - `167325_[Return of Rome] AOE1 Clubman` - AoE Official; sld 10, dds 1
  - `167326_[Return of Rome] Stealth Archer` - AoE Official; sld 2
  - `167327_[Return of Rome] Lightning Conversion` - AoE Official; json 4, dds 1
- **zetnus**
  - `205853_Return of Rome Event - Main Menu` - Zetnus; dds 2, jpg 1, png 1
  - `205854_Return of Rome Event - AOE1 Clubman` - Zetnus; sld 10, dds 1
  - `205856_Return of Rome Event - Stealth Archer` - Zetnus; sld 2
  - `205857_Return of Rome Event - Lightning Conversion` - Zetnus; json 4, dds 1

### `2023_10_The_Mountain_Royals`

- **official**
  - `206924_[TheMountainRoyals] Main Menu` - AoE Official; dds 2, jpg 1
- **zetnus**: empty

### `2025_05_The_Three_Kingdoms`

- **official**
  - `329183_[ThreeKingdoms] Main Menu` - AoE Official; dds 2, jpg 1
- **zetnus**: empty

### `2026_02_The_Last_Chieftains`

- **official**
  - `456649_[TheLastChieftains] Main Menu` - AoE Official; dds 2, jpg 1
- **zetnus**
  - `469499_TheLastChieftains - Main Menu` - Zetnus; dds 2, jpg 1

### `2026_09_The_Viking_Sagas`

- **official**
  - `515122_[TheVikingSagas] Main Menu Music` - AoE Official; wem 1
- **zetnus**: empty
