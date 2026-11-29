# mandala

Sprite tools for Age of Empires II DE mods. A clean rewrite of the old mandala
project, one feature at a time. So far: the **range ring** (mangonel).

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
grows each frame so the ring fits. The mangonel's range is 7 tiles:

```powershell
.venv\Scripts\python.exe -m mandala range ..\input_data\mango\org\u_sie_mangonel_idleA_x2 -o ..\output\mango --tiles 7
```

| Argument      | Meaning                                                              |
|---------------|----------------------------------------------------------------------|
| `SOURCE ...`  | an `.slx` file, a folder holding one, or an `.sld` file; several allowed |
| `-o FOLDER`   | output folder                                                        |
| `--tiles N`   | the unit's range in tiles                                            |
| `--darkness N`| how dark the ring is, 0-255; default 255 (black)                     |
| `--sld`       | also write the result as an SLD                                      |
| `--overwrite` | replace existing files (without it nothing existing is touched)      |

What is written to the output folder:

```
<name>/<name>.slx + bitmaps     the result (bitmaps named as in the source)
<name>.sld                      with --sld
org/<name>/<name>.slx           the unchanged frames, when the source was an .sld
```

The ring is the outline of everything within N tiles of the tile the unit
stands on: four arcs around the corners of that tile, joined by four straight
edges. It is a shadow (black in the picture, red in the data mask), 3 to 4
pixels wide. Sizes are those of the game's x2 graphics (a tile is 192 x 96).

Every frame becomes as large as the ring: 2100 x 1054 pixels for 7 tiles, 6.6 MB
per bitmap. The 16 idle frames take 212 MB as an SLX project; an animation of
960 frames (mangonel walk, attack) would take about 12.7 GB.

## Comparing two SLX projects

```powershell
.venv\Scripts\python.exe -m mandala compare ..\output\mango\u_sie_mangonel_idleA_x2 ..\input_data\mango\old\u_sie_mangonel_idleA_x2
```

Lists, per frame, how many pixels differ and where they are relative to the
anchor. Exit code 0 when the projects are identical.

## Checked against the old tool

`tests/test_mangonel_reference.py` runs the ring on `input_data/mango/org` and
compares with the old tool's output in `input_data/mango/old`:

* the `.slx` file is identical byte for byte (anchors `1050,527`);
* every frame has the same size;
* every pixel outside the sprite is identical, so the ring is the same in all
  16 frames, in picture and mask.

The sprite itself differs, because the old output was made from another
extraction of it (colours from the SMX palette). Here it is carried over from
the source without change.

`tests/test_range_ring.py` pins the exact pixels of the 7 tile ring, so a
Pillow version that draws arcs differently would be noticed. Checked with
Pillow 11.3.0.

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests
```

## Using it from Python

```python
from mandala import RangeRing, run

run("unit.sld", "out", [RangeRing(tiles=7)], to_sld=True, log=print)
```

An operation is anything that takes a `Frame` (`image`, `mask`, `anchor`) and
returns one; `run` and `process_slx` apply a list of them to every frame.

## Layout

```
mandala/
  frame.py        a frame: picture, data mask, anchor; growing the canvas
  slx.py          reading and writing SLX projects, frame by frame
  range_ring.py   the range ring: its shape, drawing it, the operation
  pipeline.py     SLD -> SLX -> operations -> SLX -> SLD
  sld.py          the SLD steps, handed to the smx-converter
  compare.py      comparing two SLX projects
  cli.py          the command line
tests/
```

## Not handled yet

* Only x2 graphics (tile 192 x 96).
* Damage masks of buildings (`*_dmg.bmp`) are not carried over to the result;
  the tool says so when a project has them.
* From the old range tools: the second, dashed ring (onager with siege
  engineers) and the other units (mameluke, priest, trebuchet, ...).
