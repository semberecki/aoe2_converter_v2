# The data: input and output side by side

Made by `mandala/scripts/data_map.py` on 2026-12-04 23:26; run it again after adding a topic, a script or a mod. Neither folder is in git.

Both folders are `<group>/<topic>`, and a topic has the same name in `input_data` and in `output`. The groups are those of the game's mod list. The inside of a topic is as its scripts made it; which built mod is installed in the game is in `output/0_mod_list/mod_map/MODS.md`.

- `input_data`: 16,299 files, 17.3 GB; 19 paths are longer than 259 characters (Windows long paths are off on this PC: Explorer and a plain walk pass them over)
- `output`: 206,347 files, 16.8 GB

## `0_mod_list` - The mod list itself

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `mod_map` | - | `progress_slides/`, 1 file beside them<br>18 files, 18 MB | `mod_map.py` | - |
| `mod_status` | 2 files, 29 KB | 1 file, 14 KB | `mod_status_groups.py` | - |

## `1_interface` - Interface: HUD, icons, cursors, tooltips

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `icon_highlighter` | `182390_Unit Icon Highlighter/`, `18443_[Guaymallen] - Unit Icon Highlighter (Controllable Animales)/`, `18446_[Guaymallen] - Unit Icon Highlighter (Monks)/`, `351796_Unit Icon Highlighter (Monks) - Updated/`<br>119 files, 29 MB | `[sempire] icon highlighter - herd animals/`, `[sempire] icon highlighter - monks and priests/`, `[sempire] icon highlighter - villagers and trade/`, `previews/`, 3 files beside them<br>81 files, 21 MB | `icon_highlighter_mods.py` | 3: [sempire] icon highlighter - herd animals; [sempire] icon highlighter - monks and priests; [sempire] icon highlighter - villagers and trade |
| `panels` | `afri/`, `ande-ref/`, `org/`<br>346 files, 69 MB | `ANDE/`, `GREEK/`, `MACEDONIAN/`, `NORD/`, `PERSIAN/`, `PURU/`, `THRACIAN/`<br>56 files, 20 MB | `panel_transparency.py` | - |
| `short_tooltips` | - | `[sempire] short tooltips v2/`<br>2 files, 1 KB | `short_tooltips_mod.py` | 1: [sempire] short tooltips v2 |
| `small_ui_mods` | `game/`, `mods/`<br>312 files, 5 MB | `[sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers/`, `[sempire] Tooltip Background faint - from 15311_Tooltip Background Remover/`, `[sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set/`, `review/`, 2 files beside them<br>84 files, 4 MB | `other_mods.py`, `other_mods_review.py` | 3: [sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers; [sempire] Tooltip Background faint - from 15311_Tooltip Background Remover; [sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set |
| `ui_mod` | `313241_Transparent Bigger Center Minimap and In Game Tech Tree UI/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k/`, `map_panels_orbit/`, `orbit_mods/`<br>2,596 files, 690 MB | `[sempire] ui 100-40 bottom - cropped -mix - 4k v2/`, `[sempire] ui 100-40 bottom - cropped -mix - 4k v3/`, `map_panels/`, 8 files beside them<br>574 files, 161 MB | `ui_mod.py` | 2: [sempire] ui 100-40 bottom - cropped -mix - 4k v2; [sempire] ui 100-40 bottom - cropped -mix - 4k v3 |

## `2_menus` - Menus and loading screen

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `loading_screen` | `15618_Zetnus No Embers/`, `2416_No Intro/`, `37430_Mr. Bean Loading Screen/`<br>10 files, 16 MB | `[sempire] Mr. Bean Loading Screen v2/`, `previews/`<br>5 files, 16 MB | `loading_screen_mod.py` | 1: [sempire] Mr. Bean Loading Screen v2 |
| `main_menus` | `1174_Otto Osteras Menu Art/`, `170214_[MinecraftLegends] Main Menu/`, `206924_[TheMountainRoyals] Main Menu/`, `21905_[UFS] Original Main Menu UI Theme (Night)/`, `456649_[TheLastChieftains] Main Menu/`<br>150 files, 125 MB | - | - | - |

## `3_terrain` - Terrain, player colours, minimap

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `grid_colours_minimap` | `game/`, `mods/`<br>359 files, 817 MB | `[sempire] 14940_GABES Vibrant Color Palette v2/`, `[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2/`, `[sempire] map 21749_Simplified Minimap Colors v2/`, `[sempire] map 21749_Simplified Minimap Colors v3/`, `previews/`, `review/`<br>100 files, 281 MB | `other2_mods.py`, `other2_mods_review.py` | 4: [sempire] 14940_GABES Vibrant Color Palette v2; [sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2; [sempire] map 21749_Simplified Minimap Colors v2; [sempire] map 21749_Simplified Minimap Colors v3 |
| `maps` | `384815_Ayn Jalut - Official Louvre Scenario - English/`, `409484_Legacy ES Maps/`<br>76 files, 35 MB | - | - | - |

## `4_units_animals` - Units and animals

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `animals` | `animals-new-icons/`, `game/`, `official_mods/`, `old_boar_icon_mod/`<br>555 files, 1.9 GB | `animal_previews/`, `chickens/`, `icons/`, `logs/`, `mod/`, `previews/`, `review/`, `stand_ins/`<br>30,067 files, 3.7 GB | `animal_mod.py`, `animal_previews.py`, `chicken_rings.py`, `golden_sheep_icons.py`, `stand_in_animals.py`, `unit_icons.py`, `villager_event_mods.py` | 4: [sempire] animal icons; [sempire] animal icons v2; [sempire] animal icons v3; [sempire] official 96732_[DressToImpress] Golden Sheep - with icon |
| `mameluke` | `ismail/`, `jarl-previkings/`, `mame/`, `mame_elite/`<br>30 files, 182 MB | `org/`, `retimed/`, `u_cam_mameluke_attackA_x2/`, `u_cam_mameluke_attackB_x2/`, `u_cam_mameluke_elite_attackA_x2/`, `u_cam_mameluke_elite_attackB_x2/`, `u_cam_mameluke_elite_idleA_x2/`, `u_cam_mameluke_elite_walkA_x2/`, `u_cam_mameluke_idleA_x2/`, and 1 more folders, 14 files beside them<br>30,810 files, 767 MB | `mameluke_heroes.py` | loose SLD files of: [sempire] jarl mameluke_range and mule cart |
| `mangonel` | `old/`, `org/`<br>3,912 files, 579 MB | `from_sld_test/`, 4 files beside them<br>71 files, 275 MB | `mangonel_range.py` | loose SLD files of: [sempire] manadala mango |
| `mule_cart` | 7 files, 47 MB | `b_foundation_mule_cart_destruction_x2/`, `b_foundation_mule_cart_rubble_x2/`, `b_misc_cart_mule_deathA_x2/`, `b_misc_cart_mule_decayA_x2/`, `b_misc_cart_mule_idleA_x2/`, `b_misc_cart_mule_walkA_x2/`, `b_misc_foundation_mule_cart_x2/`, `org/`, `previews/`, 7 files beside them<br>11,176 files, 315 MB | `mule_cart_smaller.py` | loose SLD files of: [sempire] jarl mameluke_range and mule cart |
| `official_skins` | `mods/`, 2 files beside them<br>72 files, 254 MB | `fixed/`, `review/`<br>95 files, 285 MB | `official_mods_fixed.py` | 4: [sempire] official 14787_[AoE25] Golden Bombard Cannons - fixed; [sempire] official 21735_[WomensHistory] Gbeto to Princess Yodit - fixed; [sempire] official 52155_[Carnival2022] Colorful Siege Ram - fixed; [sempire] official 52159_[Carnival2022] Festive Spearman Line - fixed |
| `priests` | `carry_2022/`, `game/`, `old_priest_mod_recovery/`<br>195 files, 989 MB | `carry_2022/`, `icons/`, `logs/`, `previews/`, `priest_sunbeam_mod/`, `relic_icons/`<br>124,698 files, 6.6 GB | `priest_sunbeam_mod.py`, `relic_icon_propositions.py`, `relic_sun_mod.py`, `unit_icons.py` | 3: [sempire] priests with relic sunbeam; [sempire] priests with relic sunbeam v2; [sempire] priests with relic sunbeam v3 |
| `units_as_heroes` | `ninja-portrait/`, `portraits/`, `units/`<br>420 files, 1.9 GB | `cav_compare/`, `conversions/`, `mods/`<br>765 files, 3.0 GB | `animation_compare.py`, `check_unit_conversions.py`, `idle_survey.py`, `read_frame_lists.py`, `unit_conversions.py`, `units_mods.py` | 3: [sempire] units as heroes; [sempire] units as heroes earlier attacks; [sempire] units as heroes resynced |
| `villager_event` | `60285_[Villager] Boxer Villagers/`, `60286_[Villager] Herdable Stew/`, `60287_[Villager] Boar Banquet/`, `[sempire] sld 94070_Villager Event - Boar Banquet/`, `[sempire] sld 94071_Villager Event - Boxer Villagers/`, `[sempire] sld 94072_Villager Event - Herdable Stew/`, `game/`<br>259 files, 389 MB | `[sempire] sld 94070_Villager Event - Boar Banquet/`, `[sempire] sld 94071_Villager Event - Boxer Villagers/`, `[sempire] sld 94072_Villager Event - Herdable Stew/`, `logs/`, `previews/`<br>104 files, 131 MB | `villager_event_mods.py` | 3: [sempire] sld 94070_Villager Event - Boar Banquet; [sempire] sld 94071_Villager Event - Boxer Villagers; [sempire] sld 94072_Villager Event - Herdable Stew |

## `5_buildings_walls` - Buildings and walls

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `building_farms` | `mill/`, `mill_other/`, `town_center/`<br>557 files, 1.3 GB | `mill/`, `mill_other/`, `town_center/`<br>125 files, 789 MB | `buildings_farms.py`, `mill_foundation.py` | loose SLD files of: [sempire] town center farms<br>loose SLD files of: [sempire] town center farms - mill |
| `foundations` | `old/`, `org/`<br>64 files, 28 MB | `b_misc_foundation_archery_range_x2/`, `b_misc_foundation_barracks_x2/`, `b_misc_foundation_blacksmith_x2/`, `b_misc_foundation_castle_x2/`, `b_misc_foundation_castle_x2_non_daut/`, `b_misc_foundation_dock_x2/`, `b_misc_foundation_donjon_x2/`, `b_misc_foundation_house_x2/`, `b_misc_foundation_krepost_x2/`, and 14 more folders, 23 files beside them<br>634 files, 89 MB | `foundation_labels.py`, `mill_foundation.py` | 1: [sempire] Building Foundation Label (with Player Colors) regenerated |
| `palisade` | `old/`, `org/`<br>16 files, 2 MB | `b_dark_wall_palisade_flag_x1/`, `b_dark_wall_palisade_flag_x2/`, `b_dark_wall_palisade_x1/`, `b_dark_wall_palisade_x2/`, `fence/`, `mod/`, `org/`, 5 files beside them<br>3,709 files, 5 MB | `palisade_wall.py` | 1: [sempire] sld 55841_Anne_HK - New Palisade Wall (with Player Color) No Flags version |
| `short_walls` | `mods/`, `org/`<br>864 files, 65 MB | `mod/`, `sld/`, `sld_height/`, 4 files beside them<br>1,048 files, 69 MB | `short_walls.py` | 2: [sempire] Short Walls (proper SLD) - from 604137_[RoomOnFire] - Short Walls; [sempire] Short Walls (proper SLD, RoomOnFire height) - from 604137_[RoomOnFire] - Short Walls |
| `town_center_dark` | `b_dark_town_center_age1_main_x2-astra/`, `b_dark_town_center_age1_main_x2-astra2/`, `b_dark_town_center_age1_main_x2-astra3/`, `b_dark_town_center_age1_main_x2-farms/`, `b_dark_town_center_age1_main_x2-kob/`, `org/`<br>35 files, 48 MB | `10_tc-dark-ranges-quarters-astra3/`, `11_tc-dark-ranges-upper-left-in-main/`, `12_tc-dark-ranges-overlap/`, `13_tc-dark-ranges-overlap-at-joins/`, `14_tc-dark-ranges-bottom-overlap/`, `15_tc-dark-ranges-all-that-fits/`, `1_tc-dark/`, `2_tc-dark-ranges/`, `3_tc-dark-ranges-15/`, and 6 more folders, 1 file beside them<br>407 files, 32 MB | `town_center_farms.py`, `town_center_ranges.py`, `town_center_ring_halves.py` | loose SLD files of: [sempire] town center farms |

## `6_trees_plants_fish` - Trees, plants, berries, fish

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `berries` | - | `n_forage_bush_33_x2/`, `n_forage_bush_66_x2/`, `n_forage_bush_x2/`, `n_forage_fruit_33_x2/`, `n_forage_fruit_66_x2/`, `n_forage_fruit_x2/`, `n_forage_papaya_33_x2/`, `n_forage_papaya_66_x2/`, `n_forage_papaya_x2/`, and 5 more folders, 12 files beside them<br>255 files, 5 MB | `berry_shadows.py` | loose SLD files of: [sempire] berries dark 50 210 |
| `fish_border` | `old/`, `org/`<br>82 files, 52 MB | `logs/`, `mod/`, `moved/`, 23 files beside them<br>50 files, 45 MB | `fish_border.py` | 1: [sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - Bold Fish Border |
| `no_more_plants` | - | `[sempire] No more plants v2 - from 2553_No more plants/`<br>54 files, 221 KB | `no_more_plants.py` | 1: [sempire] No more plants v2 - from 2553_No more plants |
| `old_visual_mods` | `14493_DauT Castle/`, `20572_Clickable Felled Trees/`, `211153_Anne_HK - New Dock for Fish Boom/`, `22781_Anne_HK - Selected Small Trees with Grid Shadow/`, `2553_No more plants/`, `2638_No Stumps/`, `72359_Anne_HK - Bold Fish Border/`<br>295 files, 133 MB | 16 files, 17 MB | `fish_border.py`, `no_more_plants.py`, `old_mods_review.py`, `small_trees.py` | - |
| `small_trees` | `old/`, `org/`<br>224 files, 66 MB | `logs/`, `mod/`, 112 files beside them<br>225 files, 39 MB | `small_trees.py` | 1: [sempire] Small Trees (proper SLD) - from 22781_Anne_HK - Selected Small Trees with Grid Shadow |

## `7_effects` - Projectiles and effects

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `laser_arrows` | `game/`, `zetnus_mods/`<br>64 files, 9 MB | `[sempire] Laser Beam Arrows v2/`, `[sempire] Laser Beam Arrows v3/`, `[sempire] Laser Beam Arrows v3 official spear/`, `review/`, 3 files beside them<br>123 files, 24 MB | `laser_arrows_v2.py`, `laser_arrows_v3.py`, `official_mods_review.py` | 3: [sempire] Laser Beam Arrows v2; [sempire] Laser Beam Arrows v3; [sempire] Laser Beam Arrows v3 official spear |
| `particle_mods` | `old_mods/`, `relic_sun/`<br>40 files, 136 MB | `[sempire] official 15544_[Mayhem] Calculating Research FX v2/`, `[sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2/`, `[sempire] photon-laser v2/`, `[sempire] photon-laser v3 aligned/`, `[sempire] relic glow sun light v2/`, `[sempire] relic glow sun light v3/`, `[sempire] relic glow sun light v3 fast beam/`, `[sempire]Lightning Conversion plus fx v2/`, `relic glow v3 previews/`, 1 file beside them<br>45 files, 102 MB | `official_particle_mods.py`, `particle_mods.py`, `relic_icon_propositions.py`, `relic_sun_mod.py` | 8: [sempire] official 15544_[Mayhem] Calculating Research FX v2; [sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2; [sempire] photon-laser v2; [sempire] photon-laser v3 aligned; [sempire] relic glow sun light v2; [sempire] relic glow sun light v3; [sempire] relic glow sun light v3 fast beam; [sempire]Lightning Conversion plus fx v2 |

## `8_sounds` - Sounds

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `sound_mods` | `14329_Clear Villager Creation Sound/`, `2397_Original Sounds/`, `2548_Original Music/`, `game/`<br>828 files, 140 MB | `[sempire] 14329_Clear Villager Creation Sound v2/`, `[sempire] 2397_Original Sounds v2/`, `previews/`, 1 file beside them<br>833 files, 4 MB | `sound_mods.py` | 2: [sempire] 14329_Clear Villager Creation Sound v2; [sempire] 2397_Original Sounds v2 |

## `9_event_mods` - The official event mods, as collected

| Topic | `input_data` | `output` | Scripts | Mods built |
|---|---|---|---|---|
| `earlier_copies` | `official_mods/`, `subs-official/`<br>1,086 files, 2.2 GB | - | `laser_arrows_v3.py` | - |
| `events` | `2019_12_Winter_Celebration/`, `2020_01_Lunar_New_Year/`, `2020_02_Age_of_Empires_DE_Anniversary/`, `2020_03_Spring_Celebration/`, `2020_04_Greatest_Medieval_Technologies/`, `2020_05_Mayhem/`, `2020_07_Mongolian_Civ_Celebration/`, `2020_08_Summer_World_Tour/`, `2020_09_Teutons_Civ_Celebration/`, and 32 more folders<br>2,724 files, 5.2 GB | `A/`, `B/`, `C/`, `D/`, `E/`, 3 files beside them<br>116 files, 23 MB | `event_mods_structure.py`, `official_particle_mods.py` | - |
