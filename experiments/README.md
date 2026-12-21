# Experiments

One-off scripts written while building and checking mods, kept so the
experiments can be run again. They are not part of the `mandala` library or
its `scripts/`; each answered one question at the time. They were written on
super in `~/intel/scratch` and `~/intel/aoe2-mods-ai/scratch_stew` and moved
here on 2026-12-03, when super was tidied. Their output pictures and data
were not kept: the scripts make them again.

Each folder is `<date>_<topic>`. The only change made to the scripts when they
were moved: paths that pointed at `~/intel/scratch` or `scratch_stew` now point
at their folder here (`~/intel/aoe2-mods-ai/new_mandala/experiments/<folder>`
on super).

## Running one again

They were run on super, with the project's environment
(`new_mandala/mandala/.venv`), and they read files from the mirror
(`~/intel/aoe2-mods-ai/new_mandala/input`, `output`). Super keeps only the
code, so first push this folder (the push command in `../AGENTS.md` includes
`new_mandala/experiments`) and the input folders named below. Bulky data a
script makes stays in a subfolder of its experiment folder: delete it there
once you are done.

```bash
ssh super 'cd ~/intel/aoe2-mods-ai/new_mandala/mandala && .venv/bin/python ../experiments/<folder>/<script>.py [arguments]'
```

---

## 2026-12-01_villager_event

Rebuilding the Villager Event mods (Herdable Stew, Boar Banquet, Boxer
Villagers) on the game's own SLD files; the build itself is
`mandala/scripts/villager_event_mods.py` (README "Villager Event mods").

