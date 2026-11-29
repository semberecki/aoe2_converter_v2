# mandala

Sprite tools for Age of Empires II DE mods. A clean rewrite of the old mandala
project, one feature at a time. So far: the **range ring** (mangonel) and the
**farm outlines** (town center).

Every tool is a step in the same pipeline:

```
unit.sld  ->  SLX project  ->  operations on every frame  ->  SLX project  ->  unit.sld
 (optional, smx-converter)        (this project)                (optional, smx-converter)
```

## Setup

Python 3.9 or newer, numpy and Pillow:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The SLD steps use the [smx-converter](../../smx-converter); it is found on its
own when it sits in a parent folder of this project, as it does now. Otherwise
install it or point the environment variable `SMX_CONVERTER_DIR` at its folder.
SLX in, SLX out needs nothing but this project.

Run the commands below from this folder.

## Range ring

Draws a ring around the unit on every frame, showing how far it shoots, and
grows each frame so the ring fits. The mangonel's range is 7 tiles. From the
game's SLD to an SLD with the ring:

```powershell
.venv\Scripts\python.exe -m mandala range ..\input_data\mango\org\u_sie_mangonel_idleA_x2.sld -o ..\output\mango --tiles 7 --sld
```

| Argument      | Meaning                                                              |
|---------------|----------------------------------------------------------------------|
| `SOURCE ...`  | an `.sld` file, an `.slx` file or a folder holding one; several allowed |
| `-o FOLDER`   | output folder                                                        |
| `--tiles N`   | the unit's range in tiles                                            |
| `--darkness N`| how dark the ring is, 0-255; default 255 (black)                     |
| `--width N`   | thickness of the ring in pixels; default 3                           |
| `--footprint N` | tiles along each side of what stands in the middle; default 1, a unit (see [Around a building](#around-a-building)) |
| `--sld`       | also write the result as an SLD                                      |
| `--bmp`       | store the pictures as BMP instead of PNG                             |
| `--name NAME` | name the result `NAME` instead of after its source (one `SOURCE` only) |
| `--overwrite` | replace existing files (without it nothing existing is touched)      |
| `--workers N` | use at most N processes; default one a core, up to 32 (see [Several processes](#several-processes)) |

What is written to the output folder:

```
<name>/<name>.slx + pictures    the result
<name>.sld                      with --sld
org/<name>/<name>.slx           the unchanged frames, when the source was an .sld
```

`<name>` is the name of the source file. The game finds a sprite by the name
of its file, so a source that is named otherwise needs `--name` (`run(...,
name=...)`): everything written is then named after that.

**The pictures are PNG files.** They hold the same pixels as BMP files would –
magenta background, nothing see-through – and are far smaller, because a frame
with a ring is mostly empty. `--bmp` writes BMP files instead. Replacing a
result (`--overwrite`) also removes its pictures in the other format.

| Mangonel, 7 tiles     | PNG     | BMP     |
|-----------------------|---------|---------|
| idle, 16 frames       | 1 MB    | 203 MB  |
| walk, 960 frames      | 62 MB   | 11.9 GB |

**The unit comes back exactly.** Starting from an `.sld`, the converter puts a
copy of it into the project (`<name>.sld.original`), and the copy goes along
into the result. With it the converter writes the result back to an SLD without
packing the unit a second time: every pixel of the unit, its player colour and
its shadow is the same as in the game's file, and the ring is exactly as drawn.
The run says so:

```
20987 of 54139 blocks were taken unchanged from u_sie_mangonel_idleA_x2.sld.original;
the other 33152 hold pixels that are new or changed and were packed anew (shadow 33152)
```

(The 33152 new blocks are the ring.) The mangonel's walk, 960 frames, takes
one process 7 minutes from the game's SLD to the SLD with the ring – a quarter
of a minute for the pictures, 3.7 minutes for the ring, 3.1 minutes back to the
SLD – and 0.36 GB of memory at most. The frames are shared out between
processes, though, which makes it about a minute on the same PC: see
[Several processes](#several-processes).

A source project without that copy – one
made before the converter kept it, or by another tool – still works, but its
SLD is packed anew as a whole, which changes a few percent of the unit's pixels
a little; the run says that too. Start from the `.sld` to avoid it.

The ring is the outline of everything within N tiles of the tile the unit
stands on: four arcs around the corners of that tile, joined by four straight
edges. It is a shadow (black in the picture, red in the data mask). Sizes are
those of the game's x2 graphics (a tile is 192 x 96).

The ring is not assembled from arcs and lines: every pixel within half the
stroke width of that outline belongs to it. So it is equally thick all the way
round, the arcs run into the edges without a seam, and its left half mirrors
the right half and its top the bottom.

Every frame becomes as large as the ring: 2100 x 1054 pixels for 7 tiles. The
SLD made from it is small again, because empty space costs nothing there.

On the left and on top the canvas grows 4 pixels at a time, so it can be up to
3 pixels larger than that (the mangonel's frames come out as 2102 x 1055 with
the anchor at 1052,528). An SLD stores its pictures in blocks of 4 x 4 pixels;
moving the unit by anything but whole blocks would regroup its pixels, and
then nothing of it could be taken over unchanged from the original SLD.

### Around a building

A building stands on more than one tile, and its ring counts from the edge of
all of them, as the unit's ring counts from the edge of its one tile.
`--footprint 4` (`RangeRing(tiles, footprint=4)`) is a ring around the 4 x 4
tiles of a town center: its four straight edges are 4 tiles long instead of
one. The anchor is taken as the middle of those tiles. `--footprint 0` counts
from the anchor itself, which makes the ring a circle on the ground.

### As a Python script

`scripts/mangonel_range.py` runs the range ring from Python for the mangonel's
idle, walk and attack animations, one after another, from the game's SLD files
to SLD files with the ring. The settings – folders, animations, range,
darkness, width, how many processes (`WORKERS`) – are at the top of the file:

```powershell
.venv\Scripts\python.exe scripts\mangonel_range.py
```

It replaces what an earlier run left in its output folder (`OVERWRITE`). For
another unit, copy the file and change the settings.

## Farm outlines

Draws, around a town center, the outlines of the eight farms that fit there,
and grows the frame so they fit. From the town center's SLD to an SLD with the
farms:

```powershell
.venv\Scripts\python.exe -m mandala farms ..\input_data\tc-dark\b_dark_town_center_age1_main_x2-astra2\b_dark_town_center_age1_main_x2.sld -o ..\output\tc-dark --sld
```

`SOURCE`, `-o`, `--sld`, `--bmp` and `--overwrite` are those of the range ring.
`--darkness N` sets how dark the lines are (0-255, default 255: black),
`--width N` how thick (default 6 pixels).

A farm is 3 x 3 tiles. Two lie against each side of the building (4 x 4
tiles), each pair a tile further round than the last, so the eight turn like a
pinwheel. Seen from above, T the town center:

```
. . . G G G H H H .
F F F G G G H H H .
F F F G G G H H H .
F F F T T T T A A A
E E E T T T T A A A
E E E T T T T A A A
E E E T T T T B B B
. D D D C C C B B B
. D D D C C C B B B
. D D D C C C . . .
```

The outlines are lines along the edges of the farms. Like the range ring they
are a shadow (black in the picture, red in the data mask), and every pixel is
tested on its own: it belongs to a line when it lies within half the line's
width of an edge of a farm. So:

* every line is equally thick, half of it inside the farm and half outside;
* two farms that lie against each other have one line between them, as thick
  as any other.

**The lines are drawn on the ground only**: where the data mask says there is
nothing, and through shadows (where a shadow is darker than the line, it
stays). The building itself is never drawn over.

The frame becomes as large as the eight farms and their lines: 1734 x 870
pixels with the anchor in the middle, plus up to 3 pixels on the left and on
top, as for the range ring. The damage mask grows along and is otherwise left
as it is.

**From an SLD the building comes back exactly**, as a unit does: its colours,
its player colour and its damage mask are those of the source file, and only
the shadow next to the lines is packed anew. The run says so:

```
11774 of 16834 blocks were taken unchanged from b_dark_town_center_age1_main_x2.sld.original;
the other 5060 hold pixels that are new or changed and were packed anew (shadow 5060)
```

A town center that exists only as an SLX project (give its folder as `SOURCE`)
gets the same lines, but its SLD is made from the pictures alone, which changes
the building's colours a little.

### As a Python script

`scripts/town_center_farms.py` does the same from Python: from the town
center's SLD file to an SLD file with the farms. The settings – folders, town
centers, darkness, width – are at the top of the file:

```powershell
.venv\Scripts\python.exe scripts\town_center_farms.py
```

It replaces what an earlier run left in its output folder (`OVERWRITE`). For
another town center, add its SLD file (or the folder of its SLX project) to the
list, together with the name its result is to have: that of the game's file it
replaces, whatever the source file is called.

### Mills, folwarks and the other town centers

The farms lie differently around a mill (2 x 2 tiles) and a folwark (3 x 3):
`--around mill` and `--around folwark` on the command line, `FarmOutlines(farms=MILL)`
and `FOLWARK` in Python. The positions are the old tool's. Around a mill one
farm lies against each side, turning like a pinwheel, with one more beyond
each; a folwark is the middle of a square of nine.

`scripts/buildings_farms.py` runs whole folders of the game's SLD files: the
`main` part of every town center of ages 2 to 4 (`input_data/town_center`),
every mill (`input_data/mill`), and the folwarks, settlements and the granary
(`input_data/mill_other`). Settlements are taken as folwarks, the granary as a
mill. The results go to `output/<folder>`, named as the game's files:

```powershell
.venv\Scripts\python.exe scripts\buildings_farms.py
```

### With range rings

`scripts/town_center_ranges.py` draws the farms and, around them, three range
rings: 18, 22 and 28 tiles from the middle of the building, 3 pixels wide like
the mangonel's. Counted from the middle (`FOOTPRINT = 0`) each ring is a circle
on the ground; `FOOTPRINT = 4` counts from the edge of the building's tiles
instead. Distances, darkness and widths are settings at the top of the file
too:

```powershell
.venv\Scripts\python.exe scripts\town_center_ranges.py
```

The operations are applied one after the other to the same frame - the farms,
then each ring - and the result goes to `output/tc-dark-ranges`. The frame
becomes as large as the widest ring, 7612 x 3810 pixels with the anchor at
3807,1905; the SLD made from it is 315 KB. The building still comes back
exactly:

```
11774 of 35595 blocks were taken unchanged from b_dark_town_center_age1_main_x2.sld.original;
the other 23821 hold pixels that are new or changed and were packed anew (shadow 23821)
```

One frame of that size takes 1.2 GB of memory while it is worked on.

## Damage masks

A building's frame has a third picture, its damage mask, named after the data
mask: `..._01d_dmg.bmp` (or `.png`). It is read with the frame, grows with it
and is written with the result - also the `..._01d_dmg_sld` picture the
smx-converter adds for an SLD. The `.slx` file does not list them.

## Several processes

What is done to a frame does not depend on the other frames, so the frames of
an animation are shared out between processes: one for every core of the
computer, up to 32. Each process reads its frames, draws on them and writes
them, and the SLD steps at either end are shared out the same way. The files
that come out are the same, byte for byte, as with one process.

| Mangonel's walk, 960 frames           | one process | shared out                                 |
|---------------------------------------|-------------|--------------------------------------------|
| PC, 6 cores (Xeon E5-1650 v4)         | 7 min       | 67 s with 12 processes                     |
| super, the server: 64 cores (EPYC 9575F) | 132 s    | 9 s with 32 processes, 3.9 GB of memory in all |

More processes than 32 are not used unless asked for, because they did not
help: on super the walk took 10.9 s with 16 processes, 9.2 s with 32,
9.6 s with 64 and 11.2 s with 128. The work moves whole pictures through
memory, and past some number of processes the memory sets the pace, not the
cores.

`--workers N` on the command line, `WORKERS = N` in the scripts and
`run(..., workers=N)` in Python set the most processes to use; 1 means no
other processes at all.

Good to know:

* An animation of fewer than 4 frames is done by one process: a process is
  only started for every 2 frames there are.
* A script of your own must call `run` under `if __name__ == "__main__":`, as
  the two in `scripts/` do. The processes load the script that started them,
  and without that line each would start the work again.
* An operation that cannot be handed to another process – a `lambda`, a
  function defined inside another – is applied by one process. The SLD steps
  are shared out all the same.

## Comparing two SLX projects

```powershell
.venv\Scripts\python.exe -m mandala compare ..\output\mango\u_sie_mangonel_idleA_x2 ..\input_data\mango\old\u_sie_mangonel_idleA_x2
```

Lists, per frame, how many pixels differ - in the picture, the data mask and
the damage mask - and where they are relative to the anchor. Frames of
different sizes are laid over each other at their anchors. Exit code 0 when the
projects are identical.

## Checked against the old tool

`tests/test_mangonel_reference.py` runs the ring on `input_data/mango/org` and
compares with the old tool's output in `input_data/mango/old`:

* the `.slx` file lists the same bitmaps in the same order;
* every frame is as large as the old one or up to 3 pixels larger on the left
  and on top (see above), with the anchor that much further in;
* laid over each other at the anchors, only the ring differs outside the
  sprite, and nowhere by more than a pixel.

The ring differs on purpose. The old tool drew four arcs 3 pixels wide and four
lines 4 pixels wide, some of them moved a pixel or two by hand; on the four
diagonal stretches the lines were thicker than the arcs, sat beside them, and
in two places left a gap. The ring here follows the same outline without those
flaws.

The sprite itself differs too, because the old output was made from another
extraction of it (colours from the SMX palette). Here it is carried over from
the source without change.

`tests/test_town_center_reference.py` runs the farm outlines on
`input_data/tc-dark/b_dark_town_center_age1_main_x2-astra` and compares with
the old tool's output in `...-farms`:

* the damage mask is the same;
* the frame is the old one and half a line more on every side: 3 pixels on the
  right and at the bottom, 3 to 6 on the left and on top (whole SLD blocks);
* laid over each other at the anchors, nothing differs further than 4 pixels
  from the lines.

The lines differ on purpose. The first port drew them as the old tool did and
gave the same pictures pixel for pixel; then three flaws of the old tool were
put right:

* Every farm had a band of its own, inside the farm, so the line between two
  farms was twice as thick as a line on the outside. Now there is one line on
  the farms' edges, as thick between two farms as anywhere else.
* The two lower edges of a farm were a step thicker than the two upper ones
  (about 6.2 against 5.8 pixels). Now all four are the same.
* Where to draw was told from the picture's colour alone (red and blue above
  220). The lines stopped at the building's darker shadows (617 pixels of this
  town center), and 4 bright pixels of the building were drawn over. Now the
  data mask tells: the lines go through shadows and leave the building alone.

The same test runs `...-astra2`, the town center with its final damage masks,
from its SLD to an SLD and checks that the building, its player colour and its
damage mask come back exactly, with the lines black on the ground around it.

`tests/test_range_ring.py` and `tests/test_farms.py` check ring and outlines
against their definitions: every pixel is measured against the true line.
`tests/test_sld_steps.py` runs the whole pipeline with the converter, from an
SLD to an SLD, and checks that the unit comes back pixel for pixel and the ring
as drawn - and a building with its damage mask.

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests
```

## Using it from Python

```python
from mandala import FarmOutlines, RangeRing, run

run("unit.sld", "out", [RangeRing(tiles=7)], to_sld=True, log=print)
run("town_center.sld", "out", [FarmOutlines()], to_sld=True, log=print)
```

An operation is anything that takes a `Frame` (`image`, `mask`, `anchor`, and
for a building `damage`) and returns one; `run` and `process_slx` apply a list
of them to every frame. `FarmOutlines(farms=...)` takes the middle of every
farm in tiles from the anchor, so other buildings need only another list.
`run(..., png=False)` writes BMP pictures. `process_slx` names the result's
pictures as the source's unless told otherwise (`pictures=".png"`).
`run(..., workers=4)` uses at most 4 processes, `workers=1` none but its own;
in a script, call it under `if __name__ == "__main__":` (see
[Several processes](#several-processes)).

## Layout

```
mandala/
  frame.py        a frame: picture, data mask, damage mask, anchor; growing the canvas
  slx.py          reading and writing SLX projects, frame by frame
  tiles.py        the size of a tile, and where a place on the ground is on screen
  range_ring.py   the range ring: which pixels it covers, the operation
  farms.py        the farm outlines: which pixels they cover, the operation
  pipeline.py     SLD -> SLX -> operations -> SLX -> SLD
  workers.py      sharing the frames out between several processes
  sld.py          the SLD steps, handed to the smx-converter
  compare.py      comparing two SLX projects
  cli.py          the command line
scripts/
  mangonel_range.py       the mangonel's three animations with their range ring
  town_center_farms.py    the dark age town center with the outlines of its farms
  buildings_farms.py      the game's other town centers, mills and folwarks with farms
  town_center_ranges.py   the same with three range rings around it
tests/
```

## Not handled yet

* Only x2 graphics (tile 192 x 96).
* From the old range tools: the second, dashed ring (onager with siege
  engineers) and the other units (mameluke, priest, trebuchet, ...).
* From the old farm tools: the farms around the mill and the folwark.
