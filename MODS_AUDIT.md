# The [sempire] mods: audit and changelog

Written 2026-12-03 for the user and for any agent asked to review or continue
this work. It covers every mod built in this project (`new_mandala`), the
library and the sibling `smx-converter` they are built with, and the state of
the game's mods folder on 2026-12-03.

- **For a reviewing agent:** the claims below say how they were checked.
  The automated part can be rerun (see "How this was checked"); the rest
  points to files and lines. Mark anything you find out of date, but do not
  write into the game's mods folder, `mods\mod-status.json` or the game
  install unless the user says so in plain words (see the rules at the end).
- **Paths:** `output/` and `input_data/` are `new_mandala\output` and
  `new_mandala\input_data` (both git-ignored, this PC only). Scripts are
  `new_mandala\mandala\scripts\*.py`. The game's mods folder is
  `C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods`; a mod
  lives in `mods\local\<folder>`; "priority" is its place in
  `mods\mod-status.json` (1 wins where two mods carry the same file).
- **UHD:** almost every sprite mod here has high-resolution (`_x2`) files
  only. With standard graphics those units look like the game's own.

---

## 0. Status of this document (2026-12-03, written in a hurry: tokens running out)

- Done: the automated check (sections 1-3), changelogs for every mod
  (section 4), and the findings of all six reviewers (particles/sounds/tools,
  units/official/events, core library and converter, interface, buildings,
  icons and rings), each under its mod as "Review".
- Re-checked by me on the files: the janissary timing, the mill damage
  masks, the missing Puru Castle Age town center and the stale Short Walls
  input path (all confirmed). Findings marked "(... reviewer)" without that
  are the reviewers' own, with the file:line they give; verify before acting.
- Summary table below was written before the reviewers' findings; the most
  important of those: mill damage masks (6), janissary/paladin/hussar attack
  timing (4.3), Greek panels on Macedonians/Thracians (4.1), Puru Castle Age
  town center without farms (4.4), do not rerun `short_walls.py` or
  `official_mods_fixed.py collect` before fixing their paths (4.3, 4.4),
  minimap palette 129/242 (4.2), the v3 rim covering the cart monk's crook
  (4.3).

## 1. Summary

**Overall: the installed set is consistent and nothing is broken in the sprite
files.** What was verified on 2026-12-03:

- Every installed `[sempire]` mod that is built here is **the same as its
  build, file for file** (SHA-1; 39 mods). The only differences are two
  `info.json` files that the game itself has broken (finding 1).