Most scripts take the root of the mirror as their first argument:
`.../experiments/2026-12-01_villager_event/<script>.py ~/intel/aoe2-mods-ai`.
They need `input/game/17_villager_event` (the mods, the 2024 SLDs and `game/` with the
game's files and `empires2_x2_p1.dat`), `output/17_villager_event` and
`smx-converter`.

| Script | Question | What it found |
|---|---|---|
| `previews.py`, `sheet.py` | Preview and contact sheets: game / 2024 SLD / rebuilt, laid on the anchor (`sheet.py out.png "frames" files...`) | - |
| `verify.py` | Every output file against its sources: game frames exact, mod frames as the mod has them | all 84 files passed (first build) |
| `why.py` | Which layers differ, for frames that should equal the game's (`why.py ROOT a_herd_buffalo_deathA_x2.sld`) | - |
| `shadows.py`, `shadow_pics.py`, `shadow_rows.py`, `shadow_bytes.py`, `shadow_variant.py`, `shadow_truth.py` | Why the SMX shadows read wrong | the mods write empty shadow rows without an end byte; fixed in smx-converter (`_read_rows`, commit f33ea2f). About 2% of shadow pixels stay missing at row ends: the mod's own writing error |
| `denoise_test.py` | Does smoothing the SMX palette noise bring the pictures closer to the game's true colour? | no: difference 8.85 as built, 9.1-12.9 with blurs, 8.6 with an edge-preserving filter (3%, not worth it). The SMX lost the fine shading |
| `vil_attacks.py`, `vil_tasks.py` | Do lumberjacks, shepherds etc. fight as themselves? (combat task, action type 7, in the data) | no: they switch to the plain villager, whose generic attack the boxers replace; hunters keep their spear for hunting |
| `boxer_official.py`, `boxer_quality.py`, `boxer_tone.py`, `boxer_zoom.py` | The official SLD Boxer Villagers (60285) against the game, my rebuild and the 2024 SLD | the same animation (outlines agree 99.7% at x2), made from the original renders (skin red-minus-green 51, game 49, SMX-based 37-41): used as it is |
| `official_food.py`, `official_map.py`, `official_align.py` | The official Herdable Stew (60286) and Boar Banquet (60287) against the game's files | stew = the game's death frames with the pot as each direction's last frame; the official goat and goose decays have one extra leading frame (dropped in the build); the official boar shows the platter in all death frames (the build keeps the falling boar) |
| `verify_official.py` | The rebuilt stew and banquet, frame by frame, against the game's and the official files | every frame matched, nothing re-encoded |
| `boar_units.py`, `boar_units2.py`, `boar_units3.py` | Which units use the boar's death (2454) and decay (2456) graphics | tapir and javelina too: they got the platter |
| `boar_preview.py` | Animated previews of the boar's death: rebuilt above official | went to `output/17_villager_event/previews` |
| `ve_rebuild.sh` | Rebuild the three mods and list which output files changed | - |

## 2026-12-02_relic_sun_and_sunbeam

The relic icon propositions and the "[sempire] priests with relic sunbeam"
mod (`mandala/scripts/relic_icon_propositions.py`, `priest_sunbeam_mod.py`).
They need `input/game/04_priests/carry_2022` (your movie `AoE2DE_s_yL8Tb12RUt.gif` and
the carry files), `output/04_priests/relic_icons` (its `measure_motion.py` is imported),
`output/04_priests/icons`, `output/04_priests/priest_sunbeam_mod`, and for the official frames
`dds/dds-original-mods` (not in the push: copy it by hand).

| Script | Question | What it found |
|---|---|---|
| `check_relic.py` | The review agent's relic icons 10-12 against 6 and the input, from the SLDs | - |
| `movie_shape.py`, `movie_radial.py` | Shape and reach of the relic's sun and the monk's icon in your movie | used for propositions 13-15 |
| `compare_movie.py` | The sun from the movie beside 13, 14 and 15, at the movie's zoom and the usual one | - |
| `try_looks.py` | First pictures of 14 and 15 with a few settings | - |
| `try_nobeam.py` | Proposition 5 with and without its beam of light | the beam's top left a bulge: `SOLID = 0.9` removes it |
| `check_mod.py` | Checks of the built sunbeam mod from its files | carriers changed only in the icon, the rest identical to `output/04_priests/icons` |
| `check_official.py` | The Saracen sample from the official frames against the glow mod's | loop restart 3.1 against largest step 3.0: the official glow hides the loop-end step; the mod was rebuilt from the official frames |
| `wobble.py` | What makes the sun wobble, and how steady smoothed variants are | the rays' shimmer made jumpy by 1-bit pixels and the rim; averaging over +-8 frames: usual step 2.2 -> 1.0, restart jump gone (v2, `SMOOTH = 8`) |
| `rim_preview.py` | Thicker player-colour rims drawn over the Saracen monk's frames, without SLDs (writes `output/04_priests/priest_sunbeam_mod/rim_preview`) | you chose a round 8 px rim (v3) |
| `v3check.txt` | The check report of v3 | 95 SLDs; 63 non-carriers identical to `output/04_priests/icons`; nothing changed outside the icon |

## 2026-12-02_grid_review

The review of the terrain grid mod (17205 "0xDB Ten Five One Grid") and its
Grid v2 (`mandala/scripts/other2_mods.py`, README "Terrain grid, player colours,
minimap colours"). They need `input/grid_review/game/2x` (the game's
terrain textures, from `resources/_common/terrain/textures/2x`) and
the grid mods: 17205 and 17248 in `input/mods_others`, the [sempire] one in
`input/mods_mine`.

| Script | Question | What it found |
|---|---|---|
| `grid_check.py` | Art under the grid against today's textures, the grid lines' profile, the dark snow add-on's darkening (small PNGs into this folder) | - |
| `grid_fit.py`, `grid_fit2.py`, `grid_fit3.py` | Fit the grid: line colour, opacity, widths, crossings | colour (56, 60, 175) at 0.25 opacity, lines 16/8/4 px at 2048, crossings = the maximum; matches the author within 2.4-3.9 levels |
| `yellowness.py` | Colour, brightness and yellowness of every game terrain | the "no bright sand" rule: hue 25-50, brightness >= 140, saturation >= 0.25 |

## 2026-12-02_mangonel_check

Was the installed mangonel (`mods\local\[sempire] manadala mango`) the
current build? Checked while comparing every installed mod with its build
(`output/30_mod_map/MODS.md`).

Before a run: copy the installed `u_sie_mangonel_{idleA,walkA,attackA}_x2.sld`
into `game/` here; it also needs `output/01_mangonel` (the 29 November build) and
`input/game/01_mangonel/org` (the game's own mangonel). `check_mango.py` builds
`fresh/` with today's code and reads all four into SLX projects in `slx/`
(about 1 GB together); `mango_magnitude.py` and `mango_picture.py` read those.
Delete `game/`, `fresh/` and `slx/` afterwards.

What it found: the ring was identical, and all differences lay on the mangonel
itself - the installed files were an older build. The current build was
copied into the mod on 2026-12-02.

| Script | Question |
|---|---|
| `check_mango.py` | Installed against a fresh build and the 29 Nov build, frame by frame; do the differences lie on the ring or on the unit? |
| `mango_magnitude.py` | How large are the unit differences, and does the fresh build equal the game's own unit? |
| `mango_picture.py` | Idle frame 1: game's own / installed / today's / where they differ (`mangonel_idle_compare.png`) |

## 2026-12-03_sunbeam5_rebuild

Which build of relic icon proposition 5 is the proper one? Two builds of
`output/04_priests/relic_icons/5_sunbeam/u_monk_west_carry{idle,walk}A_x2.sld` existed:
30 November (on the PC) and 1 December (on super, found when super was tidied).
`rebuild_and_compare.py` builds 5 again with today's
`relic_icon_propositions.py` into `build/` (never into `output/04_priests/relic_icons`)
and compares the three, frame by frame. Before a run: push
`input/game/04_priests/carry_2022/*.sld`, `input/mods_mine/[sempire] relic glow sun light`
and the PC's two SLDs into `pc_2026-11-30/` here; delete `build/` and
`pc_2026-11-30/` afterwards.

What it found: today's code makes the 1 December build, byte for byte (also
propositions 1-4: all 128 pictures and SLDs of that run, checked against their
MD5s). The 30 November build differs in one pixel of the icon's picture 7 of
60: a pixel at the sun's upper right edge is player blue there and gold now.
The SLD stores pictures in 4 x 4 blocks, so in the files that one pixel moves
the colours of its block a little: 10 pixels in frame 7 of every direction.
`sun_frame7_compare.png` shows the sun of frame 7 in both, the block marked;
`spot_*.png` the block enlarged. The script was not in git until 2 December,
so what changed between the two days is not recorded.

`recreate_30_november.py` makes the 30 November build again: today's code with
that one pixel put back (picture 7, x 93, y 49 of the cut icon, player blue),
into `build_30nov/`. Checked 2026-12-03: both SLDs byte for byte the 30
November files (it says so when it runs), and every picture of the folder pixel
for pixel; only the preview GIFs differ, as the PC's are from the 1 December
run. 10 s on super. So the 30 November variant needs no copy kept.

## 2026-12-02_game_program_search

Does the game still load the control group number pictures (`groupnum`), the
ones "Improved Control Group Numbers" (3526) replaces? A static search of the
game program for references to the `groupnum` string and its loader.

**The answer it gave was wrong:** it found no calls and I concluded the game
draws the numbers itself, but you said the mod works in the game (2026-12-02).
"No references found" in `AoE2DE_s.exe` is no proof; the numbers may be drawn
through a DLL or an indirect call.

Searched build: `AoE2DE_s.exe` of 2026-12-02, 72,176,952 bytes, MD5
`affb19f03ca96965abf9e56775cab688`. A game update moves the addresses, so
compare the program's MD5 before reusing any address.

Before a run: copy `AoE2DE_s.exe` from the game folder into this folder and
make an environment here with `pefile`, `capstone` and `numpy`
(`~/.local/bin/uv venv venv && ~/.local/bin/uv pip install --python venv pefile capstone numpy`),
then run the scripts from this folder with `venv/bin/python`. Delete the
program copy and `venv/` afterwards.

| Script | What it does |
|---|---|
| `xref.py` | Finds the `groupnum` string and every RIP-relative instruction that points at it |
| `disasm_at.py VA[:before:after] ...` | Disassembles the function holding an address (from `.pdata`), lines around it |
| `callers.py TARGET_VA [lines_before]` | Every direct call to a function, with the instructions before it |
| `uses_bb8.py` | The function that loads `groupnum` keeps the picture at `[object + 0xbb8]`; this lists every function reading that field, those that divide by 10 (two-digit numbers) first |

## 2026-12-03_mod_audit

A read-only check of every mod in the game's mods folder, written for the
audit in `../MODS_AUDIT.md`. Unlike the others it runs **on this PC**: the
game and the installed mods are not on super, and it reads only file headers
(1-2 minutes). It writes nothing but its report.

```powershell
cd new_mandala\mandala
.venv\Scripts\python.exe ..\experiments\2026-12-03_mod_audit\audit_installed.py > ..\experiments\2026-12-03_mod_audit\report.txt
```

`report.txt` beside it is the run of 2026-12-03. It covers: mod-status.json
entries without a folder and loose items in the mods folder; for every mod,
which files replace a game file, are new, or sit in side folders the game
never reads, and which files a mod loses to another one higher in the list;
every SLD of a `[sempire]` mod walked to its last byte, its frame count
against the game's own file and the data file, frames wider than 4096 px, and
whether its anchor moved by a multiple of 4 px against the game's file (if
not, the 4x4 blocks were cut anew - expected for scaled sprites and for
pictures that come from another file, a blur bug otherwise); particle
textures; info.json files the game has broken; the newest file of the game's
install; and every build in `output/` against its installed copy, with
`mandala/scripts/mod_map.py`'s own comparison (imported, so `output/30_mod_map/MODS.md`
is not rewritten).

