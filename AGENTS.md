# new_mandala

## Where the data is

Neither folder is in git. `DATA.md` lists everything in them with the scripts
that use it (`mandala/scripts/data_map.py` writes it; run it after adding a
mod, a topic or a script).

```
input/
  mods_others/     every mod by another author, as downloaded, one folder each
  mods_mine/       the user's own mods as they were before this project
  mods_official/   the official event mods by event (EVENT_MODS.md)
  game/<NN>_<topic>/   the game's files and the old tool's results a topic's scripts read
  duplicates/      copies of mods that are above; no script reads them
output/<NN>_<topic>/   what the scripts wrote; the same names as in input/game
```

A third folder is kept local too: `dds/` (in `.gitignore` since 2026-12-13,
about 360 MB). `dds/dds-original-mods` holds three official particle mods as
downloaded, and two scripts read one of them from there
(`relic_icon_propositions.py` and `relic_sun_mod.py`: the Relic Sun Marker,
which the priest mod's sun comes from) - a run on super needs that folder
pushed. `dds_icons` and `dds_processor` are the user's older particle work
(pictures, archives, scripts marked obsolete); no script here reads them.

A mod somebody else made goes into `mods_others` under the folder name the game
gave it (`<id>_<title>`), unchanged: the user wants the versions from before
this project easy to find and to put back. A new piece of work is a topic:
`input/game/<NN>_<topic>` for the game's files it needs, `output/<NN>_<topic>`
for what it makes. No groups above the topics and no new folders at the top of
`input` (the user found `<group>/<topic>` "too nested", 2026-12-04).

The number is the order in which the topics were developed, `01_mangonel` to
`31_event_mods` (the user asked for it on 2026-12-05). A new topic takes the
next number, the same on both sides, also when it has nothing in `input/game`
(that is why numbers are missing there). The mods in `mods_others`,
`mods_mine`, `mods_official` and `duplicates` get no numbers ("do not add
numbers for input original mods").

Windows long paths are off on this PC and the project folder's own path is 50
characters long: a file whose full path passes 259 characters is skipped
without a word by `Path.rglob` and cannot be opened in Explorer. None does
now; keep it so (check before nesting anything deeper), and walk old mod
folders with the `\\?\` prefix, as `ui_mod.py` does.

The layout was made on 2026-12-04 and 05 from 46 + 49 folders named as they
arrived; `experiments/2026-12-04_data_layout` has the tables of moves and the
tools. Until then `input` was called `input_data`: older reports and the
backup on `K:\2026_backup` still have that name and the old folders.

## super: the compute server for conversions

**super** is the user's name for their LAN server: "run it on super" means
this machine. Long conversions can run there instead of on this PC (set up
2026-11-29). It is about 3x faster per core and has 128 threads; with the
frames shared out between processes (the default, see "Several processes" in
`mandala/README.md`) the mangonel's 960-frame walk takes 9 s there and 67 s
here.

- **Login:** `ssh piotr@192.168.2.212` (its own host name is
  `piotr-super-server`, Ubuntu 24.04). Key login only: the key is
  `~/.ssh/id_windows` on this PC and `~/.ssh/config` points at it for that
  address, so plain `ssh`/`scp` work; add `-o BatchMode=yes` in scripts.
  `ssh super` works only if the user has added a `Host super` entry to that
  file - try it, and fall back to the address. Never type a password; if the
  key stops working, ask the user to reinstall it.
- **Where things are:** `~/intel/aoe2-mods-ai/` mirrors this PC's
  `aoe2-mods-ai` folder: `new_mandala/{mandala,input,output}` and
  `smx-converter` next to it (found as a sibling, as here). It is a plain copy
  of the working tree, not a git clone, and does not follow local changes.
  Since it was tidied on 2026-12-03 it holds only the code (`mandala` with its
  `.venv`, and `smx-converter`): push the input a run needs first, and fetch
  every result worth keeping to this PC - nothing should exist on super only.
- **Everything stays in the mirror** (the user, 2026-12-03: "make the agents
  to have everything in the folder that I told to use"). All work for this
  project on super goes under `~/intel/aoe2-mods-ai/new_mandala`: one-off
  checks and analysis scripts in `new_mandala/experiments/<date>_<topic>/`,
  with a line on what they are for in `experiments/README.md` (the user keeps
  them to redo experiments, and they come back to this PC); bulky temporary
  data a check makes goes in a subfolder there and is deleted when the check
  is done. Never `~/intel/scratch`, other folders in `~`, or `/tmp` for files
  that outlive one command. `~/workspace/AoE2DE` on super is some other copy
  of the game, not this project's: leave it alone.
- **Python:** `new_mandala/mandala/.venv` (Python 3.12, numpy 2.5, pillow 13;
  this PC has 3.9, numpy 2.0, pillow 11). Results are bit-identical between the
  two. The environment was made with `~/.local/bin/uv`, which is not on PATH
  over ssh. There is no sudo without a password.
- **The machine:** EPYC 9575F (64 cores, 128 threads), 62 GB RAM of which the
  user's LLM containers hold about 20 GB, two RTX PRO 6000 (in use by those
  containers), 950 GB free under `~/intel`. Check `free -h` before a
  memory-hungry run.
- **The login shell is zsh:** an unquoted glob that matches nothing aborts the
  whole command.

Push the code before a run (Git Bash; there is no rsync on this PC):

```bash
cd /c/Users/Piotr/workspace/aoe2-mods-ai && tar -cf - --exclude=.venv --exclude=.idea --exclude=__pycache__ --exclude='*.egg-info' --exclude=.git --exclude=source-data new_mandala/mandala new_mandala/experiments smx-converter | ssh piotr@192.168.2.212 'tar -xf - -C ~/intel/aoe2-mods-ai'
```

From PowerShell use `scp -r` instead: its pipeline is not binary-safe. New
input goes the same way (`new_mandala/input/game/<NN>_<topic>`, or the mod's folder under `input/mods_...`); so do the game
files a script reads from the game folder on this PC, as the game is not
installed on super. Scripts written or changed on super come back to this PC
the same way, the other direction.

Run a script and fetch the result:

```bash
ssh piotr@192.168.2.212 'cd ~/intel/aoe2-mods-ai/new_mandala/mandala && .venv/bin/python scripts/mangonel_range.py'
scp 'piotr@192.168.2.212:intel/aoe2-mods-ai/new_mandala/output/01_mangonel/*.sld' output/01_mangonel/
```

Measured 2026-11-29 on the mangonel's walk, 960 frames, on super: one process
132 s (PC about 7 minutes); 32 processes 9 s and 3.9 GB of memory in all (PC,
12 processes: 67 s). More than 32 processes did not help there - the work is
limited by memory speed - so that is the most used unless `workers` asks for
more. The result is byte-identical on both machines and for any number of
processes.

The same day, the town center with its farms and three range rings
(`scripts/town_center_ranges.py`, one frame of 7612 x 3810 pixels): 4.0 s and
1.2 GB on super, 10.6 s on the PC. The SLD is byte-identical; the PNG pictures
hold the same pixels but are packed differently by the two Pillow versions, so
compare those with `python -m mandala compare`, not by checksum. A whole output
folder comes back with `scp -r super:intel/aoe2-mods-ai/new_mandala/output/<NN>_<topic> output/`.

The same day, icons above units (`scripts/unit_icons.py`): the 108 animations
of `input/game/04_priests` and `input/game/05_animals`, 82,901 frames, in 2.3 minutes
on super. Its output there is 332,000 files, nearly all of them the pictures of
the SLX projects, so only the SLD files were fetched (662 MB, a few seconds):
`scp 'super:intel/aoe2-mods-ai/new_mandala/output/04_priests/icons/*.sld' output/04_priests/icons/`,
and the same for `animals/icons`. The SLX projects were deleted on 2026-12-03 (the
user does not need them; a rerun makes them again).

On 2026-11-30 the other animals got icons too (157 animations, 117,252
frames, 2.7 minutes on super). The whole `output/05_animals/icons` - SLD files and SLX
projects, 513,000 files, 5.7 GB - was then copied to this PC with
`ssh super 'cd ~/intel/aoe2-mods-ai/new_mandala/output/05_animals && tar -cf - icons' | tar -xf -`
(run from `output/05_animals/`): 6.5 minutes. For files that many, a tar pipe beats `scp -r`.
(The PC's `output/05_animals/icons` holds only the SLD files now; the SLX projects are
gone from both machines.)

When checking for a running job over ssh, do not wait on `pgrep -f <name>`:
it also matches the remote shell that runs the check, and never ends.
