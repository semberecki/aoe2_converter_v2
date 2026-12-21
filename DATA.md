# The data: what is where, and which script uses it

Made by `mandala/scripts/data_map.py` on 2026-12-21 21:06; run it again after adding a mod, a topic or a script. Neither folder is in git.

```
input/
  mods_others/     every mod by another author, as downloaded, one folder each
  mods_mine/       your own mods as they were before this project
  mods_official/   the official event mods by event (see EVENT_MODS.md)
  game/<NN>_<topic>/   the game's files and the old tool's results a topic's scripts read
  duplicates/      copies of mods that are above; no script reads them
output/<NN>_<topic>/   what the scripts wrote; the same names as in input/game
```

The number in front of a topic is the order in which the topics were developed; a new topic takes the next one. Numbers missing in `input/game` are topics without input.

- `input/mods_others`: 2,681 files, 781 MB
- `input/mods_mine`: 2,634 files, 2.6 GB
- `input/mods_official`: 2,724 files, 5.2 GB
- `input/game`: 6,919 files, 6.3 GB
- `input/duplicates`: 1,369 files, 2.6 GB
- `output`: 210,884 files, 24.3 GB

## Topics

| Topic | `input/game` | `output` | Scripts | Mods they read | Mods built |
|---|---|---|---|---|---|
| `01_mangonel` | `old/`, `org/`<br>3,912 files, 579 MB | `from_sld_test/`, 5 files beside them<br>72 files, 286 MB | `mangonel_range.py` | - | loose SLD files of: [sempire] manadala mango |
| `02_town_center_dark` | `b_dark_town_center_age1_main_x2-astra/`, `b_dark_town_center_age1_main_x2-astra2/`, `b_dark_town_center_age1_main_x2-astra3/`, `b_dark_town_center_age1_main_x2-farms/`, `b_dark_town_center_age1_main_x2-kob/`, `org/`<br>35 files, 48 MB | `10_tc-dark-ranges-quarters-astra3/`, `11_tc-dark-ranges-upper-left-in-main/`, `12_tc-dark-ranges-overlap/`, `13_tc-dark-ranges-overlap-at-joins/`, `14_tc-dark-ranges-bottom-overlap/`, `15_tc-dark-ranges-all-that-fits/`, `1_tc-dark/`, `2_tc-dark-ranges/`, and 7 more folders, 1 file beside them<br>407 files, 32 MB | `town_center_farms.py`, `town_center_ranges.py`, `town_center_ring_halves.py` | - | loose SLD files of: [sempire] town center farms |
| `03_building_farms` | `mill/`, `mill_other/`, `town_center/`<br>557 files, 1.3 GB | `mill/`, `mill_other/`, `town_center/`<br>125 files, 755 MB | `buildings_farms.py`, `mill_foundation.py` | - | loose SLD files of: [sempire] town center farms<br>loose SLD files of: [sempire] town center farms - mill |
| `04_priests` | `carry_2022/`, 127 files beside them<br>130 files, 586 MB | `carry_2022/`, `icons/`, `logs/`, `previews/`, `priest_sunbeam_mod/`, `relic_icons/`<br>124,730 files, 7.1 GB | `priest_sunbeam_mod.py`, `relic_icon_propositions.py`, `relic_sun_mod.py`, `unit_icons.py` | [sempire] relic glow sun light | 3: [sempire] priests with relic sunbeam; [sempire] priests with relic sunbeam v2; [sempire] priests with relic sunbeam v3 |
| `05_animals` | `animals-new-icons/`, 470 files beside them<br>480 files, 1.1 GB | `animal_previews/`, `chickens/`, `icons/`, `logs/`, `mod/`, `previews/`, `review/`, `stand_ins/`<br>31,327 files, 8.2 GB | `animal_mod.py`, `animal_previews.py`, `chicken_rings.py`, `golden_sheep_icons.py`, `stand_in_animals.py`, `unit_icons.py`, `villager_event_mods.py` | 126035_[FrostyFriends] Reindeers (official); 96732_[DressToImpress] Golden Sheep (official) | 9: [sempire] animal icons; [sempire] animal icons v2; [sempire] animal icons v3; [sempire] animal icons v4; [sempire] animal icons v5; [sempire] animal icons v6; [sempire] animal icons v7; [sempire] animal icons v8; [sempire] official 96732_[DressToImpress] Golden Sheep - with icon |
| `06_mameluke` | `ismail/`, `jarl-previkings/`, `mame/`, `mame_elite/`<br>30 files, 182 MB | `org/`, `retimed/`, `u_cam_mameluke_attackA_x2/`, `u_cam_mameluke_attackB_x2/`, `u_cam_mameluke_elite_attackA_x2/`, `u_cam_mameluke_elite_attackB_x2/`, `u_cam_mameluke_elite_idleA_x2/`, `u_cam_mameluke_elite_walkA_x2/`, and 2 more folders, 14 files beside them<br>30,810 files, 767 MB | `elite_mameluke_savar.py`, `elite_on_savar.py`, `ismail_on_savar.py`, `ismail_savar.py`, `mameluke_heroes.py`, `white_mameluke.py` | - | loose SLD files of: [sempire] jarl mameluke_range and mule cart |
| `07_panels` | `afri/`, `ande-ref/`, `org/`<br>346 files, 69 MB | `ANDE/`, `GREEK/`, `MACEDONIAN/`, `NORD/`, `PERSIAN/`, `PURU/`, `THRACIAN/`<br>56 files, 20 MB | `panel_transparency.py` | - | - |
| `08_mule_cart` | 7 files, 47 MB | `b_foundation_mule_cart_destruction_x2/`, `b_foundation_mule_cart_rubble_x2/`, `b_misc_cart_mule_deathA_x2/`, `b_misc_cart_mule_decayA_x2/`, `b_misc_cart_mule_idleA_x2/`, `b_misc_cart_mule_walkA_x2/`, `b_misc_foundation_mule_cart_x2/`, `org/`, and 1 more folders, 7 files beside them<br>11,176 files, 315 MB | `mule_cart_smaller.py` | - | loose SLD files of: [sempire] jarl mameluke_range and mule cart |
| `09_berries` | - | `n_forage_bush_33_x2/`, `n_forage_bush_66_x2/`, `n_forage_bush_x2/`, `n_forage_fruit_33_x2/`, `n_forage_fruit_66_x2/`, `n_forage_fruit_x2/`, `n_forage_papaya_33_x2/`, `n_forage_papaya_66_x2/`, and 6 more folders, 12 files beside them<br>255 files, 5 MB | `berry_shadows.py` | - | loose SLD files of: [sempire] berries dark 50 210 |
| `10_units_as_heroes` | `ninja-portrait/`, `portraits/`, `units/`<br>420 files, 1.9 GB | `cav_compare/`, `conversions/`, `mods/`<br>903 files, 3.7 GB | `animation_compare.py`, `check_unit_conversions.py`, `idle_survey.py`, `read_frame_lists.py`, `unit_conversions.py`, `units_mods.py` | - | 3: [sempire] units as heroes; [sempire] units as heroes earlier attacks; [sempire] units as heroes resynced |
| `11_foundations` | `old/`, `org/`<br>64 files, 28 MB | `b_misc_foundation_archery_range_x2/`, `b_misc_foundation_barracks_x2/`, `b_misc_foundation_blacksmith_x2/`, `b_misc_foundation_castle_x2/`, `b_misc_foundation_castle_x2_non_daut/`, `b_misc_foundation_dock_x2/`, `b_misc_foundation_donjon_x2/`, `b_misc_foundation_house_x2/`, and 15 more folders, 23 files beside them<br>655 files, 98 MB | `foundation_labels.py`, `mill_foundation.py` | - | 1: [sempire] Building Foundation Label (with Player Colors) regenerated |
| `12_palisade` | `old/`, `org/`<br>16 files, 2 MB | `b_dark_wall_palisade_flag_x1/`, `b_dark_wall_palisade_flag_x2/`, `b_dark_wall_palisade_x1/`, `b_dark_wall_palisade_x2/`, `fence/`, `mod/`, `org/`, 5 files beside them<br>3,709 files, 5 MB | `palisade_wall.py` | - | 1: [sempire] sld 55841_Anne_HK - New Palisade Wall (with Player Color) No Flags version |
| `13_particle_mods` | `relic_sun/`<br>3 files, 1 MB | `[sempire] official 15544_[Mayhem] Calculating Research FX v2/`, `[sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2/`, `[sempire] photon-laser v2/`, `[sempire] photon-laser v3 aligned/`, `[sempire] relic glow sun light v2/`, `[sempire] relic glow sun light v3/`, `[sempire] relic glow sun light v3 fast beam/`, `[sempire]Lightning Conversion plus fx v2/`, and 1 more folders, 1 file beside them<br>45 files, 102 MB | `official_particle_mods.py`, `particle_mods.py`, `relic_sun_mod.py` | [sempire] photon-laser; [sempire] relic glow sun light; [sempire]Lightning Conversion plus fx; 15544_[Mayhem] Calculating Research FX (official); 19319_[Anniversary2020] Research Complete Confetti FX (official) | 8: [sempire] official 15544_[Mayhem] Calculating Research FX v2; [sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2; [sempire] photon-laser v2; [sempire] photon-laser v3 aligned; [sempire] relic glow sun light v2; [sempire] relic glow sun light v3; [sempire] relic glow sun light v3 fast beam; [sempire]Lightning Conversion plus fx v2 |
| `14_short_walls` | `org/`<br>260 files, 23 MB | `mod/`, `sld/`, `sld_height/`, 4 files beside them<br>1,048 files, 69 MB | `short_walls.py` | 604137_[RoomOnFire] - Short Walls | 2: [sempire] Short Walls (proper SLD) - from 604137_[RoomOnFire] - Short Walls; [sempire] Short Walls (proper SLD, RoomOnFire height) - from 604137_[RoomOnFire] - Short Walls |
| `15_icon_highlighter` | - | `[sempire] icon highlighter - herd animals/`, `[sempire] icon highlighter - monks and priests/`, `[sempire] icon highlighter - villagers and trade/`, `previews/`, 3 files beside them<br>81 files, 21 MB | `icon_highlighter_mods.py` | 182390_Unit Icon Highlighter; 351796_Unit Icon Highlighter (Monks) - Updated | 3: [sempire] icon highlighter - herd animals; [sempire] icon highlighter - monks and priests; [sempire] icon highlighter - villagers and trade |
| `16_ui_mod` | `map_panels_orbit/`<br>17 files, 8 MB | `[sempire] ui 100-40 bottom - cropped -mix - 4k v2/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.11 (1.67x the game)/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game)/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - no score box/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - score box at 10/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - score box at 20/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - score box at 25/`, and 7 more folders, 10 files beside them<br>3,447 files, 863 MB | `ui_mod.py`, `ui_mod_minimap.py` | [sempire] ui 100-40 bottom - cropped -mix - 4k | 13: [sempire] ui 100-40 bottom - cropped -mix - 4k v2; [sempire] ui 100-40 bottom - cropped -mix - 4k v3; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.11 (1.67x the game); [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game); [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - no score box; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - score box at 10; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - score box at 20; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - score box at 25; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.17 (1.75x the game) - score box at 50; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.25; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.33 (2x the game); [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.43 up to the scores; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 - minimap x1.5 |
| `17_villager_event` | 101 files, 165 MB | `[sempire] sld 94070_Villager Event - Boar Banquet/`, `[sempire] sld 94071_Villager Event - Boxer Villagers/`, `[sempire] sld 94072_Villager Event - Herdable Stew/`, `logs/`, `previews/`<br>120 files, 179 MB | `villager_event_mods.py` | [sempire] sld 94070_Villager Event - Boar Banquet; [sempire] sld 94071_Villager Event - Boxer Villagers; [sempire] sld 94072_Villager Event - Herdable Stew; 60285_[Villager] Boxer Villagers (official); 60286_[Villager] Herdable Stew (official); 60287_[Villager] Boar Banquet (official); 96732_[DressToImpress] Golden Sheep (official) | 3: [sempire] sld 94070_Villager Event - Boar Banquet; [sempire] sld 94071_Villager Event - Boxer Villagers; [sempire] sld 94072_Villager Event - Herdable Stew |
| `18_old_visual_mods` | - | 16 files, 17 MB | `old_mods_review.py` | 14493_DauT Castle; 20572_Clickable Felled Trees; 211153_Anne_HK - New Dock for Fish Boom; 22781_Anne_HK - Selected Small Trees with Grid Shadow; 2553_No more plants; 2638_No Stumps; 72359_Anne_HK - Bold Fish Border | - |
| `19_laser_arrows` | 38 files, 5 MB | `[sempire] Laser Beam Arrows v2/`, `[sempire] Laser Beam Arrows v3/`, `[sempire] Laser Beam Arrows v3 official spear/`, `[sempire] Laser Beam Arrows v4/`, `review/`, `scimitar_preview/`, 4 files beside them<br>166 files, 32 MB | `laser_arrows_v2.py`, `laser_arrows_v3.py`, `laser_scimitar.py`, `official_mods_review.py` | 21037_[Feb2021] Laser Beam Arrows (official); 21548_Feb2021 - Laser Beam Arrows (official); 27921_Apr2021 - Age 1 DE Military Unit Creation SFX (official); 27925_Apr2021 - Age 3 DE Shipment Available Age Up SFX (official) | 4: [sempire] Laser Beam Arrows v2; [sempire] Laser Beam Arrows v3; [sempire] Laser Beam Arrows v3 official spear; [sempire] Laser Beam Arrows v4 |
| `20_small_ui_mods` | `resources/`, `widgetui/`<br>150 files, 2 MB | `[sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers/`, `[sempire] Tooltip Background faint - from 15311_Tooltip Background Remover/`, `[sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set/`, `review/`, 2 files beside them<br>84 files, 4 MB | `other_mods.py`, `other_mods_review.py` | 15311_Tooltip Background Remover; 17159_[KoBHV] Knock Out Area Attack Cursor; 17305_[KoBHV] Mouse Cursor Set; 3259_Better Civ Emblems; 3526_Improved Control Group Numbers | 3: [sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers; [sempire] Tooltip Background faint - from 15311_Tooltip Background Remover; [sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set |
| `21_loading_screen` | - | `[sempire] Mr. Bean Loading Screen v2/`, `previews/`<br>5 files, 16 MB | `loading_screen_mod.py` | 37430_Mr. Bean Loading Screen | 1: [sempire] Mr. Bean Loading Screen v2 |
| `22_fish_border` | `old/`, `org/`<br>82 files, 52 MB | `logs/`, `mod/`, `moved/`, 23 files beside them<br>50 files, 45 MB | `fish_border.py` | 72359_Anne_HK - Bold Fish Border | 1: [sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - Bold Fish Border |
| `23_small_trees` | `old/`, `org/`<br>224 files, 66 MB | `logs/`, `mod/`, 112 files beside them<br>225 files, 39 MB | `small_trees.py` | 22781_Anne_HK - Selected Small Trees with Grid Shadow | 1: [sempire] Small Trees (proper SLD) - from 22781_Anne_HK - Selected Small Trees with Grid Shadow |
| `24_sound_mods` | 2 files, 12 MB | `[sempire] 14329_Clear Villager Creation Sound v2/`, `[sempire] 2397_Original Sounds v2/`, `previews/`, `removed_sheep_sounds/`, 1 file beside them<br>833 files, 4 MB | `sound_mods.py` | 14329_Clear Villager Creation Sound; 2397_Original Sounds | 2: [sempire] 14329_Clear Villager Creation Sound v2; [sempire] 2397_Original Sounds v2 |
| `25_no_more_plants` | - | `[sempire] No more plants v2 - from 2553_No more plants/`<br>54 files, 221 KB | `no_more_plants.py` | 2553_No more plants | 1: [sempire] No more plants v2 - from 2553_No more plants |
| `26_official_skins` | 2 files, 8 KB | `fixed/`, `review/`<br>95 files, 285 MB | `official_mods_fixed.py` | 14787_[AoE25] Golden Bombard Cannons (official); 21735_[WomensHistory] Gbeto to Princess Yodit (official); 52155_[Carnival2022] Colorful Siege Ram (official); 52159_[Carnival2022] Festive Spearman Line (official) | 4: [sempire] official 14787_[AoE25] Golden Bombard Cannons - fixed; [sempire] official 21735_[WomensHistory] Gbeto to Princess Yodit - fixed; [sempire] official 52155_[Carnival2022] Colorful Siege Ram - fixed; [sempire] official 52159_[Carnival2022] Festive Spearman Line - fixed |
| `27_grid_colours_minimap` | `resources/`, `widgetui/`<br>33 files, 79 MB | `[sempire] 14940_GABES Vibrant Color Palette v2/`, `[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2/`, `[sempire] map 21749_Simplified Minimap Colors v10/`, `[sempire] map 21749_Simplified Minimap Colors v2/`, `[sempire] map 21749_Simplified Minimap Colors v3/`, `[sempire] map 21749_Simplified Minimap Colors v4/`, `[sempire] map 21749_Simplified Minimap Colors v5/`, `[sempire] map 21749_Simplified Minimap Colors v6/`, and 5 more folders<br>138 files, 284 MB | `other2_mods.py`, `other2_mods_review.py` | 17205_0xDB Ten Five One Grid; 17248_0xDB Ten Five One Grid - Dark Snow And Ice (addonpatch); [sempire] 14940_GABES Vibrant Color Palette; [sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia; [sempire] map 21749_Simplified Minimap Colors | 11: [sempire] 14940_GABES Vibrant Color Palette v2; [sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2; [sempire] map 21749_Simplified Minimap Colors v10; [sempire] map 21749_Simplified Minimap Colors v2; [sempire] map 21749_Simplified Minimap Colors v3; [sempire] map 21749_Simplified Minimap Colors v4; [sempire] map 21749_Simplified Minimap Colors v5; [sempire] map 21749_Simplified Minimap Colors v6; [sempire] map 21749_Simplified Minimap Colors v7; [sempire] map 21749_Simplified Minimap Colors v8; [sempire] map 21749_Simplified Minimap Colors v9 |
| `28_short_tooltips` | - | `[sempire] short tooltips v2/`<br>2 files, 1 KB | `short_tooltips_mod.py` | - | 1: [sempire] short tooltips v2 |
| `29_mod_status` | 2 files, 29 KB | 7 files, 104 KB | `mod_status_groups.py` | - | - |
| `30_mod_map` | - | `progress_slides/`, 1 file beside them<br>18 files, 18 MB | `mod_map.py` | - | - |
| `31_event_mods` | - | `A/`, `B/`, `C/`, `D/`, `E/`, 3 files beside them<br>116 files, 23 MB | - | - | - |
| `32_white_mameluke` | 5 files, 25 MB | `[sempire] White Armor Mameluke/`, `[sempire] White Cuirass Savar Mameluke/`, 1 file beside them<br>17 files, 160 MB | `elite_mameluke_savar.py`, `ismail_on_savar.py`, `ismail_savar.py`, `white_mameluke.py` | - | 2: [sempire] White Armor Mameluke; [sempire] White Cuirass Savar Mameluke |
| `33_ismail_on_savar` | 1 file, 22 KB | `[sempire] Ismail on Savar Horse as Elite Mameluke/`, `[sempire] Ismail on Savar horse Elite Mameluke/`, `[sempire] Ismail on Savar horse Mameluke v2/`, `[sempire] Shah Ismail as Mameluke/`, `elite_rider/`, `hero/`, `rider_swap/`, 7 files beside them<br>82 files, 752 MB | `elite_mameluke_savar.py`, `elite_on_savar.py`, `ismail_on_savar.py`, `ismail_savar.py` | - | 7: [sempire] Elite Mameluke rider on Savar horse; [sempire] Elite Mameluke rider on Savar horse as Mameluke; [sempire] Ismail on Savar Horse; [sempire] Ismail on Savar Horse as Elite Mameluke; [sempire] Ismail on Savar horse Elite Mameluke; [sempire] Ismail on Savar horse Mameluke v2; [sempire] Shah Ismail as Mameluke |
| `34_elite_mameluke_savar` | 2 files, 17 KB | `[sempire] Elite Mameluke on Savar Horse/`, 3 files beside them<br>10 files, 74 MB | `elite_mameluke_savar.py` | - | 1: [sempire] Elite Mameluke on Savar Horse |

## `input/mods_others` - 35 mods by other authors, as downloaded

| Mod | Author | Size | Scripts that name it | Their topics in `output` |
|---|---|---|---|---|
| `1174_Otto Osteras Menu Art` | NkoDragas | 3 files, 11 MB | - | - |
| `1238_Green Arabia` | Chrazini x | 3 files, 623 KB | - | - |
| `14329_Clear Villager Creation Sound` | ShadowLike66 | 3 files, 254 KB | `sound_mods.py` | `24_sound_mods` |
| `14493_DauT Castle` | pi31415etc | 4 files, 2 MB | `old_mods_review.py` | `18_old_visual_mods` |
| `15311_Tooltip Background Remover` | ByTheHoser | 11 files, 237 KB | `other_mods_review.py` | `20_small_ui_mods` |
| `15618_Zetnus No Embers` | Zetnus | 3 files, 115 KB | - | - |
| `17159_[KoBHV] Knock Out Area Attack Cursor` | Addy607623 | 4 files, 258 KB | `other_mods_review.py` | `20_small_ui_mods` |
| `17205_0xDB Ten Five One Grid` | OxDBAOE2 | 62 files, 218 MB | `other2_mods.py` | `27_grid_colours_minimap` |
| `17248_0xDB Ten Five One Grid - Dark Snow And Ice (addonpatch)` | OxDBAOE2 | 12 files, 23 MB | `other2_mods.py` | `27_grid_colours_minimap` |
| `17305_[KoBHV] Mouse Cursor Set` | Addy607623 | 62 files, 536 KB | `other_mods_review.py` | `20_small_ui_mods` |
| `182390_Unit Icon Highlighter` | Pasatho | 79 files, 20 MB | `icon_highlighter_mods.py` | `15_icon_highlighter` |
| `18443_[Guaymallen] - Unit Icon Highlighter (Controllable Animales)` | Guaymallen2276 | 10 files, 2 MB | - | - |
| `18446_[Guaymallen] - Unit Icon Highlighter (Monks)` | Guaymallen2276 | 10 files, 2 MB | - | - |
| `20572_Clickable Felled Trees` | TWest6709 | 4 files, 85 KB | `old_mods_review.py` | `18_old_visual_mods` |
| `206298_Mini TC Orbit By LNT` | Phương Hàn | 11 files, 4 MB | - | - |
| `211153_Anne_HK - New Dock for Fish Boom` | Anne HK | 76 files, 61 MB | `old_mods_review.py` | `18_old_visual_mods` |
| `21905_[UFS] Original Main Menu UI Theme (Night)` | UnluckyForSome9 | 133 files, 62 MB | - | - |
| `22781_Anne_HK - Selected Small Trees with Grid Shadow` | Anne HK | 112 files, 24 MB | `old_mods_review.py`, `small_trees.py` | `18_old_visual_mods`, `23_small_trees` |
| `2397_Original Sounds` | Unpublished | 776 files, 4 MB | `sound_mods.py` | `24_sound_mods` |
| `2416_No Intro` | MrMycelium2816 | 3 files, 94 KB | - | - |
| `2548_Original Music` | Unpublished | 47 files, 124 MB | - | - |
| `2553_No more plants` | Sogomn | 48 files, 71 KB | `no_more_plants.py`, `old_mods_review.py` | `18_old_visual_mods`, `25_no_more_plants` |
| `2638_No Stumps` | O4py | 9 files, 242 KB | `old_mods_review.py` | `18_old_visual_mods` |
| `313241_Transparent Bigger Center Minimap and In Game Tech Tree UI` | jaimeerp | 337 files, 69 MB | - | - |
| `3259_Better Civ Emblems` | Xyrr6134 | 81 files, 1 MB | `other_mods_review.py` | `20_small_ui_mods` |
| `351796_Unit Icon Highlighter (Monks) - Updated` | HeavenlyChorus | 20 files, 5 MB | `icon_highlighter_mods.py` | `15_icon_highlighter` |
| `3526_Improved Control Group Numbers` | HeavenlyChorus | 4 files, 214 KB | `other_mods_review.py` | `20_small_ui_mods` |
| `37430_Mr. Bean Loading Screen` | MahoganyBird252 | 4 files, 15 MB | `loading_screen_mod.py` | `21_loading_screen` |
| `384815_Ayn Jalut - Official Louvre Scenario - English` | AoE Official | 44 files, 31 MB | - | - |
| `409484_Legacy ES Maps` | AoE Official | 32 files, 4 MB | - | - |
| `550811_[Likurg] Short Walls Civ Style` | sosi jopy | 342 files, 21 MB | - | - |
| `561971_Red Phosphorus UI ModPack` | Lenin92 | 17 files, 5 MB | - | - |
| `604137_[RoomOnFire] - Short Walls` | RoomOnFire | 262 files, 20 MB | `short_walls.py` | `14_short_walls` |
| `72359_Anne_HK - Bold Fish Border` | Anne HK | 42 files, 46 MB | `fish_border.py`, `old_mods_review.py` | `18_old_visual_mods`, `22_fish_border` |
| `95931_TC Orbit Green` | IncuboXXII | 11 files, 4 MB | - | - |

## `input/mods_mine` - 12 mods your own, as they were before this project

| Mod | Author | Size | Scripts that name it | Their topics in `output` |
|---|---|---|---|---|
| `[sempire] 14940_GABES Vibrant Color Palette` | Gabrielino77 | 14 files, 256 KB | `other2_mods.py`, `other2_mods_review.py` | `27_grid_colours_minimap` |
| `[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia` | OxDBAOE2 | 139 files, 495 MB | `other2_mods.py`, `other2_mods_review.py` | `27_grid_colours_minimap` |
| `[sempire] boar icon` | Unpublished | 49 files, 734 MB | - | - |
| `[sempire] map 21749_Simplified Minimap Colors` | Unpublished | 15 files, 115 KB | `other2_mods.py`, `other2_mods_review.py` | `27_grid_colours_minimap` |
| `[sempire] photon-laser` | Unpublished | 6 files, 1 KB | `particle_mods.py` | `13_particle_mods` |
| `[sempire] priest with cart (recovered)` | Unpublished | 65 files, 404 MB | - | - |
| `[sempire] relic glow sun light` | Unpublished | 4 files, 17 MB | `particle_mods.py`, `relic_icon_propositions.py` | `04_priests`, `13_particle_mods` |
| `[sempire] sld 94070_Villager Event - Boar Banquet` | Zetnus | 12 files, 17 MB | `villager_event_mods.py` | `17_villager_event` |
| `[sempire] sld 94071_Villager Event - Boxer Villagers` | Zetnus | 10 files, 18 MB | `villager_event_mods.py` | `17_villager_event` |
| `[sempire] sld 94072_Villager Event - Herdable Stew` | Zetnus | 90 files, 163 MB | `villager_event_mods.py` | `17_villager_event` |
| `[sempire] ui 100-40 bottom - cropped -mix - 4k` | Unpublished | 2,203 files, 601 MB | `ui_mod.py` | `16_ui_mod` |
| `[sempire]Lightning Conversion plus fx` | AoE Official | 27 files, 118 MB | `particle_mods.py` | `13_particle_mods` |

## `input/mods_official` - the official event mods, 41 events

Laid out by event, as `EVENT_MODS.md` describes. The ones scripts read:

- `2020_04_Greatest_Medieval_Technologies/official/14787_[AoE25] Golden Bombard Cannons` - `official_mods_fixed.py`
- `2020_05_Mayhem/official/15544_[Mayhem] Calculating Research FX` - `official_particle_mods.py`
- `2020_11_Anniversary_Event/official/19319_[Anniversary2020] Research Complete Confetti FX` - `official_particle_mods.py`
- `2021_02_Feb2021_Comp-Stomp-Extravaganza/official/21037_[Feb2021] Laser Beam Arrows` - `laser_arrows_v3.py`
- `2021_02_Feb2021_Comp-Stomp-Extravaganza/zetnus/21548_Feb2021 - Laser Beam Arrows` - `laser_arrows_v2.py`, `laser_arrows_v3.py`, `official_mods_review.py`
- `2021_03_Mar2021_Women_of_History/official/21735_[WomensHistory] Gbeto to Princess Yodit` - `official_mods_fixed.py`
- `2021_05_Apr2021_Celebrating_the_Ages/zetnus/27921_Apr2021 - Age 1 DE Military Unit Creation SFX` - `official_mods_review.py`
- `2021_05_Apr2021_Celebrating_the_Ages/zetnus/27925_Apr2021 - Age 3 DE Shipment Available Age Up SFX` - `official_mods_review.py`
- `2022_02_Venetian_Ball/official/52155_[Carnival2022] Colorful Siege Ram` - `official_mods_fixed.py`
- `2022_02_Venetian_Ball/official/52159_[Carnival2022] Festive Spearman Line` - `official_mods_fixed.py`
- `2022_05_Villager_Vacation/official/60285_[Villager] Boxer Villagers` - `villager_event_mods.py`
- `2022_05_Villager_Vacation/official/60286_[Villager] Herdable Stew` - `villager_event_mods.py`
- `2022_05_Villager_Vacation/official/60287_[Villager] Boar Banquet` - `villager_event_mods.py`
- `2022_08_Dress_to_Impress/official/96732_[DressToImpress] Golden Sheep` - `animal_mod.py`, `golden_sheep_icons.py`, `villager_event_mods.py`
- `2022_12_Frosty_Friends_from_the_North/official/126035_[FrostyFriends] Reindeers` - `animal_mod.py`, `stand_in_animals.py`

## `input/duplicates` - copies of mods that are above

The same as a mod in one of the folders above, file for file or all but the game's `CacheStatus` in `info.json`. No script reads them.

- `animals/` - 26 files, 27 MB
- `earlier_copies/` - 1,086 files, 2.2 GB
- `grid_colours_minimap/` - 81 files, 1 MB
- `laser_arrows/` - 30 files, 5 MB
- `main_menus/` - 14 files, 52 MB
- `official_skins/` - 70 files, 254 MB
- `villager_event/` - 62 files, 85 MB