- Every SLD of every `[sempire]` mod reads to its last byte; **no frame
  count differs from the game's own file** by more than the usual extra
  trailing frame; **no frame is wider than 4096 px** (the width above which
  the game drops a sprite's shadow).
- Where a mod keeps the game's own picture and draws on it (icons, rings,
  farms, signs, walls), the picture's 4x4 blocks are untouched: every anchor
  moved by a multiple of 4 px. All files where the blocks were cut anew are
  explained: sprites drawn smaller or larger on purpose (trees, berries, mule
  cart, war chariot spear, the unlurable hunt), pictures taken from another
  file (official event mods, hero graphics, golden sheep, reindeer, the
  custom town center), or moved on purpose (the perch's ring layout).
- The game's data files have not changed since 2026-11-27, before the first
  build of this project (2026-11-29): **every mod was built on the game data
  that is installed now.** Only the game program (`AoE2DE_s.exe`) is dated
  2026-12-02 21:38; it is the same file (MD5 `affb19f0...`) that was studied
  on 2026-12-02.

**Findings to act on**, most important first (details in the sections named):

| # | Finding | Severity | Where |
|---|---|---|---|
| 1 | The game rewrites each mod's `info.json`; where our text holds a `"` it either cuts the description there (9 mods) or, for the two newest, writes invalid JSON (`[sempire] animal icons v2`, `[sempire] priests with relic sunbeam v3`). What the game does with an unreadable `info.json` at the next start is not known. Fix: no ASCII double quotes in any `info.json` text (use ‘ ’ or “ ”), then copy the two files again. | RISK | 3.1 |
| 2 | Four old v1 mods are still switched on and add nothing: every file of theirs that the game reads is overridden by its v2 (Grid, GABES, Minimap v1; the subscribed Clear Villager Creation Sound). | tidy | 3.2 |
| 3 | `mod-status.json` has three entries for folders that no longer exist (28 priests with relic sunbeam, 34 animal icons, 68 priests with relic sunbeam v2); at its last start the game wrote a stray `mods\subscribed\info.json` for one of them. The mods folder also holds a loose 766 MB copy `mods\[sempire] units as heroes` the game never reads, a `grep.exe.stackdump` from a crashed command (2026-12-03 10:19) and nine copies of `mod-status.json`. | tidy | 3.2 |
| 4 | Most mods have not been confirmed in the game since their last change (list in 3.3); that, not the files, is the main open question. | open | 3.3 |
| 5 | Builds depend on data that exists only on this PC and is not in git: `input_data/` (10 GB), `dds/` (364 MB, untracked, read by `priest_sunbeam_mod.py`), `old_mandala_models/`. Super holds only code since 2026-12-03. There is no backup. | RISK | 6 |
| 6 | Code review findings per mod (bugs and risks in scripts) | see each mod | 4 |

---

## 2. How this was checked

1. **Automated, read-only check of the installed mods:**
   `experiments/2026-12-03_mod_audit/audit_installed.py` (runs on this PC in
   about 2 minutes; its run of 2026-12-03 is `report.txt` beside it; what it
   covers is in `experiments/README.md`). It reads `mod-status.json`, every
   mod folder, the game's graphics and data file, and imports the comparison
   of `mandala/scripts/mod_map.py` without letting it rewrite
   `output/0_mod_list/mod_map/MODS.md`.
2. **Code review by area**, read-only, six parts: icons and rings on units;
   units as heroes, official event mods and Villager Event mods; buildings,
   walls, trees, plants and fish; interface, palettes and strings; particles,
   projectiles, sounds and the mod-list tools; the core library and the
   smx-converter (with both test suites run).
3. **Sources for the changelogs:** the git history (`git log`), each mod's
   `info.json`, `mandala/README.md`, `output/0_mod_list/mod_map/MODS.md` (2026-12-02 23:31) and
   the notes kept from earlier sessions.

### What was checked and what was not

**Checked (2026-12-03):**

- Every installed `[sempire]` mod against its build in `output/`: all 39
  the same, file for file (SHA-1).
- Every SLD of those mods: read to its last byte, frame counts against the
  game's own files and the data file, frame widths (4096 px limit), anchors
  on the 4-px grid (no unexplained re-packing, so no hidden blur).
- Which mod takes which files from another (load order), switched-on mods
  that add nothing, `mod-status.json` entries without a folder, leftovers in
  the mods folder, `info.json` files.
- That the game's data has not changed since the builds.
- All build scripts, the `mandala` library and the smx-converter, read by
  six reviewers; both test suites run (63 and 217 tests, all passed).
- Coverage against today's data file: whether each mod covers every unit,
  building, animal, plant, sound or interface file it should by its own rule.

**Not checked:**

- **How the mods look and behave in the game.** Only the user can see that;
  most mods have not been confirmed in the game since their last change
  (list in 3.3).
- **A rebuild of every mod from the committed scripts**, proving they still
  make exactly the installed files. Done again only for animal icons v2 (all
  250 files) and parts of the priest mod (icons reviewer); every other mod
  was checked like this when it was built, not again now. Offered as a
  follow-up in 7.
- **Some reviewer findings.** Re-checked on the files by me: the mill damage
  masks, the janissary timing, the missing Puru Castle Age town center and
  the stale Short Walls input path. All other "Review" findings (for example
  the Greek art on Macedonians and Thracians, the minimap palette 129/242,
  the paladin and hussar timing, the rim over the cart monk's crook) are the
  reviewers' own, with the file and line they give: verify before acting.
- **Eight third-party mods in the list** were never reviewed (section 8:
  Larger Onager Projectiles, the four particle event mods, Wololo Sound for
  Monks, Age 3 DE Gunpowder Sound, and the user's own night main menu).
- The hotkey scripts and the folders beside the project (section 9).

---

## 3. The game's mods folder (2026-12-03)

### 3.1 info.json texts

The game rewrites every mod's `info.json` in one line when it registers the
mod. Our builds write proper JSON (`\"` and `\n` inside texts). The game's
rewrite does not keep the escaping:

- 9 installed mods (short tooltips v2, the four official ... fixed, Short
  Walls, Small Trees, No more plants v2, Bold Fish Border): the description
  is cut at the first `"` (cosmetic: the mod list shows half a description).
- `[sempire] animal icons v2` and `[sempire] priests with relic sunbeam v3`
  (installed last, `CacheStatus` 1): written in full with the quotes
  unescaped, so the file is not valid JSON any more (`report.txt` section 5).
  Both mods are listed and switched on; whether the game still reads their
  title and keeps them at the next start was not tested.

The fix is in the scripts (every script that writes an `info.json`; 16 builds
have a `"` in theirs): use typographic quotes or none. Then copy the two
`info.json` files again (the user copies; see the rules).

### 3.2 Mod list and leftovers

- 69 entries, 63 of them switched on. The 39 `[sempire]` mods built here are
  at 1-4, 6-8, 10, 15-23, 29-33, 35-39, 41-44, 46-49, 55, 60, 67 and 69, all
  switched on.
- Files that one switched-on mod takes from another (`report.txt` section 2),
  all as intended:
  - `[KoBHV] Knock Out Area Attack Cursor` (9, subscribed) wins 2 files over
    `[sempire] [KoBHV] Mouse Cursor Set v2` (10) - chosen.
  - `[sempire] units as heroes resynced` (19) wins 13 files over the festive
    spearman line (20): the spearman's and pikeman's UHD files. So with UHD
    graphics the spearman and pikeman are heroes and **only the halberdier
    shows the festive look**; with standard graphics all three are festive.
    Chosen in the regrouping of 2026-12-02.
  - Herdable Stew (33) wins 6 files over animal icons v2 (67): sheep and
    llama death and decay. Golden sheep and Alfred fall as themselves inside
    the stew mod (`STAND_INS`, 2026-12-02), so this is covered.
  - Four single sound mods win 21 files over Original Sounds v2 (60) - chosen.
- Switched on but adding nothing (every file the game reads is overridden by
  a v2 higher up; their other files are copies such as `uicolors — kopia3.json`
  or sit in backup folders the game never opens): 63 `14329_Clear Villager
  Creation Sound` (subscribed), 64 `[sempire] map 21749_Simplified Minimap
  Colors`, 65 `[sempire] 14940_GABES Vibrant Color Palette`, 66 `[sempire]
  17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia`. Switching them
  off changes nothing on screen (the user was asked on 2026-12-02 and has not
  decided).
- Entries without a folder: 28 `[sempire] priests with relic sunbeam`, 34
  `[sempire] animal icons`, 68 `[sempire] priests with relic sunbeam v2` (all
  off; the folders were removed when v2/v3 came in).
- Loose in `mods\` (the game reads only `local\` and `subscribed\`):
  `[sempire] units as heroes` (766 MB, an older copy of the hero mod),
  `grep.exe.stackdump` (dated 2026-12-03 10:19, left by a command that
  crashed), nine `mod-status` copies (six `— kopia`, three `before ...` made by
  earlier sessions). Archive folders `local-redundant-*` are the user's.
- Stray `info.json` files: `mods\subscribed\info.json`, written by the game
  at its start of 2026-12-03 00:10 with the title "[sempire] priests with
  relic sunbeam v2" and nothing else (most likely a side effect of the stale
  entry 68), and `mods\local\info.json` ("local2", 2022).
- On disk but not in the list: `subscribed\206924_[TheMountainRoyals] Main
  Menu` (the game normally adds a subscribed mod at its next start).
- Files inside installed mods that the game never reads (side folders of
  older work): town center farms 150, mill 126, jarl mameluke 63, ui v3 16
  (`widgetui/old`, kept on purpose), berries 12, palisade 8, mango 3 plus 8
  files with names the game never asks for. Harmless; they only take space.

### 3.3 Confirmed in the game?

From the notes of earlier sessions (the user's own words where quoted):

- **Confirmed after the last change:** short tooltips v2 ("I think it works
  now", 2026-12-02); Tooltip Background faint (values chosen while looking at
  the game); photon-laser v3 aligned and Lightning Conversion v2 ("I like
  them", 2026-11-30); jarl mameluke ("ok, it works", 2026-11-29); town center
  farms version 10 (rings checked in the game 2026-11-29/30); units as heroes
  resynced in use ("I will use the resync versions now"), attack timing still
  to be watched.
- **Earlier version seen, last change not confirmed:** ui v3 (v2 showed the
  overlap v3 fixes); Control Group Numbers v2 (the narrow 1); priests with
  relic sunbeam v3 (proposition 5 was seen in the game); animal icons v2 (v1
  was in the game; v2 adds the green borders); mango (the unblurred build
  copied in 2026-12-02 late); relic glow v3 fast beam (v2 was liked).
- **Not confirmed at all in the notes:** the three icon highlighters, Mouse
  Cursor Set v2, Mr. Bean v2, Grid v2, GABES v2, Minimap v2, the four official
  ... fixed, the three Villager Event mods, town center farms - mill, Building
  Foundation Label regenerated (damage look unchecked), palisade, Short
  Walls, Small Trees (stumps as empty SMX untried), No more plants v2 (empty
  SMX frames untried), berries, Bold Fish Border, Laser Beam Arrows v2, both
  sound mods v2.

---

## 4. Each mod

Every entry: what it does; where it is; its changelog (versions, dates,
commits); the audit; what could be improved. "Same as the build" means the
installed folder equals `output/` file for file on 2026-12-03.

### 4.1 Interface

#### [sempire] ui 100-40 bottom - cropped -mix - 4k v3

- **What:** the user's own interface: see-through panels, the command menu at
  the bottom, a small civ button for the tech tree, laid out for 4K; per
  culture panels, civ emblems, minimap marks.
- **Where:** priority 1, on; same as the build (257 files). `ui_mod.py`
  (with `map_panel_ring.py`; panels from `panel_transparency.py`) ->
  `output/1_interface/ui_mod/`.
- **Changelog:**
  - v1 (2025, made by hand by the user, 2,202 files; now in
    `mods\local-redundant-other`).
  - 2026-11-30 `3c3c3dd`, `c0c0cfd`: see-through panels for seven cultures
    at half opacity, like the hand-made African and Andean ones.
  - v2 2026-12-01 `f22e0a8`, `e39aef8`, `94b87ec`, `5000a5b`: only the 237
    files the game reads; ANDE and NORD panels cut; emblems for the Danes,
    Saxons, Varangians and the new Vikings sign; the game's new stat icons and
    current civ overview; the menu buttons' narration names; the minimap ring
    moved onto the cross (the panels before that kept in `widgetui/old`).
  - v3 2026-12-02 `93b44b4`: the bottom panels of the Nordic, Andean and
    Chronicles cultures (Greek, Macedonian, Thracian, Persian, Puru) cut to fit
    like the others'. Installed in place of v2 the same day.
- **Decided by the user:** the uneven panel opacities stay ("Keep as is").
- **Open:** the Vikings emblem is now at 128/255 where its old one was 96;
  the tech-tree preview's position; v3 not yet seen in the game.
- **Review (interface reviewer; not re-checked by me yet):**
  - **BUG: Macedonians and Thracians show the Greek panel art.** The mod's
    MACEDONIAN and THRACIAN command panels, single-selection panel and map
    panel are pixel copies of GREEK (inherited from 313241, also in
    `input_data/1_interface/ui_mod/map_panels_orbit`). The game has had its own art for both
    since 2025-11-01. Fix: build them from `input_data/1_interface/panels/org/MACEDONIAN`,
    `THRACIAN` (= today's game files) with `see_through(128)` + `CUT`, ring and
    cross copied from the Greek map panel.
  - Probably unintended: `panels/NORD` was copied whole from 313241, bringing
    four green `shield_*_nord_hover.png` (only the Nordic civs flash green on
    age-up) and a rearranged NORD menu panel (civ box on the right).
  - Checked fine: all 14 layout files match the game's structure (no key or
    widget missing; every value the game changed since 2023 is in the mod);
    all 16 cultures and all 62 emblems covered.
  - Options: bring back the see-through replay tables (now read from
    `panels/<CULTURE>/record_panel_table_full.png`); build the three-way
    layout check into `ui_mod.py` so a rerun after a patch flags changes.
  - NIT: `widgetui.py:128-133` `has_widget` is False for names used twice
    (commandpanel.json has some); `ui_mod.py:56-57` says "Three values" (six).

#### [sempire] icon highlighter - villagers and trade / monks and priests / herd animals

- **What:** coloured backgrounds behind unit portraits in the selection
  panel: villagers blue, trade units yellow, fishing ships green; monks and
  priests purple, heroes among them with a gold band; herd animals red.
- **Where:** priorities 2, 3, 4, on; same as the build (38, 27 and 12
  files). `icon_highlighter_mods.py` -> `output/1_interface/icon_highlighter/`.
- **Changelog:** v1 = the subscribed Unit Icon Highlighter mods of Pasatho,
  HeavenlyChorus (Monks - Updated) and Guaymallen2276 (copies in
  `input_data/1_interface/icon_highlighter`). 2026-12-01 `f0f4b8b`: three mods; added
  the Chronicles and Puru villagers and monks, the Donkey, Junk, Merchant Ship,
  Ox Cart and Capybara, the monk heroes Imam, Jadwiga, Tamar, Yu Ji and Zhang
  Jue; Friar Tuck made anew from the game's current icon.
- **My calls, not confirmed by the user:** the fishing ship in the villagers
  and trade mod; horses, camels, alpaca and Bucephalus left out of the herd
  mod; the Chronicles and Puru villager task icons keep the game's small
  resource symbol.
- **Review (interface reviewer):** coverage complete against today's dat
  (all 63 civ blocks); only the decided ones missing (337; horse, camel,
  dromedary, alpaca). All 71 icons match today's game icons. Options: the
  scenario "Merchant" (icons 344-348, 748) is not highlighted; icon 264 (Ox
  Wagon) is also Town Center (Packed), so that shows yellow too; make the
  script warn when a copied icon differs from the game's current one.

#### [sempire] Control Group Numbers v2 - from 3526_Improved Control Group Numbers

- **What:** bigger white control group digits with a dark outline (the 4K
  digits).
- **Where:** 6, on; same as the build (4 files). `other_mods.py` ->
  `output/1_interface/small_ui_mods/`.
- **Changelog:** v1 = HeavenlyChorus's Improved Control Group Numbers (3526).
  2026-12-02 `f53f058`: 34 off-colour palette entries swapped for clean ones,
  283 holes in the outline filled, the same digits in `groupnum.smx` and
  `groupnum_x2.smx`. `088fe64`: a narrow 1, so groups 10-19 can be read (the
  game puts the second digit 7 px after the first).
- **Audit:** `groupnum*.smx` are names that neither the data file nor the
  game's folder has; the program asks for them itself. The user says the mod
  works; a static search of the program had found no reference, so such a
  search proves nothing here. Group 20 still overlaps a little.
- **Review (interface reviewer):** nothing stale; the game files it was built from are unchanged since 2025-04-25.

#### [sempire] Tooltip Background faint - from 15311_Tooltip Background Remover

- **What:** tooltips keep only a trace of the game's dark box: box at
  10/255, gold edge at 32/255.
- **Where:** 7, on; same as the build (10 files). `other_mods.py`.
- **Changelog:** v1 = Tooltip Background Remover (15311, ByTheHoser), the box
  gone. 2026-12-02 `f53f058`: made from the game's `ttlistbox_*_4k.png`;
  `2f4b2f9` the box at 32/255; `55926b9` the box at 10/255, the edge kept at
  32/255 (chosen by the user in the game; installed on "ok copy it").
- **Review (interface reviewer):** nothing stale; the game files it was built from are unchanged since 2025-04-25.

#### [sempire] short tooltips v2

- **What:** 16 interface tooltips cut down to their title, through
  `key-value-modded-strings-utf8.txt`; replaces the user's hand edit of the
  game's strings file after every patch.
- **Where:** 8, on; same as the build (2 files). `short_tooltips_mod.py` ->
  `output/1_interface/short_tooltips/`.
- **Changelog:** v1 2026-12-02 `37c6d3f` (18 strings, two of them empty): the
  game crashed on quitting in 3 of 4 launches. v2 `a633539`: no empty strings
  (16); two clean launches, "I think it works now".
- **Fallback** if the crash comes back: a script that redoes the hand edit
  (it writes into the game folder, so only with the user's yes).
- **Review (interface reviewer):** all 16 ids exist in today's strings file
  (identical to `_org6`); differences from `_mod6` only where intended. NIT:
  line 108 claims "LF, as the game's files" - the game uses CRLF (LF works).

#### [sempire] [KoBHV] Mouse Cursor Set v2 - from 17305_[KoBHV] Mouse Cursor Set

- **What:** all mouse cursors replaced by the [KoBHV] set (Addy607623).
- **Where:** 10, on; same as the build (62 files). `[KoBHV] Knock Out Area
  Attack Cursor` (9) wins 2 of its files, as chosen.
- **Changelog:** v1 = the subscribed set (17305). 2026-12-02 `f53f058`: the
  small convert cursor acts at its arrow tip (hotspot 15,15 -> 0,0); the
  small flag cursor is 32 px like the others (was 48), hotspot 6,28.
- **Review (interface reviewer):** nothing stale; the game files it was built from are unchanged since 2025-04-25.

#### [sempire] Mr. Bean Loading Screen v2

- **What:** Mr. Bean's face on the loading picture.
- **Where:** 15, on; same as the build (4 files). `loading_screen_mod.py` ->
  `output/2_menus/loading_screen/`.
- **Changelog:** v1 = 37430 (2021, MahoganyBird252): its picture sat 39 px
  too high and 12 px too far right. v2 2026-12-02 `f300ef8`: the game's
  current picture with only the face's colours from the mod; `a58f24a`
  `[sempire]` in the name.
- **Review (interface reviewer):** nothing stale; the game files it was built from are unchanged since 2025-04-25.

### 4.2 Terrain, colours, minimap

#### [sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2

- **What:** lines on the ground every tile, wider every 5 and 10 tiles; dark
  snow and ice; no bright sand (the user's "green Arabia" rule).
- **Where:** 16, on; same as the build (76 files). `other2_mods.py` ->
  `output/3_terrain/grid_colours_minimap/`.
- **Changelog:** v1 = the user's own `[sempire] 17248_0xDB ... Green Arabia`
  (0xDB's 17205 + 17248, sand drawn as grass; still on at 66, adds nothing).
  v2 2026-12-02 `51ae15f`: the author's 60 files byte for byte; beaches,
  cracked and gravel desert and savannah drawn as grass, the yellow river as
  water; the grid on 11 newer terrains (pastures, flowers, weedy water, soft
  snow, soft and navigable ice); grid model fitted to the author's within 2.4-3.9
  levels.
- **My calls:** Dry Grass and wet beach left; pastures keep their look.
- **Review (interface reviewer):** 74 of the game's 85 textures covered (the
  rest are fog and obsolete/moddable terrains). Only `g_pm2` (Pasture 2) is
  still bright sand (pastures left out on my call, not the user's). The five
  pasture textures are BC7 in the game and re-encoded with Pillow's DXT5
  (mean error 10 levels; `mandala.dds.dxt5_file` gives 7). RISK
  `other2_mods.py:180`: `collect()` recopies only when the size differs.

#### [sempire] 14940_GABES Vibrant Color Palette v2

- **What:** vibrant, more saturated player colours.
- **Where:** 17, on; same as the build (11 files).
- **Changelog:** v1 = the user's `[sempire] 14940_GABES Vibrant Color Palette`
  (Gabrielino77's, cyan made pure; on at 65, adds nothing). v2 2026-12-02
  `51ae15f`: `spritecolors.json` and the 8 `playercolor_*.pal` made from the
  same colours, so graphics still in SMX form (Anne HK's dock) show them too;
  reproduces the game's own palettes within 1 level.


#### [sempire] map 21749_Simplified Minimap Colors v2

- **What:** the minimap in few colours (land brown, forests dark green, farms
  olive, gold mines darker gold).
- **Where:** 18, on; same as the build (4 files).
- **Changelog:** v1 = the user's `[sempire] map 21749_Simplified Minimap
  Colors` (on at 64, adds nothing). v2 2026-12-02 `51ae15f`, `55a571d`: the
  game's current `palette.json` with only the mod's edits; water in the game's
  darker blues so blue units show on it; the grey player charcoal (not relic
  white); the blue, yellow and purple interface icons in the GABES colours.
- **Review (interface reviewer):** probable inconsistency: the dat maps the
  blue and grey players to minimap palette entries 242 and 129, which v2
  keeps at the old mod's dark blue (0,8,230) and light grey (189,189,189) -
  the opposite of the UIColors choices (light blue, charcoal). Wherever the
  game takes player colours from `palette.json`, the old colours return. Fix:
  set 129 and 242 in `MINIMAP_CHANGES` (`other2_mods.py:123`). GABES v2:
  complete (colour-blind palettes not covered).

### 4.3 Units

#### [sempire] units as heroes resynced

- **What:** 25 ordinary units shown as heroes or other units (scout as
  Guiscard ... elite genitour as Tariq), with matching portraits.
- **Where:** 19, on; same as the build (153 files, UHD only).
  `unit_conversions.py` (the table), `units_mods.py` (the variants),
  `read_frame_lists.py`, `idle_survey.py`, `check_unit_conversions.py` ->
  `output/4_units_animals/units_as_heroes/conversions/mod`, `output/4_units_animals/units_as_heroes/mods/`.
- **Changelog:**
  - v1: the user's per-unit mods of 2022, frame orders made by hand in SLX
    Studio (now in `mods\local-redundant-units`).
  - 2026-11-30 `f7d7996`: 22 conversions in one mod, frame lists read off the
    old mods; Girgen for the cavalry archer; Tariq on the elite genitour only;
    Tariq's broken death file handled. `8a0e8d8`: the spearman as the elite
    guardsman.
  - 2026-12-01 `bd54487`: the cavalier's idles swapped (calm one first);
    attacks resynced as a second version. `52f1a65`: the resynced attacks in
    the table, the earlier lists kept. `f2591df`: `retime.synced` never shows
    the hit before its place (janissary and heavy cavalry archer changed).
  - 2026-12-02 `698fb14`: skirmisher and elite skirmisher as the Chronicles'
    ones; the elite's attack resynced.
- **Open:** the user wanted to judge the attack timing in the game.
- **Review (units reviewer, pictures checked, not in game):**
  - **Janissary attack, likely wrong:** `unit_conversions.py:295`
    `synced(30, 30, 5, 12)`. The hero's "moment" 5 is an untuned sound frame
    (the royal janissary's record has frame delay 0). My silhouette check
    (2026-12-03) agrees: without any shift the two animations are within about
    1-3 frames of each other, so the earlier `SAME_30` was close and the
    resync moves him about 7 frames.
  - **The resync trusts the dat's sound frames, and the pictures disagree**
    for several heroes. Reviewer's comparison of the hero's visible swing with
    the unit's own swing: worse after the resync for paladin (0 -> -5),
    hussar (-1 -> -5), light cavalry (-1 -> -3), steppe lancer (0 -> +2) and
    two-handed attackA (0 -> +5); better for militia, champion and knight.
    Kotyan, Girgen and the janissary had their offsets in 2022 too, so their
    resync undid the user's hand tuning. Option: a third test version timed by
    the pictures (start with janissary, paladin, hussar), or
    `animation_compare.py --only attack` against the game's own unit files.
  - RISK `units_mods.py:76`: `moment()` takes the first dat record of a
    sprite; for the strategos attack that is an unused record (sound 12; the
    used one has 20), so the champion's moment comes from the wrong record.
  - RISK: no check that a frame list covers the hero's whole animation
    (`unit_conversions.py:472-480`); `retime.frame_order` (line 126) does not
    check that frames divide by the directions (`mameluke_heroes.py` and
    `stand_in_animals.py` use it unguarded).
  - NIT: keep="first" deaths stop one frame early (jump into the decay);
    an unknown conversion name crashes with `ProcessPoolExecutor(0)`.
  - Docs: README 846 and `OLD_MODS` point to the old mods in `mods\local`
    (gone; only `input_data/4_units_animals/units_as_heroes/units/*/old` holds them); the spearman's idleB is
    unused by today's dat.

#### The four `[sempire] official ... - fixed` mods

- **What:** the official event skins, fixed for today's game: Festive
  Spearman Line (52159), Golden Bombard Cannons (14787), Colorful Siege Ram
  (52155), Gbeto to Princess Yodit (21735).
- **Where:** 20-23, on; same as the build (40, 12, 12, 26 files).
  `official_mods_fixed.py` -> `output/4_units_animals/official_skins/fixed/`.
- **Changelog:** v1 = the subscribed official mods (2021-2022; the user's
  older SLD conversions are in `mods\local-redundant-events`). 2026-12-02
  `060ad90`: the siege ram's idle one frame a direction (it had 60, so a
  standing ram always faced one way); the bombard cannon's decay 20 of its 30
  frames a direction; the Yodit files also as the Elite Gbeto; the festive
  idleA also as the pikeman's idleB and, every frame twice, as idleC.
- **Audit:** with UHD graphics only the festive halberdier shows (3.2).
  Not fixed, by choice: Elite Battle Elephant (the subscribed India mod has no
  elite files) and Paprika Gunpowder (subscribed).
- **Review:** all 82 files match today's dat (n or n+1 frames); the four
  units are fully covered.
  - **RISK, do not run `official_mods_fixed.py collect`:** it deletes the
    input copy in `input_data/4_units_animals/official_skins/mods/` and then copies from
    `mods\subscribed`, where these four mods no longer are (lines 122-124):
    the inputs would be lost and the run would crash.
  - Festive idleC = idleA's frames 1-30 each twice: when idleC ends the unit
    snaps back (20-40 times a normal frame step); the whole idleA at double
    speed would loop cleanly.
  - Fix offered for the **Elite Battle Elephant** (subscribed 57504 has no
    elite files): 10 files by `pick_frames` from the mod's own, attack and
    decay `evenly(60,30,keep="first")`, death `evenly(60,45,keep="first")`,
    idle and walk as they are. **Paprika**: write its impact PNG as
    `impact_explosions.dds` (DXT5), tint `muzzle_fire_lancer.dds`.
  - Docs: no README section for `official_mods_fixed.py`; its `SUBSCRIBED`
    path is stale.

#### [sempire] jarl mameluke_range and mule cart

- **What:** the Mameluke as the old Jarl and the Elite Mameluke as Shah
  Ismail, both with a range ring; the mule cart at three quarters of its size.
- **Where:** 29, on; same as the build (19 SLDs, UHD only).
  `mameluke_heroes.py`, `mule_cart_smaller.py` -> `output/4_units_animals/mameluke`,
  `output/4_units_animals/mule_cart`. 63 files of older work in side folders.
- **Changelog:** v1 = the old tool's mod. 2026-11-29 `583a21e`: rebuilt,
  frame lists read off the old mod (the Jarl's idle one still frame and the
  ring's darkness 51 copied from it); "ok, it works". 2026-11-30 `829258e`:
  the mule cart's seven files at 3/4.
- **Review (icons reviewer):** no findings, reproducible, on the grid. RISK:
  the pre-Viking Jarl and the 2022 cart exist only in `input_data` on this
  PC. Option: a packaging step for this combined folder (today it has the
  game's default info.json and ~60 stale files in subfolders).

#### [sempire] manadala mango

- **What:** the mangonel with its range ring (7 tiles).
- **Where:** 30, on; same as the build (3 SLDs, UHD only). `mangonel_range.py`
  -> `output/4_units_animals/mangonel`.
- **Changelog:** v1 = the old tool's ring. 2026-11-29 `1de7142` seamless
  ring, canvas grown in steps of 4 px; `421539e` pictures as PNG, the unit
  brought back exactly; `cc73d66` run script; `1bc6596` several processes.
  2026-12-02 (late): the installed files turned out to be runs from before
  those fixes (the idle blurred); replaced by a fresh build whose unit equals
  the game's.
- **Audit:** on the 4-px grid. 8 files directly in its graphics folder have
  names the game never asks for (`*_old.sld`, `blue_*`, `*_silver.smx`,
  `*_sie_eng.smx`), 3 more in `smx/`.
- **Review (icons reviewer):** no findings (2104 x 1056, on the grid).
  Options: the Siege Engineers 8-tile ring (dashed); onager rings (8 tiles,
  fit); the Chronicles' `u_sie_ant_mangonel` has no ring.

#### [sempire] priests with relic sunbeam v3

- **What:** folded hands above every monk, missionary, priest and warrior
  priest; a relic carrier shows the official Relic Sun Marker's sun with a
  round border in the owner's colour.
- **Where:** 69 (last), on; same as the build except `info.json` (broken by
  the game, 3.1); 95 files, UHD only. `priest_sunbeam_mod.py` with
  `relic_icon_propositions.py` (the base `output/4_units_animals/priests/icons` from
  `unit_icons.py`) -> `output/4_units_animals/priests/priest_sunbeam_mod/`.
- **Changelog:**
  - Before: `[sempire] priest with cart` (old tool, April 2025; deleted by
    accident 2026-11-30, the recovered copy is
    `input_data/4_units_animals/priests/old_priest_mod_recovery`), then `[sempire] new priest_mod`
    (`output/4_units_animals/priests/icons`: icons above monks 2026-11-29 `b5434fe`, the western
    monk on his 2022 relic cart 2026-11-30 `4c2200d`).
  - Relic icon propositions 1-17, 2026-11-30 to 12-02 (`7a6f3d1`,
    `7fce728`, `14ec30d`): the user chose 5.
  - v1 2026-12-02 `14ec30d`: proposition 5's sun on all 32 relic-carrier
    files, from the official Relic Sun Marker frames, without the beam.
  - v2 `2d01e47`: the shimmer smoothed (`SMOOTH` 8).
  - v3 2026-12-03 `1d778d2`: a round player-colour border 8 px beyond the
    rays. Installed; v1 and v2 removed from `mods\local` since.
- **Audit:** all 95 files on the 4-px grid. Builds only with the untracked
  `dds/` folder (6).
- **Review (icons reviewer):** the 32 carriers are the complete set (every
  "Monk with Relic" unit stands on one); the other 127 monk files equal the
  game's. v3 matches today's code.
  - Worth revisiting: v3's round rim (bottom 141 px above the anchor) covers
    the 2022 cart monk's crook (157 px), up to 105 unit pixels a frame; the
    user's "Keep it" was for the old thin rim. Lifting the sun ~20 px for the
    two cart files would clear it.
  - RISK `priest_sunbeam_mod.py:242-250`: copies whatever is in
    `output/4_units_animals/priests/icons` without checking all 63 non-carrier files are there.
  - NIT: walking rounds differ (0.70-1.0 s) though the docstring says equal;
    line 1 says "relic glow mod's sun" but the source is the official one;
    the README never mentions `priest_sunbeam_mod.py` or the propositions.

#### The three Villager Event mods (`[sempire] sld 94070/94071/94072_Villager Event - ...`)

- **What:** Boxer Villagers (boxing gloves), Boar Banquet (a platter as the
  boar's remains), Herdable Stew (a pot of stew as the herdables' remains).
- **Where:** 31, 32, 33, on; same as the build (6, 14, 70 files).
  `villager_event_mods.py` -> `output/4_units_animals/villager_event/` (the folders keep
  Zetnus' names).
- **Changelog:** v1 = Zetnus' SMX versions (the user's older SLD conversions
  in `mods\local-redundant-other`). 2026-12-01 `570c671`: rebuilt on the
  game's files; `2be23d5` the boxers are the official SLD mod's files
  (60285); `e185848` stew and banquet from the official SLD mods (60286,
  60287) with the game's files: the game's death, the official pot or
  platter as each direction's last frame; all 17 herdables; tapir and
  javelina get the platter. 2026-12-02 `c448c17`: golden sheep and Alfred
  fall as themselves, then the pot (`STAND_INS`).
- **My call, not confirmed:** the banquet keeps the game's dying boar (the
  official mod shows the platter in every frame).
- **Review:** the 17 herdables are complete (every livestock unit plus the
  argali). Not covered: `a_pasture_ibex` (unit 1900, 30/30 frames, would
  fit; the script hard-codes the `a_herd_` prefix). The banquet could also go
  to elk and walrus (decay fits) and elephant and rhino (decay needs
  doubling) - the user's call. RISK `villager_event_mods.py:88`: Alfred's
  death is read from `output/4_units_animals/animals/stand_ins/alfred`, a git-ignored build folder;
  removing it breaks the stew build. RISK: output folders are never cleared,
  so an animal taken off a list keeps its old files. README still says "not
  yet tried".

#### [sempire] animal icons v2

- **What:** an icon above every hunted, herded and dangerous animal; herded
  chickens with a ring in the owner's colour; the unlurable hunt drawn half
  again as large; the official reindeer, golden sheep and Alfred in place of
  deer, sheep and llama.
- **Where:** 67, on; same as the build except `info.json` (broken by the
  game, 3.1); 250 files (the 11 standard-graphics ones are the official
  reindeer and golden sheep). `unit_icons.py`, `stand_in_animals.py`,
  `golden_sheep_icons.py`, `chicken_rings.py`, `green_icon_borders.py`,
  `animal_mod.py` -> `output/4_units_animals/animals/mod/`.
- **Changelog:**
  - Before: the old tool's animal icons; `[sempire] chickens` and
    `[sempire] alfred-alpaca` (now in `mods\local-redundant-food`).
  - 2026-11-29 `b5434fe` boar, rhino, elephant. 2026-11-30 `3f7b80b` hunt,
    foxes, herdables, predators; `5eb63ca` herded chickens' ring; `e264147`
    outlines, common heights, the elk, the unlurable hunt 1.5x; javelina
    (`3aac495`, `dde3b42`, `2b21a8a`); `37c6cd1` the cows' icon, stand-ins;
    `fa94eea` water buffalo; golden sheep (`33b0d82`, `61fbac0`);
    `67259fb` stand-in animals.
  - 2026-12-02: sizes and heights reworked (`3a998a7`, `f40144a`,
    `fb9f26d`, `b3dc211`, `3250b1f`, `9c10756`, `9351b0a`, `3c6d681`,
    `ffa2e9f` every hunt and herd icon on the health bar 126 px above the
    anchor, `1a5c553`, `590c356`); `675e925`, `a8be3c2` one mod with the
    reindeer, Alfred and golden sheep; `e77160c`.
  - v2 2026-12-03 `4567300`: the small hunt's and unlurable hunt's icons
    with a thick dark-green border (`green_icon_borders.py`). Installed in
    place of v1.
- **Audit:** every file whose blocks were cut anew is a scaled hunt animal or
  an official picture.
- **Review (icons reviewer):** no bug; the v2 build is exactly what the
  committed scripts make (all 250 files; icon boxes re-drawn and compared for
  59 files). Build order is documented (`animal_mod.py:9-11`); `chicken_rings.py`
  is not a step. No animal missing by the mod's own rules.
  - RISK (from the dat, not seen in game): pasture argali (unit 1899) shows
    the small-hunt deer, pasture ibex (1900) nothing - shared files.
  - RISK `animal_mod.py:153-158`: packs whatever is in `output/4_units_animals/animals/icons`
    without a staleness check; option: a `--verify` mode or a manifest.
  - NIT: inconsistent name patterns (`unit_icons.py:171-179`, `[AB]?` vs
    `[A-Z]?`) could skip a new idleC silently; Windows-only font for the
    thumbnail (`animal_mod.py:105`); `golden_sheep_icons.py` still rebuilds
    the standalone golden sheep mod. README 444, 510-511 say "zebra's height"
    (every icon's bottom is at 126 px, `HEALTH_BAR`).

### 4.4 Buildings and walls

#### [sempire] town center farms

- **What:** the outlines of the eight farms around every town center; the
  Dark Age town center (a custom render, "astra3") with range rings at 18, 22
  and 28 tiles, split in quarters over the town center's part sprites.
- **Where:** 35, on; same as the build (54 SLDs, UHD only).
  `buildings_farms.py`, `town_center_ring_halves.py` (with
  `town_center_farms.py`, `town_center_ranges.py`) -> `output/5_buildings_walls/building_farms/town_center`,
  `output/5_buildings_walls/town_center_dark/10_tc-dark-ranges-quarters-astra3`. 150 files of
  older work in side folders.
- **Changelog:** v1 = the old tool's mod. 2026-11-29 `72b10ec`, `34ed917`
  farm outlines (one line on the farms' edges); `00104dd` rings around a
  building, counted from its middle; `dd4d0be` farms for all town centers and
  mills. 2026-11-30 `25fde50` ring halves in front and center; `249823e`
  quarters; `29a3fc0` version 10 from the astra3 building (installed). Rings
  over 15 tiles do not fit one frame (4096 px), hence the parts (found by
  the user in the game).
- **Review (buildings reviewer):**
  - **BUG, confirmed by me:** the Castle Age Puru town center has no farms:
    its file is `b_puru_town_center_age3_Main_x2.sld` (capital M) and the regex
    in `buildings_farms.py:36,57` is case-sensitive. Fix: `re.IGNORECASE`.
  - Missing: `b_archaic_town_center_age1_main` (Dark Age town center of the six
    Chronicles civs and Puru) - add by name (do not widen the regex to age1:
    the custom version 10 file would be overwritten). All other 53 town
    center graphics are covered.
  - Ring geometry matches version 10. The dat explains the culling order the
    user saw: front sits 96 px below the centre, center 48 px, main 96 px
    above, so main (with the farm lines) is dropped first; if lower farm lines
    vanish early, front would be the better carrier.
  - Options: farms (and Anne's sign) on the town center foundation; farms on
    the placement previews; pastures are 4x4, so the 3x3 outlines do not fit.
  - Docs: README 256-281 shows the one-frame rings (too wide for the game) and
    never mentions `town_center_ring_halves.py`; scripts still say astra2.

#### [sempire] town center farms - mill

- **What:** farm outlines around every mill, folwark, settlement and
  granary; the mill's foundation with Anne HK's sign and the farms.
- **Where:** 36, on; same as the build (44 SLDs, UHD only).
  `buildings_farms.py`, `mill_foundation.py` -> `output/5_buildings_walls/building_farms/mill_other`,
  `output/5_buildings_walls/building_farms/mill`. 126 files of older work in side folders.
- **Changelog:** 2026-11-29 `dd4d0be`; 2026-11-30 `b7217b2` the mill
  foundation.
- **Review (buildings reviewer):** BUG (low): `b_scen_granary` is a
  one-tile decoration, not a drop site; the 2x2 mill layout puts its outlines
  half a tile off the farm grid (`buildings_farms.py:42`; drop it). Missing:
  `b_scen_greek_command_tent` (a 2x2 scenario drop site). RISK:
  `mill_foundation.py` reads its old sign from the installed mod's
  `old_sld/` subfolder.

#### [sempire] Building Foundation Label (with Player Colors) regenerated

- **What:** Anne HK's signs in the player colour on the game's own
  foundations (house, mill, camps, dock ... donjon). The castle carries a joke
  banner with a real person's face: never share or publish it.
- **Where:** 37, on; same as the build (23 files, UHD only).
  `foundation_labels.py` -> `output/5_buildings_walls/foundations/mod/`.
- **Changelog:** v1 = `[sempire] Building Foundation Label (with Player
  Color) - farms` (Anne's 2021 SMX as SLD; in `mods\local-redundant-buildings`).
  2026-11-30 `149d556`: only the signs taken from the old files, onto the
  game's foundations; `55872da` a picture of the differences.
- **Open:** the sign keeps Anne's damage values on the game's weaker damage
  mask (not checked in the game). Folwark, Caravanserai and Feitoria borrow
  other buildings' foundations and show their signs (a dat change would be
  needed); the user chose no new signs. `..._castle_x2_non_daut.sld` is a
  spare the game does not load.
- **Review (buildings reviewer):** coverage complete except town center,
  fish trap and mule cart (no sign by Anne). `foundation_labels.py:52`
  OLD_MOD stale; `:56` MOD_NAME is the old name, so a rerun writes a second
  folder. Damage: the game's mask is a graded 0-33 ramp, the sign a flat
  (41,40,41): it will darken as one flat patch when hit; option: keep the
  game's damage values under the sign (also for the mill foundation).

#### [sempire] sld 55841_Anne_HK - New Palisade Wall (with Player Color) No Flags version

- **What:** Anne HK's palisade: the game's scenario fence (`b_scen_fence`
  frame 3) with a player-colour panel, for all five wall frames.
- **Where:** 38, on; same as the build (6 files). `palisade_wall.py` ->
  `output/5_buildings_walls/palisade/mod/`. 8 files of older work in side folders.
- **Changelog:** v1 = Anne's 55841 as SMX converted to SLD. 2026-11-30
  `344d9eb`: rebuilt on the game's own fence.
- **Review (buildings reviewer):** the six Chronicles civs use
  `b_archaic_wall_palisade`: they keep the archaic wall but lose the flags
  (shared file) - build it the same way. The old mod's empty flag frames are
  the same kind the converter writes, which removes most of the "untried
  empty frame" worry (small trees, no more plants). RISK: `palisade_wall.py:54`
  OLD_MOD now points at the rebuilt mod (same folder name).

#### [sempire] Short Walls (proper SLD, RoomOnFire height) - from 604137_[RoomOnFire] - Short Walls

- **What:** lower stone and fortified walls for the 13 regular styles,
  standard and UHD, with walls under construction and damaged.
- **Where:** 39, on; same as the build (262 files). `short_walls.py` (with
  `mandala/rowmap.py`) -> `output/5_buildings_walls/short_walls/mod/`.
- **Changelog:** v1 = RoomOnFire's 604137 (the user's older SLD conversion
  56304 is in `mods\local-redundant-buildings`). 2026-11-30 `af42854`:
  rebuilt from the game's files (rows lined up, shifts rounded to whole 4x4
  blocks, the shadow fill under the walls removed); `e5e8ce1`: white streaks
  in towers under construction fixed, and a second version at RoomOnFire's own
  height (the installed one; 47% of its blocks are the game's bytes).
- **Review (buildings reviewer):**
  - **RISK, confirmed by me: do not rerun `short_walls.py`** before fixing
    `INPUT_MOD` (line 78): the input folder was renamed to
    `input_data/5_buildings_walls/short_walls/mods`. A full run crashes, and
    `short_walls.py mod` deletes the mod folder in output and writes an empty
    one (line 306). Fix the path and make `mod_files()` fail on a missing folder.
  - Not covered: greek, persian, thracian and puru walls (RoomOnFire has no
    files for them).
  - Shadows checked on all 130 x2 files: no fill left; enclosed pockets in
    towers under construction get no shadow at all (option: the game's).

### 4.5 Trees, plants, food, fish

#### [sempire] Small Trees (proper SLD) - from 22781_Anne_HK - Selected Small Trees with Grid Shadow

- **What:** every tree drawn small on its own darkened tile; felled trees
  tidied, no stumps.
- **Where:** 41, on; same as the build (112 files). `small_trees.py` ->
  `output/6_trees_plants_fish/small_trees/mod/`.
- **Changelog:** v1 = Anne's 22781 (SMX, palette colours). 2026-12-02
  `8623b0a`: every tree is the game's current tree shrunk around its anchor
  onto her dark tile; scenario trees D and J now load (her file names had a
  space); `8315cdf`, `f9ae996` description and name.
- **Open:** the stumps are her empty SMX files standing in for the game's
  SLD stumps; not tried in the game.
- **Review (buildings reviewer):** coverage complete (all 53 tree units,
  felled trees, stumps); only the decorative cypress stays full size. No
  logic problems found.

#### [sempire] No more plants v2 - from 2553_No more plants

- **What:** removes the small decorative plants.
- **Where:** 42, on; same as the build (54 files, 52 of them SMX).
  `no_more_plants.py`.
- **Changelog:** v1 = Sogomn's 2553. 2026-12-02 `7ce590f`: heather, kelp
  (784 frames) and water lilies hidden too, as repeats of the mod's own empty
  SMX frame.
- **My calls:** grapevine and fallen leaves stay visible; the lavender aura
  (a lavender bush) stays hidden.
- **Review (buildings reviewer):** coverage complete (24 plants, water
  lily, lavender aura). Option: find new plants from the game's `n_plant_*`
  files automatically.

#### [sempire] berries dark 50 210

- **What:** berry bushes (with papaya and pineapple) at half size on a dark
  tile.
- **Where:** 43, on; same as the build (12 SLDs, UHD only).
  `berry_shadows.py` -> `output/6_trees_plants_fish/berries`. 12 files of older work in `old/`.
- **Changelog:** v1 = the old mod. 2026-11-30 `32f3fc5` half size on a dark
  tile; `693f867` papaya and pineapple from their own pictures.
- **Review (icons reviewer):** covers all 12 forage files. RISK
  `berry_shadows.py:32-33` reads the live game folder (cannot run on super;
  a patch would change its input silently): copy the 12 SLDs into
  `input_data/berries`.

#### [sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - Bold Fish Border

- **What:** a bold ring around every fish, shore fish and whale.
- **Where:** 44, on; same as the build (22 files). `fish_border.py` ->
  `output/6_trees_plants_fish/fish_border/mod/`.
- **Changelog:** v1 = Anne's 72359 (SMX). 2026-12-02 `431f36c`: her ring laid
  under the game's own fish (surface layers only); the perch keeps her layout
  (moved 55 px in UHD on purpose: the game's perch shoal swims below its
  anchor), the whale 2 px; `8315cdf`, `f9ae996` description and name.
- **Review (buildings reviewer):** coverage complete (10 surface files, both
  sizes). RISK `fish_border.py:121`: a fish added by a patch stops the whole
  build; skip with a warning instead. (`old_mods_review.py:38` points at a
  removed folder: run `collect` first.)

### 4.6 Projectiles and effects

#### [sempire] Laser Beam Arrows v2

- **What:** laser beams instead of arrows and spears.
- **Where:** 46, on; same as the build (36 files). `laser_arrows_v2.py` ->
  `output/7_effects/laser_arrows/`.
- **Changelog:** v1 = Zetnus' 21548 (February 2021 event, 16 SMX).
  2026-12-02 `d464386`: the Blackwood Archer and its elite (12 SMX copies)
  and the War Chariot (the spear laser at 0.48) too; `d30cc34` README.
- **Note:** the game's fire arrows (Rocket Cart, Gastraphetes) show the
  mod's orange beam.
- **Review:** every arrow and spear graphic added to the game since 2021 is
  covered (Blackwood Archer and War Chariot, x1 and x2; Rocket Cart,
  Gastraphetes, Fire Archer and Lou Chuan reuse `p_arrow`/`p_arrow_fire`)
  **except Lu Bu's arrow** (`p_lubu_arrow_x1/x2` and its shadow, used only by
  the campaign hero): still wooden. Not a plain copy (1 frame x 32 directions,
  about 3.5 times as long as `p_arrow`); optional. The reason it was missed:
  `official_mods_review.py:48` collects only `p_arrow*` and `p_spear*`. Never
  covered by the original either: the bolts of the Ballista Elephant and
  Helepolis (`p_bolt*`) and the Arambai's darts (`p_dart*`).
- **Docs out of date:** README "Laser Beam Arrows v2" and the script's
  docstring still say "not yet tried" and name two later units (Lu Bu makes
  three).

#### [sempire] photon-laser v3 aligned

- **What:** gunpowder shots leave a trail of small laser pieces.
- **Where:** 47, on; same as the build (2 files). `particle_mods.py` ->
  `output/7_effects/particle_mods/`.
- **Changelog:** v1 = the user's old photon-laser mod. 2026-11-30 `f78f6fc`
  v2 brought up to date with the game's particle file; `0712505` versions in
  the names, v3 aligned (every piece in its own direction, not spinning).
  "I like them".
- **Review:** nothing the game added since is dropped: the game's particle
  files (relic glow, unit conversion, gunpowder smoke, laser) have not changed
  since 2025-04-25 and the collected copies equal the install; the keys left
  out are the documented choices (`DisplayLevel`, `StartDelay2`,
  `ScaleStart1/2`, the aligned laser's `Rotation*`). Every atlas of the three
  particle mods is valid DXT5, frames inside the texture.

#### [sempire]Lightning Conversion plus fx v2

- **What:** a lightning strike and coloured smoke on every converted unit.
- **Where:** 48, on; same as the build (7 files). `particle_mods.py`.
- **Changelog:** v1 = the user's mod from Return of Rome Lightning
  Conversion (167327) and Mayhem Monk Unit Conversion FX (15543). 2026-11-30
  `f78f6fc`, `0712505`: runs in real time as the game's own effect; 8.5 MB
  instead of 118.
- **Audit:** its atlas description `conversion_2_3_shrink.json` names 210
  frames, 90 of them `... — kopia.png`: duplicate frames inside the atlas
  from the original's tool, not missing files.
- **Review:** see photon-laser above (same script, same result).

#### [sempire] relic glow sun light v3 fast beam

- **What:** sunlight over relics: the official Relic Sun Marker's sun over
  the game's beam of light.
- **Where:** 49, on; same as the build (4 files). `relic_sun_mod.py` ->
  `output/7_effects/particle_mods/`.
- **Changelog:** v1 = the user's 2024 mod (`dds/dds_processor`). v2
  2026-11-30 (`f78f6fc`, `0712505`). v3 2026-12-02 `f6515b1`: made again
  from its sources: sun over the beam, the glow faded round, loops
  crossfaded (150 frames, 5 s), the project's own DXT5 encoder; the fast
  beam at about the game's speed (installed); the slow one not.
- **Review:** the atlas is valid (DXT5, one level, 2640 x 2480; not a power
  of two, which the game accepts, as its own `rope.dds` shows). The project's
  own DXT5 encoder (`mandala/dds.py`) decodes correctly (checked against an
  independent decoder and Pillow) with half Pillow's error on glows, **but**
  it loses the colour of a block whose pixels all have the same R+G+B: the
  colour axis is searched from grey and never turns (`dds.py:234-238`; a
  red|green block comes out flat, rms 127). About 7 of 251,000 blocks of the
  relic atlas; it would matter for icon-like art. Fix: take the axis from
  `np.linalg.eigh` of the covariance; `tests/test_dds.py` has no test of
  `dxt5_file`.
- **Rebuild needs undocumented inputs:** besides `input_data/7_effects/particle_mods/relic_sun/game`,
  the untracked `dds/dds-original-mods/94225_[SunFestival] Relic Sun Marker`,
  the v2 build in `output/` and the user's movie GIF (`relic_sun_mod.py:74-80`);
  a fresh super mirror (code only) fails. `bleed()` would loop until memory
  runs out on a fully transparent frame (`relic_sun_mod.py:244-251`; not with
  today's input).
- **Docs out of date:** `output/7_effects/particle_mods/PARTICLE_MODS.md` (and README
  lines 1281-1283) still say v2 is installed under the old folder name; its
  lines 144-145 hold a carriage-return byte where the `\r` of
  `scripts\relic_sun_mod.py` should be (the heredoc trap of section 10).

### 4.7 Sounds

#### [sempire] 14329_Clear Villager Creation Sound v2

- **What:** a voice saying "Villager" when a villager is made.
- **Where:** 55, on; same as the build (3 files). `sound_mods.py` ->
  `output/8_sounds/sound_mods/`.
- **Changelog:** v1 = ShadowLike66's 14329 (subscribed, still on at 63,
  adds nothing). 2026-12-02 `7a377cd`: the quarter second of silence before
  the word cut; one channel instead of two identical ones.
- **Review:** the file is well formed (PCM, correct block alignment and
  byte rate) under the name the game asks for.

#### [sempire] 2397_Original Sounds v2

- **What:** the original game's sounds instead of the Definitive Edition's;
  sounds the original lacked are muted.
- **Where:** 60, on; same as the build (827 files). `sound_mods.py`.
- **Changelog:** v1 = StepS' 2397 (2019). 2026-12-02 `7a377cd`: names the
  game changed since 2019 followed (female villager death, mill, rhino death,
  gate orders); sounds added since get the original or are muted by the same
  rule (dolphin splashes, goose, wild camel and dromedary death, mounted
  crossbowman shot, the new animals); files the game no longer asks for left
  out. Four single sound mods above it win 21 of its files (chosen).
- **Open:** its 37 alert and event names may be silent since the game moved
  its audio into Wwise packages (2025); untested.
- **Review:** all 825 file names are names today's game asks for (none
  unknown, none that match only when capitals are ignored); every `.wem` is
  well formed (RIFF size, chunks): 504 Wwise Vorbis, the 321 muted ones PCM.
  By the mod's own rule the dat is fully covered (releases 46/46, idles 37/37,
  attack orders, saddles, flails, debris, throws). Suspected: the Chronicles'
  `Play_Gastraphetes_Fire` and `Play_Immortals_Bow_Attack` are Wwise events in
  the dat; whether a loose file can replace them is untested. The dat has
  `FARM`/`farm`, `WALL`/`wall` and `MANGO`/`mango` as separate sounds, and a
  Windows folder can hold only one of each name.
- **Risk in the script:** `collect()` copies a game file only when its size
  differs (`sound_mods.py:124`), so a change of capitals in `sounds.json` (the
  very thing these names depend on) would be missed; compare hashes.
- **Side note:** 27925 (Age 3 shipment age-up, above this mod) ships
  `age_up.wem` in lower case; if the game matches names exactly, this mod's
  `Age_Up.wem` plays instead. Unverified.
- **Docs out of date:** `output/8_sounds/sound_mods/SOUND_MODS.md` still says "Not
  installed".

---

## 5. Builds kept in output/ but not installed

Superseded on purpose; each can be rebuilt by its script. Together about
6-8 GB of `output/` (16 GB in all; the C: drive had 26 GB free on 2026-12-03).

| Build | Replaced by |
|---|---|
| `4_units_animals/animals/mod/[sempire] animal icons` | animal icons v2 |
| `4_units_animals/animals/stand_ins/[sempire] official 96732_[DressToImpress] Golden Sheep - with icon` (stale icons) | animal icons (the golden sheep is in it) |
| `4_units_animals/priests/priest_sunbeam_mod/[sempire] priests with relic sunbeam`, `... v2` | v3 |
| `1_interface/ui_mod/[sempire] ui 100-40 bottom - cropped -mix - 4k v2` | v3 |
| `4_units_animals/units_as_heroes/conversions/mod/[sempire] units as heroes`, `4_units_animals/units_as_heroes/mods/1_earlier_attacks/...` | units as heroes resynced |
| `5_buildings_walls/short_walls/mod/[sempire] Short Walls (proper SLD) - ...` (walls rounded to whole blocks) | the RoomOnFire-height version |
| `7_effects/particle_mods/[sempire] photon-laser v2` | v3 aligned |
| `7_effects/particle_mods/[sempire] relic glow sun light v2`, `... v3` (slow beam) | v3 fast beam |
| `4_units_animals/priests/relic_icons/1_... - 17_...` (3.4 GB, propositions) | priests with relic sunbeam v3 (proposition 5) |

---

## 6. The code, the data and the tools

**Tests (2026-12-03):** smx-converter 63 tests passed (`.venv\Scripts\python.exe
-m unittest discover -s tests`, 10 s); mandala 217 tests passed (29 s), both
reference tests ran. No warnings.

**Core review findings (smx-converter and mandala core):**

- **BUG, damage masks of game buildings re-packed:** `smxconv/sld.py:707-709`
  (`_same_bc1`) keeps a stored damage block only if its opacity equals
  `damage_alpha & alpha`; many game buildings store damage blocks that are
  opaque outside the picture, so they are packed again and damage colours
  inside the picture change. Reviewer: 31 of 816 building SLDs (27 mills, both
  Slavic folwarks, mill and town center foundations). **Confirmed in our
  build** (2026-12-03): `output/5_buildings_walls/building_farms/mill/b_puru_mill_age2_x2.sld` has up to ~170
  damage pixels a frame changed, by up to 43/255, in the later frames (the
  building's colours are untouched). Shows only on a damaged mill, slightly.
  Fix: compare damage blocks only where the main layer is opaque; then rebuild
  the mill mod. Contradicts `mandala/sld.py:269-270` and converter README
  246-248.
- RISK: the frame flag byte (0x80, rubble and some shadows) is lost in
  SLX->SLD even with the original (`original.py:157,178`); no current script
  feeds such files.
- RISK: header opacity dropped by `read_stored`/`write_frames` (default 255):
  underwater files (opacity 86) would turn opaque (`mandala/sld.py:170-175,203`).
- RISK: a stale `<name>.sld.original` in an output folder is reused
  (`pipeline.py:160-161`).
- RISK (suspected): Pillow 13 on super removes `mode=` in `Image.fromarray`,
  used by `laser_arrows_v2.py:85`, `relic_icon_propositions.py:197`,
  `small_trees.py:176` (Pillow 11 here warns of it).
- RISK (low): ring and farm geometry compare `np.hypot`/`arctan2` results to
  thresholds (`range_ring.py`, `farms.py:130`); icon scaling never compared
  between PC and super.
- Option: let the writer reuse unchanged blocks from the frame before:
  building files come out 3-8 times larger than the game's (Puru mill 4.4 ->
  36.3 MB).
- Docs: README "Not handled yet" lists mill/folwark farms (they exist);
  Layout section misses 12 scripts; `mandala/workers.py` duplicates
  `smxconv/parallel.py`; the converter's `.gitignore` lacks `.idea/`.

**Data that exists only on this PC.** `input_data/` (10 GB: the game files
each build was made from, the third-party mods, the user's own inputs, and
`4_units_animals/priests/old_priest_mod_recovery`, the only copy of the old tool's priest results),
`dds/` (untracked; `priest_sunbeam_mod.py` reads the official Relic Sun
Marker from `dds/dds-original-mods/`), `old_mandala_models/` (the user's 2022
SLX projects) and `output/` (16 GB) are git-ignored and, since super was
tidied on 2026-12-03, on no other machine. A disk failure would lose the
inputs of every build. A copy somewhere of the user's choosing would cover
it (super has 950 GB free under `~/intel`, but the user wants super to hold
only code, so ask).

**Tools for the mod list.** `mod_map.py` writes `output/0_mod_list/mod_map/MODS.md` (which game
mod each build is, with changelogs); `mod_status_groups.py` wrote the grouped
`mod-status.json` of 2026-12-02. `output/0_mod_list/mod_map/MODS.md` is from 2026-12-02 23:31: it
still shows animal icons v1 and priests v1/v2 as installed.

- **`mod_map.py`, what a rerun would get wrong:** (a) animal icons v2 and
  priests v3 come out as "differs: info.json (title)", because the game broke
  those two files and `read_info()` then returns nothing (lines 162-166,
  207-211); fix: fall back to reading `"Title"` with a regular expression.
  (b) `REPLACED_BY` (lines 118-130) lacks animal icons v1 and priests v1/v2,
  and the golden sheep entry points to v1. (c) The three stale
  `mod-status.json` entries appear under "In the game, not built here" (it
  never checks that a listed folder exists), and a folder missing from the
  list goes unnoticed (`subscribed/206924_[TheMountainRoyals] Main Menu` is on
  disk but not in the list). Animal icons v2's changelog also picks up
  unrelated `unit_icons.py` commits (a `KEYWORDS` entry would filter them).
  Option: derive "replaced by" from the ` vN` suffix instead of a hand table.
- **`mod_status_groups.py`:** its `GROUPS` (lines 36-121) lack ui v3, animal
  icons v2 and priests v2/v3; run on the game's list it stops with "fix
  GROUPS first", as designed. But it reads `input_data/0_mod_list/mod_status/mod-status.json`
  (line 30), a copy of 2026-12-02 21:52 with 66 entries, and a rerun on that
  copy succeeds silently with an old list. Option: read the game's file
  (read-only) or refuse when the copy differs from it. Animal icons v2 (67)
  and priests v3 (69) now sit below the group of switched-off mods: a regroup
  is due.

**Smaller things:** `.gitignore` says the git-ignored data is "about 2.5 GB"
(it is 26 GB now); `output/` holds 6-8 GB of superseded builds (5).

---

## 7. Improvement options

In rough order of value; none of them has been done.

1. **No ASCII double quotes in `info.json` texts** in every script that
   writes one, then the user copies the two broken files again (3.1).
2. **Switch off the four v1 mods** that add nothing (3.2); the user decides.
3. **Credit and describe consistently:** 11 builds give `Unpublished` as
   their author (the icon highlighters, Control Group Numbers v2, Tooltip
   faint, Cursor Set v2, short tooltips, Minimap v2, photon-laser, relic
   glow, Original Sounds v2, the interface mod, units as heroes) where the
   later builds say "<original author>; rebuilt by [sempire]"; the foundation
   and palisade mods still carry Anne's original description instead of what
   was rebuilt. Only matters if a mod is ever shared, and for the user's own
   overview.
4. **Bring `mod_map.py` up to date** with the current folders and rerun it,
   so `output/0_mod_list/mod_map/MODS.md` matches the game again.
5. **A backup of `input_data/`, `dds/` and `old_mandala_models/`** (6).
6. **Rebuild every mod on super from the committed scripts** and compare
   with the installed copies: proves the repository still makes exactly
   what is in the game (several library files changed after some mods were
   built). Heavy (inputs must be copied to super first); a separate task.
7. **Tidy, only with the user's yes after a full plan:** the side folders of
   older work inside installed mods (3.2), the loose items in the mods folder,
   the stale `mod-status.json` entries (the game may drop them itself), and
   the superseded builds in `output/` (5).


---

## 8. Third-party mods in the game, reviewed but not rebuilt

Checked on 2026-12-02 (notes of those sessions); nothing built for them.

| Pri. | Mod | Finding |
|---|---|---|
| 5 | Better Civ Emblems | Current: 79 of 79 emblems. Nothing to do. |
| 9 | [KoBHV] Knock Out Area Attack Cursor | Fine. |
| 11 | No Intro | Not needed: the game has its own launch option `SKIPINTRO`. |
| 12 | Zetnus No Embers | Up to date; four more ember layers in `applicationwindow.xaml` are left as they are; a v2 only if embers still show somewhere. |
| 13 | [sempire] Fixed Anniversary 2021 Main Menu night (local) | The user's own; not reviewed. |
| 24-27 | Winter Eagle Warriors, Elite Eagle Warrior Incan Halberd, Battle Elephant Death Machines, PetardBarrel | Fine, except that the Elite Battle Elephant now has its own graphics, which the mod does not replace (elites look normal). |
| 40 | Anne_HK - New Dock for Fish Boom | Her own drawing (one flat dock for all 37 styles); advised to leave. Shows the GABES colours through GABES v2's palettes. |
| 45, 51-54 | Larger Onager Projectiles; Fire Footstep, Upgrade Sunshine, Calculating Research, Research Confetti particles | Not reviewed. |
| 50 | [SpicyExpeditions] Paprika Gunpowder | Atlases match the game's cell layout, but `impact_explosion.json` now uses `impact_explosions.dds` (the mod has only a `.png`), and `muzzle_fire_lancer` (2025) is untinted. |
| 56, 57 | Wololo Sound for Monks, Age 3 DE Gunpowder Sound | Not reviewed. |
| 58, 59 | Age 1 DE Military Unit Creation SFX, Age 3 DE Shipment Available Age Up SFX | Still the names the game asks for; both in the older Wwise Opus format (probably still plays; fallback: rebuild as PCM). The age-up file is lowercase `age_up.wem` where the event is `Age_Up`. |
| 61 | Original Music (off) | Plays correctly (tested by the user); has no lobby, map and history music; leave as is. |
| 62 | [sempire] dat mod (off) | An old data file (43 civilisations): must stay off. |

---

## 9. Other work in the repository (not mods)

- `hotkeys-clean/`, `hotkeys-input/`: the user's AutoHotkey script for the
  game, cleaned into one file (2026-12-01, `525b4d1`, `6b94adc`, `4b7103f`,
  `4befa4a`; inputs `1ebb668`). Not reviewed here.
- `old_mandala_parts/`: parts of the old tool, the reference for the rewrite.
- `experiments/`: one-off checks kept to be run again (`experiments/README.md`).
- Beside the project in `aoe2-mods-ai/` (no git): `orbit/` (the minimap
  marks, its own agent), `tc/`, `tc2/` (the town center render), `pallette/`,
  `panel-graphics/`, `animals/` (icon proposals) and a copy of the GABES v1
  mod. Inputs of earlier work; not reviewed.

---

## 10. Rules for anyone continuing

From the user's instructions in earlier sessions:

- Never write into `mods\local`, `mods\mod-status.json` or the game install
  without a plain yes; a question ("can it be recovered?") is not a yes. The
  user copies mods into the game.
- Before deleting, tidying or moving data: send the complete plan (what is
  kept, copied, deleted, how each deletion is checked) and wait for a yes,
  again after every change to the plan.
- Builds and analyses run on super (`new_mandala/CLAUDE.md`); everything for
  this project there stays under `~/intel/aoe2-mods-ai/new_mandala`, one-off
  scripts in `experiments/<date>_<topic>/`.
- Commit only when the user says so, straight to `main`, staging explicit
  paths (another session may share the checkout); never push unasked.
- Compare pictures as arrays: `ImageChops.difference(...).getbbox()` on RGBA
  looks at transparency only. Test a "same" check on a pair that differs
  before deleting on it.
- In Git Bash on this PC heredocs halve backslashes: write files that hold
  Windows paths with an editor tool.
- The foundation mod's castle banner shows a real person: never share it.

---

## 11. Follow-up, 2026-12-03 (after the audit)

Done in the scripts and in `output/`; **nothing copied into the game yet**.

- **info.json:** new `mandala/modinfo.py` (`write()`, tests in
  `tests/test_modinfo.py`): every script that writes an `info.json` (20 of
  them) now goes through it, and quoted words get typographic quotes
  (“...”), so the game's rewrite stays valid JSON. The 16 built `info.json`
  that held a `"` were rewritten the same way in `output/` (texts otherwise
  unchanged). To install: the 11 of them that belong to installed mods.
- **Unsafe reruns fixed:** `short_walls.py` reads
  `input_data/5_buildings_walls/short_walls/mods` and stops if it finds no SLD
  (it finds 260); `official_mods_fixed.py collect` keeps the copies in
  `input_data/4_units_animals/official_skins/mods` when the mods are no longer subscribed
  (they are not) instead of deleting them.
- **Puru town centers:** `buildings_farms.py` matches names without regard
  to capitals and adds `b_archaic_town_center_age1_main_x2` (the Dark Age
  town center of the Puru and the five Chronicles civs). Built on super:
  `output/5_buildings_walls/building_farms/town_center/b_puru_town_center_age3_Main_x2.sld` and
  `b_archaic_town_center_age1_main_x2.sld`; checked against the game's files:
  building, player colour and damage unchanged, on the 4-px grid, only the
  farm lines added.
- **Mill damage masks, which files:** `experiments/2026-12-03_mod_audit/damage_masks.py`
  (run on super) -> `damage_masks.txt`: 30 of the 96 farm buildings differ:
  27 mills (afri age2, asia 2/3, ceas 2/3, dark age1, east 2/3, greek age3,
  indi 2/3, medi 2/3, meso 2/3, orie 2/3, persian 2/3, puru 2/3, seas age2,
  slav 2/3, thracian age2, west 2/3), both Slavic folwarks, and the mill
  foundation (there the difference is Anne's sign, by design). Up to 57/255,
  in at most 0.6% of a file's damage pixels; all 52 town centers, the
  settlements, the granary and the other 10 mills are exact. Not fixed yet
  (needs the converter fix of section 6 and a rebuild of the 29 files).
- **Macedonian and Thracian panels:** confirmed: in ui v3 their
  command panels, selection panel and map panel are pixel copies of the
  Greek ones; the game's differ (30,000-198,000 pixels each). Not fixed yet.
- **Minimap v3:** `other2_mods.py` sets palette entries 242 (blue player) and
  129 (grey player) to the UIColors values (60,120,255) and (30,30,30) - the
  game's palette has the eight player colours at 36, 84, 129, 241, 242, 243,
  251, 252. Built on super: `output/3_terrain/grid_colours_minimap/[sempire] map 21749_Simplified
  Minimap Colors v3`; it differs from v2 only in those two entries and its
  description. To install in place of v2.
- **Janissary:** the 1-frame fix of `f2591df` is fine; the problem is the
  resync itself (`bd54487`): his attack list `synced(30, 30, 5, 12)` puts the
  hero's frames about 7 frames behind, where the earlier `SAME_30` matched
  within 1-3 frames (silhouette check). Kotyan and Girgen were resynced from
  hand-tuned 2022 lists although the game had not changed for them (the
  2022 data had the same offsets); whether that looks better can only be
  judged in the game. Not changed yet.
- **Janissary, fixed (2026-12-03, later):** `unit_conversions.py` gives his
  attack `SAME_30` again (frame for frame, as the earlier mod); rebuilt on
  super. The new `u_arc_janissary_attackA_x2.sld` equals the earlier-attacks
  version byte for byte; his other four files are unchanged. Both mod
  folders in `output/` were put together again; against the installed copy
  only this one file differs. Kotyan and Girgen left as they are.
- **Previews:** `output/1_interface/ui_mod/macedonian_thracian_panels_preview.png` (v3 now =
  Greek art, against the game's own Macedonian and Thracian art at 128/255,
  cut like the others, minimap marks kept) and
  `output/4_units_animals/priests/priest_sunbeam_mod/cart_monk_crook_preview.png` / `..._30px.png`:
  the v3 sun's border covers the top of the cart monk's crook in every frame
  (up to about 280 pixels of it); 20 px higher still covers 27-41, 30 px
  higher 0-18. Nothing built from them yet.
- **Mill damage masks, fixed (2026-12-03, later):** the smx-converter
  (`smxconv/sld.py`: `_same_damage`, `_encode_damage`; test
  `test_damage_block_drawn_past_the_picture_is_kept`, 64 tests pass) now
  judges a stored damage block only where the picture is drawn. The mills
  and folwarks were rebuilt on super with it (`buildings_farms.py`,
  `mill_foundation.py`): all 43 now have the game's damage layer exactly
  (`damage_masks_after_fix.txt`); the 29 affected files and the foundation
  changed, the other 14 came out byte for byte as before. In `output/`; the
  installed mill mod differs in those 30 files until it is copied in.
- **Cart monk's sun:** the user does not mind the crook touching the sun
  (2026-12-03): no change.
- **Installed (2026-12-03, at the user's "copy now the fixed mods"):** with
  the game closed, 48 files copied into `mods\local` (11 `info.json`, the 2
  Puru town centers, the janissary's attack, 30 mill files, and Minimap v3 as
  a new folder), each checked by SHA-1; the replaced files were backed up in
  the session's scratchpad. `audit_installed.py` afterwards: all 40 installed
  `[sempire]` mods equal their builds, every `info.json` parses.
  `mod-status.json` was not changed: Minimap v3 is not in the list yet (the
  game adds it at the end), so v2 (18) and v1 (64) still win over it until
  they are switched off.
- **Old versions removed by the user (2026-12-03):** Minimap v2 and the local
  v1s of Minimap, GABES and the grid are gone from `mods\local` (their builds
  and inputs stay in `output/` and `input_data/`); their entries 18, 64, 65,
  66 are still in `mod-status.json` until the game drops them. Minimap v3 has
  no other mod carrying its files, so it takes effect once the game adds it.
  The subscribed Clear Villager Creation Sound (63) is still on and adds
  nothing (its v2 is 55).
