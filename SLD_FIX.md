# The SLD reading fix of 2026-12-13 ("sld_fix")

## What was wrong

The user saw "shades" on rotating mills from the Feudal Age on: trails of the
sails behind them. They were in the mod `[sempire] town center farms - mill`,
not in the game's own files.

An SLD file may store a frame as a difference: a layer with flag `0x80` holds
only some of its 4 x 4 pixel blocks and takes the others from another frame.
The game's files are written against **the last frame that stores that layer
whole** (flag not set). A mill stores frame 0 whole and every other frame as
its difference from frame 0.

Our reader (`smx-converter/smxconv/sld.py`, `read_sld`) took the missing
blocks from **the frame just before**. For frame 2 of a mill that means:
start from frame 1, lay frame 2's blocks over it. The blocks where the sail
was in frame 1, and which are empty in both frame 0 and frame 2, are not
stored in frame 2 - so the sail of frame 1 stayed. Every frame added one more
leftover: a fan of spokes behind the sails.

No SMX file was involved. The path was SLD -> pictures (SLX) -> SLD, and the
mistake was in the first step. The pictures were already wrong; the farm
lines were drawn on them and the result was written back as whole frames, so
the trails became real pixels of the mod's files.

## How we know the new reading is right

* **Block counts.** A mill's last frame repeats frame 0 and stores 1,027
  blocks; the frames between store 4,000 to 6,000. That fits differences from
  frame 0, not from the frame before.
* **The stored click mask.** Every frame also stores a click mask, the outline
  of its true picture. The outline of the new reading equals the stored mask
  in every flagged frame tested (West European Feudal mill 90 of 90, sheep
  idle 942 of 942, Alfred the alpaca idle 902 of 902). The old reading: 1,
  606 and 483.
* **The result.** Read the new way, a mill has no trails and its last frame
  has exactly the pixels of frame 0.

## Why it was not caught earlier

The converter's test of SLD -> pictures -> SLD compared the converter with
itself: read with the wrong rule, written, read again with the same wrong
rule. Both readings agreed, so it said "written back exactly". File sizes say
nothing either: the writer always stores whole frames, whatever was read.
The format description we worked from says "previous frame", and for most
files the two readings are nearly the same.

## What was changed

* `smx-converter/smxconv/sld.py`: each layer (picture, shadow, damage, player
  colour) builds on the last frame that stores it whole. A test with three
  frames (`test_frames_build_on_the_last_whole_frame`) fails on the old rule.
* Every mod made from SLD files was built again on super and compared, file
  by file, with what was installed. The files that differ were installed on
  2026-12-13.
* How to tell the fixed mods: each one's folder in the game's `mods\local`
  has ` sld_fix` at the end of its name, and its description in `info.json`
  starts with `sld_fix 2026-12-13.` Titles are as before. The game's
  `mod-status.json` was pointed at the new folder names, so every mod kept
  its place in the list and whether it is on (the list from before is beside
  it: `mod-status - before sld_fix folder names.json`).
* The folders in `output/` and the names in the build scripts are unchanged:
  a build of `<name>` belongs to the installed `<name> sld_fix`.
  `mandala/scripts/mod_map.py` and the scripts of the experiment know this.

The scripts, reports and pictures are in
`experiments/2026-12-13_sld_previous_frame` (see `experiments/README.md`).

## Which mods were affected

A mod file could be wrong only when both are true: its source SLD has frames
stored as differences, one after another, and the mod was made by reading
those frames (not by copying the file whole).

"Files" is the number of SLD files replaced in the installed mod: every file
whose bytes differ from the new build. "Picture" is how many of them differ
in the picture itself, and the largest difference in one frame. The first
count can be higher: in some files only the shadow or the packing changed.

| Mod | Files | Picture | Worst frame | What moved |
|---|---|---|---|---|
| town center farms - mill | 43 | not counted per file | about 49,000 px (East European Castle mill) | sails, water wheels: whole trails |
| units as heroes resynced | 81 | 67 | 1,765 px (elite elephant archer death) | the heroes' animations |
| animal icons v4 | 76 | 68 | 1,085 px (komodo idle) | animals, mostly idle |
| Villager Event - Herdable Stew | 42 | 41 | 206 px (cow death) | the game's deaths before the pot |
| Short Walls | 30 | 16 | 373 px | walls under construction |
| Villager Event - Boar Banquet | 20 | 20 | 935 px (elephant death) | the game's deaths before the platter |
| priests with relic sunbeam v3 | 20 | 15 | 268 px (Asian monk idle) | monks, mostly idle |
| Building Foundation Label | 18 | 2 | 5,674 px (siege workshop), 15 px (castle) | one stage of the foundation |
| official Festive Spearman Line - fixed | 6 | 6 | 168 px (spearman idle C) | the idles made from idle A |
| jarl mameluke_range and mule cart | 5 | 3 | 401 px (Mameluke death) | the Jarl's animations |
| Laser Beam Arrows v4 | 5 | 3 | 12 px | arrows |
| Ismail on Savar Horse as Elite Mameluke | 4 | 4 | 3,117 px (death) | attack, death, walk |
| manadala mango | 2 | 2 | 1,819 px (walk) | the mangonel's walk and attack |
| Bold Fish Border | 2 | 1 | 1 px | - |
| official Golden Bombard Cannons - fixed | 1 | 0 | - | not the picture |

Only the mills showed trails. On units and animals the error was patches of
slightly wrong colour inside the body, a few dozen to a few hundred pixels a
frame, mostly in idle animations: those the game stores as small changes
against one frame.

## Which were not, and why

| Mod | Why not |
|---|---|
| Villager Event - Boxer Villagers | its files are the official mod's, copied whole: never read |
| official Gbeto to Princess Yodit - fixed | the official mod's files store every frame whole |
| official Colorful Siege Ram - fixed | the new build is byte for byte the old one |
| Shah Ismail as Mameluke | Shah Ismail's files store every frame whole |
| Small Trees | five source files have such frames, but both readings give the same picture there |
| town center farms | a standing town center is one frame; the one file with such frames (a destruction) reads the same both ways |
| Palisade Wall | its files carry the right reading (12 pixels unclear); not built again |
| mods without SLD files (interface, icons, particles, sounds, tooltips, colours) | nothing to read |

The first four were built again and came out identical; Small Trees, town
center farms and the Palisade Wall were checked against the game's files
only.

## Left as it was

* The older copies in the mill mod's side folders (`aligned-tc` and others)
  and the three `_old` files of the mangonel mod: no script builds them.
* Mods by other authors in `input/mods_others`, and the user's older mods in
  `input/mods_mine`: not made here.
* Seen in the game: the Saracen Feudal mill was handed over first for the
  user to check; the rest was installed without being looked at in play.

## To check it again

```
experiments/2026-12-13_sld_previous_frame/
  click_mask_oracle.py <sld>     which reading fits the stored click masks
  check_mods.py                  which installed files carry the old reading
  compare_builds.py              an installed mod against its build, file by file
  install_fixed.py <mods\local> <output>     lists what differs (0 files now)
  rebuild_all.sh                 the 17 build steps, as run on super
```