Added the same day, after the audit: `damage_masks.py` (on super: which built
farm buildings have a damage layer that differs from the game's; its run is
`damage_masks.txt`: 29 mills and folwarks plus the mill foundation's sign),
`preview_own_panels.py` (on this PC: the Macedonian and Thracian panels of ui
v3 against panels made from the game's own art; writes
`output/16_ui_mod/macedonian_thracian_panels_preview.png`) and `preview_cart_monk.py`
(on super: how much of the cart monk's crook the v3 sun covers, and the sun
moved up; pictures in `output/04_priests/priest_sunbeam_mod/cart_monk_crook_preview*.png`).

## 2026-12-03_tc_ring_quarters

Versions 11 to 14 of the Dark Age town center's range rings
(`output/02_town_center_dark`, see `TC_DARK_VERSIONS.md` there): in 11 the left
half of the rings split like the right one, its upper quarter put into
`main`; in 12 the same `main`, and the parts overlapping as far as they can;
in 13 each part a quarter and 45 degrees more at either end, cut to fit, so
that the parts overlap around the places they meet; in 14 the same with
`front` moved to the middle of the bottom. The build is
`mandala/scripts/town_center_ring_halves.py`.

| Script | Where | What it answers |
|--------|-------|-----------------|
| `tc_annexes.py [dat]` | this PC (reads the game's `empires2_x2_p1.dat`) | Where the game puts the four parts: the town center itself shows `back`, `main`/`center`/`front` are annexes 96 px above, 48 px below and 96 px below it (x2), and each part's graphic draws its sprite moved back by as much, so all four share one anchor but are dropped by where they stand |
| `check_ring_parts.py ROOT [11\|12\|13\|14]` | super (needs version 10's SLD files, and those of the version compared with: 11 for 12, 13 for 14, in `output/02_town_center_dark` in the mirror) | Version 11 to 14 against whole rings and earlier versions: frame widths within 4092, each part holding exactly its share of the rings (disjoint in 11, overlapping in 12; in 13 and 14 all of its arc between the columns it is cut at, which are printed) and together exactly the three rings, `main` holding version 10's `main` unchanged, the dotted ring cut in gaps, the files that should equal an earlier version's byte for byte. Writes `out/parts.png` (the rings coloured by part, white where two hold them); delete `out/` afterwards |
| `preview_parts.py VERSION_FOLDER OUT_FOLDER [MAP]` | this PC or super (four SLD files, some seconds) | Pictures of a version's four sprites, each alone and all together, on one canvas around their shared anchor, a quarter of the size, with each sprite's frame outlined, and `sheet.png` with all of them (first the `parts.png` of `check_ring_parts.py`, if given as a third argument). The `preview` folders of versions 11 to 14 in `output/02_town_center_dark` were made so, on super |

```bash
ssh super 'cd ~/intel/aoe2-mods-ai/new_mandala/mandala && .venv/bin/python ../experiments/2026-12-03_tc_ring_quarters/check_ring_parts.py ~/intel/aoe2-mods-ai 14'
```

Runs of 2026-12-03: versions 11 to 14, no problem.

## 2026-12-03_animal_icons_check

Checks of the animals' icons (`mandala/scripts/unit_icons.py`, the stand-ins of
`stand_in_animals.py`, the golden sheep of `golden_sheep_icons.py`): each
result against the file it was made from. Run after the build, on super, from
the `mandala` folder; they need the input the build read (`input/game/05_animals`,
the two official animal mods of `input/mods_official`) and its results (`output/05_animals/icons`,
`output/05_animals/stand_ins`) in the mirror.

| Script | What it answers |
|--------|-----------------|
| `check_icons.py GROUP ...` | Per frame of every animation of the groups: every pixel of the icon there, in its colours, not in player colour; the animal's shape the same; nothing changed away from the icon. Against the game's file for groups drawn on it as it is; for groups packed anew (scaled, ringed) its colour tolerance is too strict - use `check_without_icon.py` for those |
| `check_icons.py stand-ins` | The same for the reindeer, Alfred (against his retimed files) and the golden sheep; their dying and dead files must be the same bytes as the files they are copied from |
| `check_without_icon.py GROUP` | A group packed anew (`unlurable`, `herd-chickens`) against the same operations without the icon, written to `without_icon/` here and deleted afterwards: away from the icon not one pixel may differ |
| `check_ring_chickens.py` | The herded chickens against `chicken_rings.py`'s ring-only chickens in `output/05_animals/chickens` (its `check` is also what `check_without_icon.py` compares with) |

```bash
ssh super 'cd ~/intel/aoe2-mods-ai/new_mandala/mandala && .venv/bin/python ../experiments/2026-12-03_animal_icons_check/check_icons.py herdables cows'
```

Runs of 2026-11-30 to 2026-12-03 (from `/tmp` until super was tidied): every
group and the stand-ins after each change of the icons, no problem.

## 2026-12-04_event_mods_smx_sld

The official event mods (SLD, in `input/mods_official/<event>/official`)
against the older copies of the same mods (SMX, in `<event>/zetnus`), and both
against the game's files of today. The scripts read `input/mods_official`,
`smx-converter` and `data/game` here; the pictures and tables they make go to
`data/` here. Kept in git: the tables of the runs of 2026-12-04
(`data/*.txt`). Not kept, the scripts make them again: `game_listing.txt`,
`game_wanted.txt`, `data/compare.json`, the game's files (`data/game`,
1.4 GB) and the pictures (`data/sheets`). On super `data/` and
`input/mods_official` were deleted when the review was done (2026-12-04):
push the mods and the game's files again before a rerun.

| Script | Question | What it does |
|--------|----------|--------------|
| `game_files.py` (on the PC) | Which of the game's graphics do the event mods replace? | Writes `game_listing.txt` (every file of the game's graphics folder) and `game_wanted.txt` (the replaced files and the other files of the same unit: 718 files, 1.4 GB). Copy those to super: `cd <game graphics folder> && tar -cf - -T game_wanted.txt \| ssh super 'tar -xf - -C ~/intel/aoe2-mods-ai/new_mandala/experiments/2026-12-04_event_mods_smx_sld/data/game'` |
| `compare.py [workers]` | How does each SLD file differ from its SMX twin? | Pairs the mods of the two sides by file names and compares every file both have in different formats, frame by frame: frame counts (SMX, SLD, game), overlap of the pictures on the anchor, colour, position, shadow, player colour. Writes `data/compare.json` and `data/compare.txt` (one line per file, with flags explained in the script). 566 files in 20 s on super |
| `sheet.py STEM [--event ..] [--frames ..] [--fraction]` | What do the frames look like? | One picture: a row per file of that name in the event mods plus the game's, a column per frame, on grass, on the anchor. Goes to `data/sheets/` |
| `bosso_knight.py` | Can the game's own Roger Bosso files replace the knight as they are? | Yes: the same frames per direction as the knight in every animation, and Zetnus's SMX (40344) is those frames one to one. The hero's idleA is the knight's idleC motion and his idleB the knight's idleA; he has nothing for the knight's idleB. Needs the hero's files and `empires2_x2_p1.dat` in `data/game` |
| `knight_idles_2022.py [2022 folder] [game graphics]` | Did the game rename the knight's idle files after 2022? (The knight skins have their two idles the other way round against today's knight.) | No. With the game's SMX files of July 2022 for the knight and the hero (26 files the user had; not kept, the result is also in `input/mods_official/2021_07_Lords_of_the_West/about_roger_bosso.txt`): the knight had idleA, idleB and idleC then, each the same motion as today's file of that name (overlap 0.998-0.999), and the hero's idleA already matched the knight's idleC (0.94) and his idleB the knight's idleA (0.95). So the skins were made that way; nothing moved under them since. Attack, death, decay and walk are unchanged too. Ran on the PC (1 minute), super being unreachable |
| `boar_relatives.py` | Do the javelina and the tapir use the boar's death and decay graphics? | Half: each dies with its own death graphic (Javelina (Death) 11341, Tapir (Death) 13905), but all three leave the same corpse, unit 356 BOARX_D, whose graphic is Boar (Decay) 2456. So a boar mod changes their corpse, not their fall. This corrects the 2026-12-01 note above ("tapir and javelina too") |
| `tree_sizes.py` | Winter 2019: are all of DayCrayfish's trees half size? | Yes: all 68 tree files both mods have, height 0.49-0.50 and width 0.48-0.50 of the official ones |
| `dat_check.py [event]` | Does every official sprite file have the frame layout today's game wants, and which files of the same unit does a mod not replace? | Writes `data/dat_check.txt`. Of 782 files, 60 are flagged LAYOUT: the bugs the agents found (bombard decay, snow man-at-arms idle, queen deaths, ram idle, goat and goose decay), the forage bushes at 33% and 66% (4 frames where the data file says 7: the game's own files are the same) and Hrimfaxi's decay (721 frames, but the first 480 are laid out as the game wants: harmless). 17 s on super |
| `nonsprite_vs_game.py` (on the PC) | Do the mods' particle, lighting, terrain, sound and menu files still fit the game's files? | Writes `data/nonsprite_vs_game.txt`. Found: Gunpowder Tracer FX is byte for byte the game's file; the Star Age water definition and the Winter 2019 lighting file are older, shorter lists than the game's (4 of 21 water types, 5 of 19 lighting types); 28 particle files lack settings the game's files have since gained |
| `installed_mods_check.py` (on the PC; uses `nonsprite_check.py`) | Are the defects found in the event mods fixed in the mods installed in the game? | 2026-12-04: fixed in the installed ones - ram idle 16 frames, bombard decay 320, Boar Banquet falls (705 of 721 frames are the game's), stew goat and goose decay 960 frames, laser spear turns with the game's. Not fixed: the two subscribed official particle mods (Calculating Research FX, Research Complete Confetti FX) lack the game's newer settings; so do three of the user's own particle mods |
| `A_*`, `B_*`, `C_*`, `D_*` | - | Scripts the four review agents wrote for their batches of events |

```bash
ssh super 'cd ~/intel/aoe2-mods-ai/new_mandala/mandala && .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/compare.py 24'
ssh super 'cd ~/intel/aoe2-mods-ai/new_mandala/mandala && .venv/bin/python ../experiments/2026-12-04_event_mods_smx_sld/sheet.py a_hunt_boar_deathA_x2 --range 0:30:5'
```

The pictures fetched to the PC are in `output/31_event_mods/`. What is in
`input/mods_official`, folder by folder, is written down in
`../EVENT_MODS.md` (by `mandala/scripts/event_mods_structure.py`).

## 2026-12-04_data_layout

The data folders put in order, in four steps on 2026-12-04 and 05, all on the
PC (the data is only there), all by renames on the same drive: nothing was
copied, deleted or overwritten, and every step was checked by a hash list of
every file before and after.

1. `input_data` (46 folders named as they arrived) and `output` (49, and 25
   loose files) sorted into `<group>/<topic>`, the same on both sides, the
   groups those of the game's mod list: `move_data.py`, 120 moves.
2. `input_data` renamed `input`.
3. The groups taken out again and the mods put into lists of their own, the
   user finding step 1 "too nested": `flatten_data.py`, 115 moves. `input` is
   now `mods_others`, `mods_mine`, `mods_official`, `game/<topic>` and
   `duplicates`; `output` is `<topic>`. `../DATA.md` describes the result.
4. Every topic numbered in the order it was developed, `01_mangonel` to
   `31_event_mods`, the same number in `output` and in `input/game` (the user:
   "add number based what was chronologically developed"; "both, same numbers,
   but do not add numbers for input original mods"): `number_topics.py`, 54
   renames. A new topic takes the next number.

| Script | What it does |
|--------|--------------|
| `move_data.py` | Step 1 and 2: the table of moves. Without arguments a dry run (is every source there, would two things land on one name, is anything left out, how long do the paths get); `--go` moves and writes `data/moves.tsv`; `--undo` takes the moves of that log back |
| `flatten_data.py` | Step 3, the same way: the table is played through on a list of today's paths first; log `data/moves_flat.tsv`. Undo step 3 before step 1 |
| `manifest.py FOLDER LIST [subfolders]` | A list of every file under a folder: hash, size, path; empty folders too |
| `compare_manifests.py A B [--moves LOG] [--ignore PREFIX]` | Two such lists against each other, the first one's paths rewritten by the moves if given |
| `rewrite_paths.py [--write] FILES...` | Step 1 and 2: the old paths in scripts and documents rewritten to the new ones (as text and as parts of a Python path), and a list of what needs a look by hand |
| `rewrite_flat.py [--write] FILES...` | Step 3: the same from `<group>/<topic>` to the flat layout; official mods whose copies went to `duplicates` are named where the scripts read them now |
| `path_constants.py` | Every data path the scripts of `mandala/scripts` name and whether it exists; `--compare before after` |
| `mod_names.py` | Every mod a script names by its folder name alone: is it in a folder the script reads? |
| `topic_dates.py [input]` | Step 4: the oldest files of every topic of `output` (or `input/game`), by creation time: when the topic was started |
| `number_topics.py` | Step 4: the topics in their order, with the earliest sign of each; a dry run without arguments, `--go` renames and writes `data/moves_numbers.tsv`, `--undo` takes it back |
| `rewrite_numbers.py [--write] FILES...` | Step 4: `output/<topic>` and `input/game/<topic>` in scripts and documents rewritten to the numbered names, and a list of what needs a look by hand (the tables of `mod_map.py` and `unit_icons.py` hold paths below `output` without naming it) |
| `path_lengths.py [--add N]` | The longest path under every data folder and the room left to 259 characters, also as if every name grew by N: run it before a folder gets a longer name or another level |

What they found and did:

* The user's copy of the whole project on another drive (made before step 1)
  against the original: 245,069 files and empty folders, all the same.
* Each step, before against after through its log: 222,655 entries (step 3:
  222,654, one report having been written anew in between; step 4: 222,655),
  each at its new path with the same content.
* The scripts: every path setting exists after each step as before (one did
  not exist before either: `old_mods_review.py`'s `game` folder, which its
  `collect` makes); `unit_icons.py`'s and `buildings_farms.py`'s groups find
  the same number of files; 228 unit tests pass; `mod_map.py` finds all 41
  installed mods the same as their builds.
* Path lengths: Windows long paths are off on the PC. Before step 1 three
  paths passed 259 characters; after step 1, 20 (it would have been 89 with
  the group named `3_terrain_colours_minimap` as first planned, so it became
  `3_terrain`); after step 2, 15; after step 3, none (the longest is 258).
  `Path.rglob` skips such files silently, so `ui_mod.py` walks with the
  long-path prefix since step 1.
* Step 3 parked 119 mod folders in `input/duplicates`: copies of official and
  Zetnus mods that also lie in `input/mods_official`, and one second copy of
  Better Civ Emblems. Compared with their twins: 99 identical file for file,
  22 differ only in `CacheStatus` in `info.json` (the game's own bookkeeping).
  The scripts that read such a copy read the twin in `mods_official` now
  (`animal_mod.py`, `golden_sheep_icons.py`, `stand_in_animals.py`,
  `villager_event_mods.py`, `official_mods_fixed.py`, the laser arrow scripts,
  `official_mods_review.py`); `official_mods_fixed.py collect` no longer
  copies the four mods from the game's folder.

* Step 4's order is the earliest sign of each topic: the oldest file in its
  output folder or the first commit of its script, whichever is earlier. The
  two agree but for three places, which are a call: priests before animals
  (the same run of `unit_icons.py`), `particle_mods` before `short_walls`
  (its script was committed at 15:03 on 30 November, its oldest files that
  survived are a rebuild of 19:15) and `mod_map` by its script, not by the
  progress slides filed in its folder that morning. The three characters of
  the number fit everywhere: `output/14_short_walls` keeps 20 characters of
  room, the tightest. `mods_mine` has room for one character only, so the
  folders at the top of `input` cannot take a prefix as they are named.

Kept in git: the scripts and the three logs of moves. Not kept: the hash lists
(`data/*.tsv`, 30 MB each). Not rewritten: the reports earlier experiments
wrote (`*.txt`, `compare.json`) and the notes inside the data folders
(`TC_DARK_VERSIONS.md`, `RELIC_ICONS.md` and others): they name the folders
as they were when they were written; the three logs map old to new.

## 2026-12-13_sld_previous_frame

Why the windmills of the mill mod drag trails of their sails behind them
(the user saw "shades" on rotating mills from the Feudal Age on). A layer with
flag 0x80 takes the blocks it does not store from another frame. The
smx-converter takes them from the frame before; the game's files are written
against the last frame that stands on its own (flag not set; in a mill that is
frame 0). Read the converter's way, the sails of every earlier frame stay.
Evidence: the number of stored blocks per frame falls back to almost nothing
on the frame that repeats frame 0 (`layer_flags.py`), and read against frame 0
the picture is clean (`west_mill_age2_two_ways.png`: top row the converter,
bottom row against frame 0; frames 10, 30, 60, 89). Not fixed yet.

* `layer_flags.py <sld>`: every frame's layer boxes, flags and block counts.
* `two_ways_picture.py <sld> <png> <frames...>`: the picture above.
* `two_ways_count.py <sld or pattern> ...`: in how many frames and pixels the
  two readings differ (main and shadow layer). West mill: all but the first;
  a monk's idle: about 30 pixels a frame.
* `chained_frames_scan.py <folder>`: the files where the two readings can
  differ at all (a flagged frame after a flagged frame), by topic folder.

Fixed the same day in `smx-converter/smxconv/sld.py` (`read_sld`: each layer
builds on the last frame that stores it whole), with a three-frame test. First
rebuild, on super: `output/03_building_farms/mill/b_orie_mill_age2_x2.sld`
(picture = the game's in all 90 frames). `b_orie_mill_age2_x2.before_fix.sld`
is the build from before, `orie_mill_age2_before_after.png` shows both
(top: before; frames 20, 60, 88). The other mills, the folwarks and every
other mod built from flagged frames are not rebuilt yet.

Units too (same day): `click_mask_oracle.py <sld or pattern> ...` settles
which reading is right. Every frame stores a click mask of its true outline;
the mask made from the last-whole reading equals the stored one in every
flagged frame (west mill 90 of 90, sheep idle 942 of 942, Alfred idle 902 of
902), the frame-before reading in 1, 606 and 483. `worst_frame_picture.py
<sld> <png>` draws the frame where the readings differ most, old | new |
differing pixels in red (`sheep_idle_worst_frame.png`: the body is patchy in
the old reading). Units differ far less than mills: sheep idle a median of 49
pixels a frame of about 1500, mostly colours inside the body; walk, attack and
death animations in few frames; the warrior priest's files use no flag at all.

Which installed mods carry the old reading (same day, on super, 35 s):
`check_mods.py list` pairs every SLD of the "[sempire]" mods with the game's
file of the same name where the readings can differ (557 pairs,
`data/list.tsv`); `pack_for_super.py` sends them as a tar stream;
`check_mods.py check` counts, over the pixels where the readings differ,
whether the mod has the old or the new one (`mods_report.tsv`);
`summarise.py mods_report.tsv` sums it by mod. Clearly old: the mill mod (all
mills but the rebuilt orie Feudal one, the folwarks), animal icons v4 (62
files), manadala mango (2), priests v3 (15), Boar Banquet (6), Herdable Stew
(19), one foundation (siege workshop), 8 short wall files (a few pixels).
The check cannot tell where a mod shows another picture under the game's
name (units as heroes, the Mameluke mods, laser arrows, the official skins):
those need their real sources. The 4.9 GB of copies on super were deleted.

The whole mill mod rebuilt the same day on super (`rebuild_mills.log`: 43
buildings, 4646 frames, 121 s): 36 mills into `output/03_building_farms/mill`,
the folwarks, settlements and the granary into `mill_other`. `verify_build.py
<game folder> <built folder>` reads both with the fixed reading and counts the
pixels where the build's picture is not the game's: none in all 43. Fetched
SLD files only, checksums equal to super's; the run's files on super deleted.

All the other SLD mods rebuilt the same day on super (`rebuild_all.sh`, 17
steps, about 13 minutes; `logs/`): mangonel, unit icons (priests and
animals), stand-ins, animal icons v4, priests v3, the three Villager Event
mods, foundations, short walls, fish border, units as heroes, Jarl Mameluke
and mule cart, laser arrows v3 and v4, the official skins. The whole `input`
(14 GB) and `dds/dds-original-mods/94225_...` (the priest mod's sun) went to
super for it and were deleted there afterwards, with the outputs; kept on
super: `input/game/32-34_*` and `output/33_ismail_on_savar` (not this run's).
2,892 SLD files fetched into `output`, checksums equal. Shah Ismail as
Mameluke remade from the rebuilt `06_mameluke` elite files (unchanged);
astra's Ismail on Savar Horse left alone.

`compare_builds.py <mods\local> <output> <report.tsv> [processes [mod]]`:
every SLD of an installed mod against the rebuilt file of that name
(`rebuild_report.tsv`, `rebuild_report_foundations.tsv`). 244 files differ in
their picture: units as heroes 67, animal icons 68, Herdable Stew 41, Boar
Banquet 20, short walls 16, priests 15, Festive Spearman 6, Jarl Mameluke 3,
laser arrows 3, mangonel 2, foundations 2 (siege workshop, castle), fish 1.
Where `mods_report.tsv` had a clear count the change is that count exactly
(mangonel walk 130,053 pixels, komodo idle 56,264, Asian monk idle 17,193).
Unchanged: Boxer Villagers, Golden Bombard Cannons, Gbeto to Yodit, Colorful
Siege Ram, Shah Ismail. The foundation script writes its mod as "... (with
Player Color) - farms"; the 18 changed files were copied into the output's
"... (with Player Colors) regenerated" folder, the name installed. Nothing
installed in the game.

Ismail on Savar Horse as Elite Mameluke (astra's `ismail_savar.py`) rebuilt
too, at the user's word, the same day. It needs OpenCV, which no environment
of the project has: run on super as `~/.local/bin/uv run --no-project --python
.venv/bin/python --with opencv-python-headless python scripts/ismail_savar.py`
(24 s; the project's venv is not changed). Against the installed mod: idle and
decay byte for byte the same, attack 25,027 pixels in 566 frames, death
42,921 in 245, walk 66,153 in 903. Put into `output/33_ismail_on_savar`
(`rider_swap`, its mod folder, and the "as Elite Mameluke" folder).

Installed the same day at the user's word ("yes, install but mark it as
sld_fix"): `install_fixed.py <mods\local> <output> install` copied 312 rebuilt
files into 14 installed mods (every file whose bytes differ from the build;
side folders and the mangonel's three `_old` files left alone) and put
"sld_fix 2026-12-13. " at the start of the description in the info.json of
the 15 fixed mods (those 14 and the mill mod), in the game and in the mod's
folder in output where it has one of the same name. Run without `install` it
only lists; afterwards it lists 0 files to copy.

Later the same day ("add sld_fix at the end of directory name of mod"): the
15 fixed mods' folders in `mods\local` renamed to `<name> sld_fix`, the
`Path` of their entries in the game's `mod-status.json` changed with them
(nothing else in it; the list from before kept as `mod-status - before
sld_fix folder names.json`). `compare_builds.py`, `install_fixed.py` and
`mandala/scripts/mod_map.py` look for the folder with that ending first; the
map run again says "same" for all 15.

## 2026-12-13_projectile_users

Which units shoot each projectile graphic of the game (`p_*`), to see what
Laser Beam Arrows v4 leaves as it is. `projectile_users.py` searches the data
file: the graphic's ids, the projectile units (type 60, class 11) standing
with them, then the units whose projectile or extra projectile is one of
those. A search, not a parse: small unit numbers give a few chance hits (an
archer under `p_bolt`), and the fire variants, which Chemistry swaps in by an
effect, mostly show nobody. `projectile_users.txt` is the run of that day
(VER 8.9), with the mod's own files marked.
