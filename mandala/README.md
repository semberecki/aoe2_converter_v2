# mandala

Sprite tools for Age of Empires II DE mods. A clean rewrite of the old mandala
project, one feature at a time. So far: the **range ring** (mangonel), the
**farm outlines** (town center), **icons** above units (monks and most
animals), the **player ring** at a unit's feet (herded chickens) and **another
number of frames** for an animation (heroes shown for the Mameluke, and for 22
other units). Beside the sprites: particle mods, and unit icons on a coloured
background (Unit Icon Highlighter).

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
.venv\Scripts\python.exe -m mandala range ..\input_data\4_units_animals\mangonel\org\u_sie_mangonel_idleA_x2.sld -o ..\output\4_units_animals\mangonel --tiles 7 --sld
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
.venv\Scripts\python.exe -m mandala farms ..\input_data\5_buildings_walls\town_center_dark\b_dark_town_center_age1_main_x2-astra2\b_dark_town_center_age1_main_x2.sld -o ..\output\5_buildings_walls\town_center_dark\1_tc-dark --sld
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
`main` part of every town center of ages 2 to 4 (`input_data/5_buildings_walls/building_farms/town_center`),
every mill (`input_data/5_buildings_walls/building_farms/mill`), and the folwarks, settlements and the granary
(`input_data/5_buildings_walls/building_farms/mill_other`). Settlements are taken as folwarks, the granary as a
mill. The results go to `output/<folder>`, named as the game's files:

```powershell
.venv\Scripts\python.exe scripts\buildings_farms.py
```

The mill's foundation gets the farms too, with Anne HK's sign as on the other
foundations (see "Labels from an old mod" below): `scripts/mill_foundation.py`
lays her sign (from her SMX in `input_data/5_buildings_walls/foundations/old/anne_orgs`) onto
the game's `b_misc_foundation_mill_x2.sld`, then draws the mill's farms. The
result goes beside the mills, `output/5_buildings_walls/building_farms/mill/b_misc_foundation_mill_x2.sld`, with
`output/5_buildings_walls/building_farms/mill/foundation_differences.png`: the old mod's foundation | the new |
where they differ (`collect` copies the old one into `input_data/5_buildings_walls/building_farms/mill/old`).
Its farm lines are pixel for pixel those around the mills; the old tool's lie
a few pixels off and are doubled in places, as around the old mills.

```powershell
.venv\Scripts\python.exe scripts\mill_foundation.py collect
.venv\Scripts\python.exe scripts\mill_foundation.py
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
then each ring - and the result goes to `output/5_buildings_walls/town_center_dark/2_tc-dark-ranges`. The frame
becomes as large as the widest ring, 7612 x 3810 pixels with the anchor at
3807,1905; the SLD made from it is 315 KB. The building still comes back
exactly:

```
11774 of 35595 blocks were taken unchanged from b_dark_town_center_age1_main_x2.sld.original;
the other 23821 hold pixels that are new or changed and were packed anew (shadow 23821)
```

One frame of that size takes 1.2 GB of memory while it is worked on.

## Icons

Draws a small picture above the unit on every frame, so that it is told apart
at a glance, and grows the frame so the picture fits. Folded hands above a
monk, from the game's SLD to an SLD with the icon:

```powershell
.venv\Scripts\python.exe -m mandala icon ..\input_data\4_units_animals\priests\game\u_monk_west_idleA_x2.sld -o ..\output\4_units_animals\priests\icons --picture icons\folded-hands.256x247_blue.png --width 62 --sld
```

`SOURCE`, `-o`, `--sld`, `--bmp`, `--name`, `--overwrite` and `--workers` are
those of the range ring.

| Argument         | Meaning                                                           |
|------------------|-------------------------------------------------------------------|
| `--picture FILE` | the icon: a PNG file, see-through around the icon                 |
| `--width N`      | the icon is scaled to N pixels across, its height following; left out, it is drawn as large as it is in the file |
| `--top N`        | the icon's top edge is N pixels above the anchor; default 182     |

The icon's middle is above the anchor. What becomes of its pixels:

* **A pixel that is at least half solid is drawn**, in its own colour, as a
  normal pixel (white in the data mask). The others are left out: a sprite has
  no half see-through pixels.
* **Pure blue `(0,0,255)` is the player's colour.** A pixel that is mostly
  that blue becomes a player colour pixel (green in the data mask), and the
  game shows it in the colour of whoever owns the unit: the sleeves of the
  folded hands, the rim of the sun. "Mostly" is: its blue has at least 128
  over its red and its green. That takes in the soft edge of a blue shape,
  where the blue runs into black or into the colour beside it (`(0,0,220)`,
  `(44,36,216)`), as a darker or weaker shade of the player's colour, and
  leaves navy and sky blue as they are.
* The icon is drawn over whatever is there.

Scaling weighs every colour by how solid it is, so the see-through
surroundings of an icon - black, in these files - do not darken its edge.

**From an SLD the unit comes back exactly**, as with the range ring; only the
blocks the icon lies on are packed anew:

```
383011 of 547342 blocks were taken unchanged from u_monk_west_idleA_x2.sld.original;
the other 164331 hold pixels that are new or changed and were packed anew (picture 128774, player colour 35557)
```

### As a Python script

`scripts/unit_icons.py` runs whole groups of the game's SLD files, each with
its icon. The icons are in `icons/`. The first five groups have the old tool's
sizes and places, but for the boar's icon, drawn smaller (65 x 65, 61 x 56 of
drawing, as tall as the elephant's) and 4 pixels higher, and the rhino's, 6
pixels lower: so that the drawings of the boar's, the rhino's and the
elephant's icons all end 126 pixels above the anchor, on the game's health bar
(`HEALTH_BAR`, see below):

| Group (name in the script)            | Animations                    | Icon (`icons/`)                              | Drawn at  | Top edge above the anchor |
|---------------------------------------|-------------------------------|----------------------------------------------|-----------|-----|
| monks, priests, priestess, warrior priest (`monks`, `input_data/4_units_animals/priests/game`) | idle, attack, walk, task | `folded-hands.256x247_blue.png`   | 62 x 60   | 182 |
| the same, carrying a relic (`relics`) | carryidle, carrywalk          | `0001_no_alpha3_cropped_borderize_alpha255.png` | 120 x 120 | 250 |
| boar (`boar`, `input_data/4_units_animals/animals/game`)   | idle, attack, run, walk       | `5896_floink_contour2_0.png`                 | 65 x 65 (old tool: 84 x 84) | 186 (old tool: 182) |
| rhino (`rhino`)                       | idle, attack, run, walk       | `rhinoceros.256x168_contour1.png`            | 76 x 50   | 176 (old tool: 182) |
| elephant (`elephant`)                 | idle, attack, run, walk       | `elephant.256x178_contour1.png`              | 80 x 56   | 182 |

The other animals get one icon for each kind:

| Group (name in the script)            | Animals                       | Icon (`icons/`)            | Where |
|---------------------------------------|-------------------------------|----------------------------|-------|
| javelina (`javelina`)                 | javelina                      | `medium-hunt-javelina-brighter.png` (its brown brighter), drawn at 84 x 84 | on the health bar (126) |
| tapir (`tapir`)                       | tapir                         | the boar's, 65 x 65        | as above the boar: top edge 186 |
| elk (`elk`)                           | elk                           | `large-hunt-elk.png` (a moose head), drawn at 64 x 64: 60 x 56 of drawing, as the boar's | as the boar's: top edge 186, its drawing from 182 down to 126 |
| walrus (`walrus`)                     | walrus                        | `large-hunt-walrus.png`, drawn at 64 x 64: 60 x 56 of drawing, as the boar's | as the boar's: top edge 186 |
| small hunt (`small-hunt`)             | deer, zebra, ostrich, ibex, gazelle, argali, mouflon, guanaco, rhea, seal | `small-hunt-deer-green.png` (dark green border), drawn at 49 x 49 | all on the health bar (126) |
| hunt that cannot be lured (`unlurable`) | the three wild chickens, the three hares, peacock, pheasant - drawn half again as large | `unlurable-hunt-chicken-green.png` (dark green border), drawn at 51 x 51 | on the health bar too |
| foxes (`foxes`)                       | red fox, arctic fox           | `gold-hunt-fox-golden.png`, drawn at 65 x 65 | on the health bar too |
| herdables (`herdables`)               | sheep, goat, both llamas, turkey, pig, goose, capybara | `herdables-sheep-gold.png` (gold border), drawn at 53 x 53 | all on the health bar too |
| cows (`cows`)                         | the four cows, water buffalo  | `herdables-cow-gold.png` (gold border), drawn at 53 x 53 | on the health bar too |
| herded chickens (`herd-chickens`)     | black, brown and white - first the [player ring](#player-ring) of `chicken_rings.py` at their feet | `herdables-sheep-gold.png` (gold border), drawn at 53 x 53 | on the health bar too |
| predators (`predators`)               | every `a_pred_` animal - wolves, bears, big cats, crocodile, caiman, komodo dragon, both snakes - and the campaign's monkey boy | `predators-warning.png` | on the health bar too |

Their icons are 256 x 256 pictures, drawn at 72 x 72, all at the same scale,
so they keep the sizes they have against each other - but for the javelina's,
drawn at 84 x 84 to be as wide as the boar's icon was at the old tool's size
(80 pixels of drawing, 48 high), and the icons of the small hunt, the unlurable hunt, the
foxes and the herd, drawn smaller and to look as large as each other: the
sheep and cow at 50 x 50 (48 x 30 and 48 x 34 pixels of drawing), the chicken
at 48 x 48 (46 x 44) and the fox's head, which fills less of its picture, at
65 x 65 (45 x 43). Square drawings look larger than flat or narrow ones of the
same width, so these two are kept a little inside the others' 48 pixels; the
narrow deer, at 46 x 46 (33 x 44), is no taller than the chicken. (Those are
the sizes of the drawings inside; the deer and the chicken now have a thicker
green border around them, 36 x 47 and 49 x 46 with it, the sheep and the cow a
thicker gold one, 51 x 33 and 51 x 37 - see below.) The
reindeer, Alfred and the golden sheep (below) have the same icons.
The predators' warning sign is still drawn at 72 (70 x 61), larger. Such an
icon (`Above(...)` in the script) is placed, without more, with its lowest
pixel 16 pixels (`GAP`) above an animal's height: the height it stands to in
its idle, walk and run animations, in nine frames of ten, so that a lion's
icon would be higher than a crocodile's. A group can instead take one
animal's height for all (`like="a_hunt_zebra"`), or put its icon's lowest
pixel at a fixed height (`bottom=HEALTH_BAR`) - as every group does now.

**On the health bar.** The game draws a health bar over a selected animal, and
its top is 126 pixels above the animal's anchor for every animal measured - a
pig, a guanaco, a tapir, a javelina, a boar, an elephant, a rhino, a pheasant
and a cow, whatever their size (the user's screenshots, 2026-12-02: the icons'
red outlines and the bar's black border measured at the shots' scale, 1.28
screen pixels to one of the sprite, within half a pixel; the bar is about 11
pixels tall). So every icon - the hunt's, the herd's and the predators' - has
its lowest pixel there (`HEALTH_BAR = 126`), sitting right on the bar: the big
hunt's by their top edges, the others by `bottom=HEALTH_BAR`. (Before, at 122,
the bar covered the bottom of the herd's icons - the sheep's legs; the
predators' bar was not measured, but every animal measured, small or large,
has it at 126.) The bar runs from about 32 pixels left of the anchor to 32
right of it, 64 wide; the icons wider than that - the javelina's and the
elephant's (80) and the rhino's (76) - are moved left (`shift` of `Icon` and
`Above`, worked out by `to_bar_right`) so that they end with the bar on the
right, `BAR_RIGHT = 32`: the javelina's and the elephant's 8 pixels, the
rhino's 6.

The elk's moose head (`large-hunt-elk.png`) and the walrus (`large-hunt-walrus.png`)
are the user's pictures (`input_data/4_units_animals/animals/animals-new-icons`, the walrus's file there
is `walrus.png`), as they are.

The javelina and the deer have the same red outline as the sheep now, about 5
pixels of the 256 wide; the deer was drawn 1 % smaller to make room for it,
and some narrow gaps (between its antlers and ears) are filled red. The sheep's wool is white instead of cream,
with a faint grey shade along its lower outline so that it still reads as
wool. The originals (`medium-hunt-javelina.png`, `small-hunt-deer.png`,
`herdables-sheep.png`) are still in `icons/`.

The small hunt's deer and the unlurable hunt's chicken have a thick dark-green
border instead of the red one (2026-12-02; `small-hunt-deer-green.png`,
`unlurable-hunt-chicken-green.png`), the herd's sheep and cow a thick gold one
(2026-12-03; `herdables-sheep-gold.png`, `herdables-cow-gold.png`) - all made by
`scripts/icon_colours.py` from the red ones, which stay in `icons/`. The red
border - the near-pure red around the drawing; the chicken's comb, a different
red, and the cow's pink stay - takes the new colour, dark green (0, 110, 30) or
gold (235, 170, 0), its soft inner edge mixed as it was; then it is grown 8
pixels of the picture outwards, the canvas widened to 272 to hold it. Drawn as
much wider (49, 51, 53 and 53 instead of 46, 48, 50 and 50), the animals
inside keep their size: only the border is thicker, about 2.5 pixels in the
game instead of 1. Bright (40, 220, 40) and medium (0, 170, 40) green, bright
yellow (255, 215, 0) and dark gold (190, 130, 0) were tried too
(`output/4_units_animals/animals/review/green-borders`, `output/4_units_animals/animals/review/yellow-borders`). The sheep's
legs, which looked red, are brown: only the border around them was red.

The javelina's icon has its brown 50% brighter (2026-12-03;
`medium-hunt-javelina-brighter.png`, by the same script): the dark reddish brown
of its body, its value times 1.5 with its hue and saturation kept, a warm
mid-brown; the near-black lines, the cream collar and the red border stay. 20%
to 80% were tried (`output/4_units_animals/animals/review/javelina-brighter`).

The wild chickens, hares, peacock and pheasant are drawn half again as large
(`Scale(1.5)`, in `before` of their groups) - all their animations, dying and
dead too (`unlurable-dying`, without an icon), so that they do not shrink when
they are killed. See [Larger units](#larger-units).

The foxes' icon is `gold-hunt-fox.png` made golden, since a fox
gives gold: its orange fur turned to a metallic gold, light at the top and
deep below, its white cheeks cream and its red outline dark gold; the orange
original is still in `icons/`.

On the health bar, the predators' signs are clear of them, rearing up to
attack too (above each animal, a bear reached into its sign on 67 of 721
frames).

Where the icons come close:

* The elk is taller than the boar (it stands 129 pixels tall), and its moose
  head, in the boar's icon's place, lies on the tips of its antlers in 212 of
  its 961 frames standing (idleA), 31 of 481 running, none walking, and
  rearing up to attack in 122 of 721. The tapir stays clear of the boar's
  icon, the walrus of its own.
* The herd animals have the zebra's height. The water buffalo, the tallest of
  them, reaches 100 pixels with its horns and stays clear of its (cow) icon;
  the small ones (pig, turkey, sheep, capybara) have their icon well above
  them, the herded chickens even more.

The herded chickens get the ring first (`before=(RING,)`, the same
`PlayerRing` as `chicken_rings.py` draws), then the icon: away from the icon
they are pixel for pixel what `chicken_rings.py` writes to `output/4_units_animals/animals/chickens`.

Not yet: the pasture ibex. Dying and dead animals and units get no icon, nor
does the water snake under water. The results go to
`output/4_units_animals/priests/icons` and `output/4_units_animals/animals/icons`, named as the game's files:

```powershell
.venv\Scripts\python.exe scripts\unit_icons.py
```

Names of groups after it run only those (`scripts\unit_icons.py foxes
herdables`). Groups, icons, widths, places and `GAP` are settings at the top of
the file. For another unit, add a line to `GROUPS`; for another icon, put its
PNG into `icons/`.

`scripts/animal_previews.py` then draws a picture of every animal from eight
directions into `output/4_units_animals/animals/animal_previews`: those with an icon from the SLD files
that were written, together with the icon (`with_icons/<group>/`), the others
from the game's files (`hunt/`, `herd/`).

How this differs from the old tool (`boar.py`), on purpose:

* **The icon keeps its place.** The old tool put the icon at the top of the
  frame after growing the frame to 182 pixels above the anchor. A frame that
  was taller already - an elephant rearing up reaches 207 - had its icon
  higher, at its own top. Here the top edge is 182 pixels above the anchor on
  every frame.
* **The size is given as a width.** The old tool took a scale, but mixed up
  width and height when it worked out the size, so "0.45" of the elephant's
  256 x 178 gave 80 x 56, not 115 x 80. The widths in the script are what the
  old tool really drew.
* **No fringe.** The old tool mixed half see-through pixels of the icon with
  the magenta background, in the picture and in the data mask. Here a pixel is
  drawn or it is not.
* **A blue shape is the player's colour up to its edge.** The old tool took
  only exactly `(0,0,255)` for the player's colour. The 150 pixels on the edge
  of the sun's rim that are a little darker stayed blue for every player; now
  they are the player's colour like the rest of the rim.

The elephant's icon lies over the elephant: its lower edge is 126 pixels above
the anchor and the animal's back reaches 172 (207 when it rears up), so about a
tenth of the icon covers it on an average frame. That is the old tool's place
for it; a larger `top` for `ELEPHANT` in the script lifts it clear. The monks'
hands touch the raised staff on a few frames of their attack, by a few pixels.

The monks, boar, rhino and elephant, 108 animations (82,901 frames), take 2.3
minutes on super with 32 processes; the other animals, 157 animations (117,252
frames), 2.7 minutes. Redoing big hunt (17 animations), small and unlurable
hunt (82) and the herdables (31) at the same time took 21, 79 and 44 seconds.
The cows and the herded chickens, 21 animations (18,009 frames): 27 seconds.

### Other animals in place of the game's

`scripts/stand_in_animals.py` puts other animals in the place of the game's,
with the icons of `unit_icons.py`, each into a folder of its own in
`output/4_units_animals/animals/stand_ins`, named as the game's files they replace:

| In place of                | The animal                                   | Icon | Folder |
|----------------------------|----------------------------------------------|------|--------|
| the deer (`a_hunt_deer_`)  | the reindeer of the "[FrostyFriends] Reindeers" mod (`input_data/4_units_animals/animals/official_mods`) | the deer's, at the zebra's height, as on all small hunt | `output/4_units_animals/animals/stand_ins/reindeer` |
| the llama (`a_herd_llama_`, not the white one) | Alfred the alpaca of the campaigns (`a_alfred_`, in `input_data/4_units_animals/animals/game`) | the sheep's, at the zebra's height, as on all herd animals | `output/4_units_animals/animals/stand_ins/alfred` |

```powershell
.venv\Scripts\python.exe scripts\stand_in_animals.py
```

The game counts on as many frames a direction as its own animal has. The
reindeer have them - the files differ at most by the one frame after the last
direction, as in the mod itself. Alfred has 60 a direction in every animation,
where the llama walks with 45 and dies and decays with 30, so his walk shows 45
of his 60 frames (every fourth left out) and his dying and decay 30 (every
second); the frames are taken over as they are (`sld.pick_frames`, see
[Another number of frames](#another-number-of-frames)) and written to
`alfred/retimed/` as well. He stands with 60, as the llama does; his attack is not
needed. The script reads the numbers from the game's files and stops if a list
does not give as many.

Dying and dead get no icon, but are in the animal's folder all the same (the
reindeer's as they are, Alfred's retimed), so that the animal does not turn
back into the game's when it is killed. Only x2 files: the mod's x1 files are
not made. Neither animal reaches its icon; Alfred is smaller than the llama,
so his floats a little higher above him. The 10 animations take 8 seconds on
super.

`scripts/golden_sheep_icons.py` does the same for the "[DressToImpress] Golden
Sheep" mod (`input_data/4_units_animals/animals/official_mods`): the herdables' sheep icon, at the
herdables' height, on its x2 idle and walk animations, into
`output/4_units_animals/animals/stand_ins/golden_sheep`. Its dying and dead sheep and its x1 files are
not made: the mod's own files serve for those. It then puts together the mod,
`output/4_units_animals/animals/stand_ins/[sempire] official 96732_[DressToImpress] Golden Sheep - with
icon`, a folder that goes as it is into the game's `mods\local`: every file of
the official mod, the three with the icon in place of its own, its thumbnail
and an `info.json` that says what was changed. `golden_sheep_icons.py mod`
puts the mod together again without redoing the icon.

### All the animals in one mod

`scripts/animal_mod.py` puts everything above together as one mod for the
game, `output/4_units_animals/animals/mod/[sempire] animal icons v3`, a folder that goes as it
is into the game's `mods\local` (250 SLD files, 862 MB). v2 (2026-12-02) has
the small hunt's and the unlurable hunt's icons with the dark-green border, v3
(2026-12-03) the herd's too with the gold one, and the javelina brighter; the earlier versions are kept
as they were beside it, `output/4_units_animals/animals/mod/[sempire] animal icons` (red borders)
and `... v2` (the script no longer touches them):

| Files | From |
|-------|------|
| every animal with its icon, the unlurable hunt half again as large (dying and dead too), the herded chickens with their ring | the 232 SLD files of `output/4_units_animals/animals/icons` |
| the deer: Santa's reindeer | all 12 files of the official mod "[FrostyFriends] Reindeers" (x1 and x2), its standing, walking and running x2 files with the deer icon (`output/4_units_animals/animals/stand_ins/reindeer`) |
| the llama: Alfred the alpaca | his 4 files as the llama's (`output/4_units_animals/animals/stand_ins/alfred`) |
| the sheep: golden sheep | all 10 files of the official mod "[DressToImpress] Golden Sheep", its standing and walking x2 files with the sheep icon (`output/4_units_animals/animals/stand_ins/golden_sheep`) |

```powershell
.venv\Scripts\python.exe scripts\animal_mod.py
```

Each row goes in after the ones above it, in place of the files of the same
name: so the deer, the llama and the sheep of the first row are replaced by
the reindeer, Alfred and the golden sheep (`STAND_INS` in the script). The
script only copies: run `unit_icons.py`, `stand_in_animals.py` and
`golden_sheep_icons.py` first (on super, then fetch the SLD files). It takes
the files of the first row from the groups of `unit_icons.py` and stops if one
is missing. The mod gets an `info.json` saying what it does and a 1280 x 720
thumbnail drawn from its own files: each kind of animal with its icon. Only
the x2 graphics have the icons; at standard graphics the animals are the
game's, or the official mods' reindeer and golden sheep. Not yet tried in the
game (2026-12-02).

### Larger units

`Scale(factor)` (`mandala/scale.py`) is an operation of its own: it draws a
unit `factor` times as large around its anchor, so the unit stands where it
stood. Picture, player colour and shadow are scaled together:

* a pixel belongs to the unit when it is at least half covered, and takes the
  unit's colours, never the background's - no magenta or dark fringe;
* player colour pixels stay player colour pixels;
* the shadow keeps its darkness; where it ran under the unit, the picture does
  not show it, so it is carried in under the unit's edge first, which leaves
  no light rim next to the unit.

Checked on the hunted chickens, hares, peacock and pheasant at 1.5: the area
grows 2.28 times (2.25 expected), the height above and below the anchor 1.50
times, and the unit's middle lands within 0.65 pixels of where 1.5 times its
old place is. Enlarged, their texture is a little softer. The frames are
packed anew into the SLD, since none of their 4 x 4 blocks stays as it was.
Buildings are not scaled.

`scripts/mule_cart_smaller.py` draws the mule cart at three quarters of its
size (`FACTOR = 0.75`): all seven files of `input_data/4_units_animals/mule_cart` - standing,
walking, dying, decay, and its foundation, destruction and rubble, none of
them with a damage mask - to `output/4_units_animals/mule_cart`, named as the game's files.
Names of files after it run only those:

```powershell
.venv\Scripts\python.exe scripts\mule_cart_smaller.py
```

Width and height come out 0.750 of the original, the area 0.563, and the
cart's middle within a pixel of 0.75 of its old place. The 2,785 frames take
a minute on the PC; the SLD files are 28 MB together (47 MB before).

## Berry bushes on a dark tile

`TileShadow(size=1, darkness=45)` (`mandala/tile_shadow.py`) lays a shadow
over the tiles around the anchor, and grows the frame so they fit. With a
berry bush made smaller first, the bush stands out against the grass and the
tile it blocks can be seen at a glance:

```python
run("n_forage_bush_x2.sld", "out", [Scale(0.5), TileShadow()], to_sld=True, log=print)
```

* **The tiles** are a diamond around the anchor, `size` tiles along each side
  - the anchor on the corner where the four middle pixels meet, as a farm's
  middle. A pixel belongs to it when its centre lies inside or on the edge:
  one tile is 96 rows, 2 pixels wide at the top and bottom, 190 in the middle.
* **On the ground only**: where the data mask says there is nothing, and
  through shadows, where the darker of the two stays. The bush itself is never
  drawn over.

`scripts/berry_shadows.py` makes the old mod "[sempire] berries dark 50 210"
again: every bush at half its size (`Scale(0.5)`) on a tile in shadow (210, 0,
210), darkness 45 - the 50 and the 210 of the mod's name. All three stages
(full, `_66`, `_33`) of the berry bush, the fruit bush, the papaya and the
pineapple, from the game's own SLD files to `output/6_trees_plants_fish/berries`, named as the
game's files. The old mod gave the papaya and the pineapple copies of its berry
bush; here each is made from its own pictures, the same way. `PICTURES_OF`
draws a kind with another's pictures again (`{"papaya": "bush"}`):

```powershell
.venv\Scripts\python.exe scripts\berry_shadows.py
```

The twelve files take 3 seconds. Against the old mod, frame by frame: the
bush's outline around the anchor is the same within a pixel, 95 to 99 % of its
pixels are the same ones, and every pixel of the tile around it is in shadow.
The papaya and the pineapple come out at 0.48 to 0.51 of the game's size on
every side, on the same tile. How it differs from the old tool:

* The old bushes were scaled together with the magenta background, which left
  a pink rim on their leaves; `Scale` leaves none.
* The old tool told shadow from the picture's colour (red and blue above 166)
  and set it all to darkness 45 - also the bush's own shadow where it was a
  little darker than that, up to 88. Here the darker of the two stays.
* The old diamond missed about 55 pixels along its edges.
* In the SLD, the shadow comes out a few levels off (at most 11 of 255) in
  some 4 x 4 blocks where the tile meets the bush's soft shadow: an SLD block
  holds two shadow levels and steps between them. 99.7 % of the visible
  pixels are exact. The bush is packed anew, as every scaled frame is.

## Player ring

Draws a small ring on the ground around the unit, in the colour of the player
who owns it, and grows the frame so the ring fits. A herded chicken looks the
same for everybody; with the ring it shows whose it is, and changes colour when
it changes hands. There is no command for it on the command line; from Python:

```python
run("a_herd_chicken_white_idleA_x2.sld", "out", [PlayerRing()], to_sld=True, log=print)
```

`PlayerRing(tiles=0.15, width=3)`: the ring is a circle on the ground around
the anchor, `tiles` tiles to the middle of its stroke, `width` pixels thick -
the pixels of `RangeRing(tiles, width=width, footprint=0)`. What differs is how
it is drawn:

* **In the player's colour**, at full strength: green in the data mask, pure
  blue in the picture.
* **Behind the unit**: only where the frame shows nothing or a shadow. The
  unit's pixels are left alone, its player colour among them; the shadow at
  its feet gives way to the ring, which lies on the ground.

At 0.15 tiles the ring is 44 x 24 pixels around the anchor and runs behind the
chicken's body at the back.

**From an SLD the unit comes back exactly**, but for the SLD blocks of 4 x 4
pixels that it shares with the ring: those are packed anew, which moves a
colour of the unit there by a few levels of 255 at most, and drops the shadow
under the unit there, where it cannot be seen. A white chicken standing:

```
116673 of 188267 blocks were taken unchanged from a_herd_chicken_white_idleA_x2.sld.original;
the other 71594 hold pixels that are new or changed and were packed anew (picture 31557, shadow 8480, player colour 31557)
```

### As a Python script

`scripts/chicken_rings.py` gives the ring to the herded chickens as the old
tool did (`mandala2_chicken_herd.py`, the "[sempire] chickens" mod): black,
brown and white, standing (`idleA`, `idleB`) and walking (`walkA`), from
`input_data/4_units_animals/animals/game` to `output/4_units_animals/animals/chickens`, named as the game's files:

```powershell
.venv\Scripts\python.exe scripts\chicken_rings.py
```

Colours, animations, radius and width are settings at the top of the file.
The nine animations (7,206 frames) take 1.7 minutes on the PC; the SLD files
are 14 MB together, as the old mod's, the whole output folder with its SLX
projects 139 MB. Dying and dead chickens get no ring, as in the old mod, nor
do the hunted chickens: they belong to nobody.

How it differs from the old tool, which drew four quarter arcs of an ellipse
with Pillow, two of them moved a pixel by hand: the old ring's right half lay a
pixel further to the right, its lower half a pixel lower, and its top 2 pixels
lower than here. Here the ring mirrors itself left to right and top to bottom;
its left half is the old one to the pixel, and of the old ring's pixels 87 %
are the same. In the SLD the old ring's player colour has a slightly darker
base (grey 123 against 132 of 255), so the new one shows the player's colour a
shade lighter.

## Another number of frames

The game is told elsewhere how many frames a unit's animation has. A sprite
that takes the place of another - a hero's, shown for an ordinary unit - has
to have as many frames as the one it replaces, whatever its own animation has.
So some of its frames are shown several times in a row, or some are left out.

A file holds its frames direction by direction: 16 directions with the same
number of frames, and in the game's files one frame more at the end (16 x 60
+ 1 = 961 for the Mameluke). What is to happen is written down for one
direction, as the list of its frames in the order they are shown, numbered
from 1:

```python
from mandala import each, evenly, retime

each(1, 30, times=2)                    # 1 1 2 2 3 3 ... 30 30
each(1, 20) + each(21, 30, times=4)     # 1 2 ... 20, then 21 21 21 21 22 ... 30
each(1, times=60)                       # the first frame 60 times: standing still
evenly(45, 60)                          # 60 spread over 45: 1 2 3 3 4 5 6 6 ... 45 45
evenly(60, 30)                          # fewer: every second frame
evenly(45, 30)                          # 2 3 5 6 ... 44 45: always ends with the last frame
evenly(45, 30, keep="first")            # 1 2 4 5 ... 43 44: always starts with the first
each(9, 15, step=2)                     # 9 11 13 15
synced(45, 60, 26, 26)                  # frame 26 at place 26 (a blow on the unit's own frame):
                                        # 1 ... 26, then 27 ... 45 spread over the 34 places after

retime("u_cav_hero_jarl_walkA_x2.sld", "out/u_cam_mameluke_walkA_x2.sld", evenly(30, 60))
```

Every direction gets the same list, and what follows the last direction stays
at the end. `retime` writes the new SLD and names it as it is told to.

**The frames are not packed anew.** Each is taken from the source's SLD as it
is stored there, block for block, so the result holds the very pixels of the
source - picture, player colour and shadow. Only the canvas of a frame is cut
down to what is drawn in it. `retime` returns how many blocks it wrote and how
many of them it could not take over as they were (`packed_anew`; none, for the
game's files).

A range ring or an icon comes afterwards, with `run` on the new SLD: the
frames are in their final order then, and the unit still comes back exactly.

### As a Python script

`scripts/mameluke_heroes.py` shows the Mameluke as the old Jarl
(`u_cav_hero_jarl_...`, the game's files from before the Jarl became a unit of
its own) and the Elite Mameluke as Shah Ismail, both with a range ring of
3 tiles. The lists are those of the earlier mod, read off its files:

| The Mameluke's | from the Jarl's (frames a direction) | from Ismail's | Ring |
|----------------|--------------------------------------|---------------|------|
| idle           | 60: the first frame all along        | 45: every third frame twice | yes |
| walk           | 30: every frame twice                | 30: every frame twice | yes |
| attack A and B | 30: 1-20 once, 21-30 four times each | 30: 1-2 twice, 3-16 once, 17-30 three times each | yes |
| death          | 60: as it is                         | 45: every third frame twice | no |
| decay          | 30: every frame twice                | 30: every frame twice | no |

The heroes have one attack and the Mameluke two, so both of its attack files
show the same. The Jarl's idling has 60 frames of its own; `AS_IT_IS` in place
of `STILL` shows them.

```powershell
.venv\Scripts\python.exe scripts\mameluke_heroes.py
```

The script reads the number of frames from the game's own Mameluke file
(`input_data/4_units_animals/mameluke/mame`, `mame_elite`) and stops when a list would give
another. The results go to `output/4_units_animals/mameluke`, named as the Mameluke's files:
`<name>.sld` for the game, `retimed/<name>.sld` the same without a ring, and
the SLX projects of the animations with a ring. Lists, range, darkness and
width are settings at the top of the file. The ring is a faint shadow there
(darkness 51 of 255), as in the earlier mod; 255 makes it black like the
mangonel's.

All twelve animations take 3.8 minutes on the PC with 12 processes: 27 s for
one with a ring, 3 to 5 s for one without. The twelve SLD files are 152 MB
together, the whole output folder with its SLX projects 800 MB.

### Units shown as heroes

`scripts/unit_conversions.py` shows 25 ordinary units as heroes (or as the
Chronicles' units), without rings: every animation of the unit gets the
hero's frames, as many a direction as the unit's own file has, under the
unit's file name. Then all the files, with eight portraits, go into one mod folder,
`output/4_units_animals/units_as_heroes/conversions/mod/[sempire] units as heroes`, which goes as it is into the
game's `mods\local`.

| Unit (the game's files) | Shown as (the hero's files) | Earlier mod |
|-------------------------|-----------------------------|-------------|
| scout (`u_cav_scout`) | Robert Guiscard (`u_cav_hero_robert_guiscard`) | 1 scout guiscard |
| light cavalry (`u_cav_light`) | the envoy (`u_cav_hero_envoy`) | 2 light cav to envoy |
| hussar (`u_cav_hussar`) | the Asian hero (`u_cav_hero_asian`) | 3 hussar to asian hero |
| cavalry archer (`u_cav_archer`) | Girgen Khan (`u_cav_hero_girgen`) | cav arch to khan |
| heavy cavalry archer (`u_cav_archer_heavy`) | Kotyan Khan (`u_cav_hero_kotyan`) | cav arch to khan |
| militia (`u_inf_militia`) | the hippeus (`u_inf_hippeus`), with its portrait | chronicles |
| man-at-arms (`u_inf_manatarms`) | Themistocles (`u_inf_hero_themistocles`), with his portrait | chronicles |
| long swordsman (`u_inf_longswordsman`) | Ivaylo (`u_inf_hero_ivaylo`) | militia 3 ivaylo |
| two-handed swordsman (`u_inf_twohandedswordsman`) | Ataulf (`u_inf_hero_ataulf`) | militia 4-ataulf |
| champion (`u_inf_champion`) | the strategos (`u_inf_strategos`) | chronicles |
| archer (`u_arc_archer`) | the bowman (`u_arc_bowman`) | chronicles |
| crossbowman (`u_arc_crossbowman`) | the gastraphetoros (`u_arc_gastraphetes`) | chronicles |
| arbalester (`u_arc_arbalest`) | the recurve bowman (`u_arc_recurve_bowman`): the chronicles' arbalester of the earlier mod | chronicles |
| skirmisher (`u_arc_skirmisher`) | the Chronicles' skirmisher (`u_arc_ant_skirmisher`), with its portrait | none |
| elite skirmisher (`u_arc_eliteskirmisher`) | the Chronicles' elite skirmisher (`u_arc_ant_elite_skirmisher`), with its portrait | none |
| spearman (`u_inf_spearman`) | the elite guardsman (`u_inf_elite_guardsman`), with its portrait | none |
| pikeman (`u_inf_pikeman`) | the heavy pikeman (`u_inf_heavypikeman`), with its portrait | heavy-pikeman |
| steppe lancer (`u_cav_steppe_lancer`) | the hero savar (`u_cav_hero_savar`) | steppe as savar |
| knight (`u_cav_knight`) | Aristagoras (`u_cav_hero_aristagoras`) | chronicles |
| cavalier (`u_cav_cavalier`) | the Frankish paladin (`u_cav_hero_frankish_paladin`) | frankish_as_cavalier |
| paladin (`u_cav_paladin`) | Vytautas (`u_cav_hero_vytautas`) | vytutas_as_paladin |
| janissary (`u_arc_janissary`) | the royal janissary (`u_arc_royaljanissary`), with its portrait | royal janissary as janniarsy |
| samurai (`u_inf_samurai`) | the ninja (`u_inf_ninja`), with its portrait | ninja-samurai |
| elite elephant archer (`u_ele_elephant_archer_elite`) | Dagnajan (`u_ele_hero_dagnajan`) | elite-elephant-archer upgrade |
| elite genitour (`u_cav_genitour_elite`); the genitour stays the game's | Tariq ibn Ziyad (`u_cav_hero_tariq`) | genitour-tariq |

```powershell
.venv\Scripts\python.exe scripts\unit_conversions.py collect
.venv\Scripts\python.exe scripts\unit_conversions.py
```

`collect` copies the files it works from into `input_data/4_units_animals/units_as_heroes/units/<name>/`:
`hero/` the hero's x2 files from the game, `game/` the unit's x2 files from
the game (they say how many frames the game counts on), `old/` the same files
of the earlier mod (`[sempire] ...` in `mods\local`, only read). Names of
conversions after the script run only those, without making the mod;
`mod` only makes the mod from what is in `output/4_units_animals/units_as_heroes/conversions/<name>/`. Only x2
files, as the earlier mods ("only uhd").

**How many frames.** The game's data file says how many frames a direction
each animation has, and 16 directions; the unit's SLD file holds them, and
some files one frame more at the end that is never shown. Each result has
as many as the unit's file: that extra frame is the hero's where both have
one, left out where the unit's file has none, and a copy of the first frame
where only the unit's file has one.

**The lists are the earlier mods'.** Their frame orders were made by hand in
SLX Studio. `scripts/read_frame_lists.py` read them off their files: every
frame of an earlier mod's file laid over the hero's frames of the same
direction, the closest is the one it shows (`output/4_units_animals/units_as_heroes/conversions/frame_lists.json`,
`frame_lists.txt`). The earlier mods were made from older SMX files, so the
pixels are close (a difference of 0.0000 to 0.0008), not equal; another
picture differs by 0.01 or more. Most lists are regular: the hero's frames as
they are (`SAME_30` ...), `evenly(45, 60)`, every second or third frame left
out (`evenly(60, 30, keep="first")`, `evenly(45, 30, keep="first")`). Made
by hand: the attacks of the scout, the heavy cavalry archer and the cavalier.
Where an animation has more than one file (idleA, idleB, ...) and the hero
fewer, the earlier mod showed the same one for them.

Where the script does not follow the earlier mods:

* The militia's idleB (60 frames) was not in the earlier mod; it is the
  hippeus' idling as it is.
* The spearman had no earlier mod. The elite guardsman's animations have as
  many frames as the spearman's, so they are shown as they are; his one
  idling stands for all three of the spearman's (idleA, idleB, idleC), as the
  heavy pikeman's idleB does for the pikeman's idleC.
* The skirmishers (2026-12-02) had no earlier mod either. The Chronicles'
  skirmishers (`u_arc_ant_...`: the game's units 7 and 6 for the Athenians,
  Spartans, Achaemenids, Macedonians, Thracians and Puru) have as many frames
  a direction as the game's (attack 45, death, decay and walk 30, idle 60)
  and the same frame durations, so they are shown as they are; nothing in
  the SLD files needs converting. The one exception is the elite attack (see
  "Resynced attacks"). The elite's one idling stands for both of the elite
  skirmisher's (idleA, idleB; both nearly still). The Chronicles' plain
  skirmisher has an `attackB` that its data does not use; the game's
  skirmisher has no second attack, so it is left out. The imperial
  skirmisher (`u_arc_imperialskirmisher`) has no Chronicles counterpart and
  stays as the game has it.
* The cavalier's idleA and idleC were the paladin's idleB, spread from 45 to
  60 frames, in every second direction; in the other directions the earlier
  mod shows an idling (the horse turning its head) that the hero's files of
  today do not have. Here it is idleB, spread as before, in every direction.

**Tariq's death is broken in the game's file**: 898 frames where its data
says 16 directions of 60 (961). Directions 0 to 13 are there with their 60
frames (0-839), direction 14 without its last two (840-897), direction 15 not
at all. As in the earlier mod, direction 14 ends on the frames it has and
direction 15 shows direction 14's, so it faces 22.5 degrees off while the
unit dies. A hero's file like that is described in the script by where each
direction's frames are (`directions=`), and a list can be given for every
direction on its own (16 lists in place of one).

The other hero files were checked frame by frame (missing, empty and repeated
frames, direction boundaries, the motion against the other directions): the
bowman's are whole, as are all others in use, but for the last five frames of
the recurve bowman's decay in direction 15, which are the same (the corpse
stops sinking a moment early; the earlier mod had it so). The ninja's
`attack01` file is a stray piece of its attack and is not used.

`scripts/check_unit_conversions.py` checks the results: as many frames as the
game's files, and laid over the earlier mods' frame by frame. All 22 take
7 seconds on super; the 126 SLD files are 613 MB. The spearman (23rd) takes
19 s on the PC on its own. All 25 (144 files) take 6.3 s on super.

`scripts/animation_compare.py` makes a page that plays two versions of the
same SLD files side by side (by default the earlier mods' cavalier and paladin
idles in `output/4_units_animals/units_as_heroes/cav_compare/cav-old` against the new ones in `cav-new`; other
folders and animations with `--old`, `--new`, `--out`, `--only`). It shows one
direction or all 16, frame by frame at any speed, where the two show another
picture, and which of the hero's frames each version shows (the old ones as
`read_frame_lists.py` found them). The four idle files take 7 s on super;
open `index.html` of the result in a browser. The comparison of 2026-11-30:
the paladin's idles are the same picture in every frame; the cavalier's idleA
differs in the even directions and idleC in the odd ones, and the new files
play the hero's idleB in all 16.

What the earlier cavalier idles are (checked 2026-12-01): the Frankish
paladin's idles of January 2022, each 45 frames stretched evenly to 60 - old
idleA is his idleA of then, old idleC his idleB of then, in all 16 directions.
None of the generator's patterns in `old_mandala_parts` was used. The user's
2022 projects in `old_mandala_models/frankish-cavalier/frank-org-and-transf`
show it directly: `u_cav_cavalier_idleA_x2 721-961/u_cav_cavalier_idleA_x2.slx`
(2022-04-04) lists the hero's idleA frames 0001-0721 with every third one
doubled (`..._0003.dup001.bmp`), the idleC project the same of his idleB, and
their SMX files are the old cavalier SLDs (pictures laid over each other
overlap 1.000 in all 961 frames). The hero's frames of 2022-01-27 there
(`u_cav_hero_frankish_paladin_idle{A,B}_x2`, BMPs) are the old SLDs' frames
too (overlap 1.000; another picture overlaps about 0.6). The generator's pattern
versions v2-v8 (`idle_from_vytuas`, 2022-04-05; `aoe2_processors.py` and the
comment in `units/frankish_paladin_to_paladin_or_cavalier.py` chose v6) came
after and did not go into the mod; `vyutas-as-cavalier` (February-March 2022) is
an earlier try with Vytautas as the cavalier.

The game has changed the paladin since: his idleA is now another movement (the
same as Bernard's idleA), and his idleB holds the idleB of 2022 in the 8 even
directions but the idleA of 2022 in the 8 odd ones. So of the 2022 idles,
today's files still hold idleB's even directions (the paladin's idleB) and odd
ones (only as Bernard's idleB: Bernard is the paladin's model with gold armour)
and idleA's odd directions (the paladin's idleB); idleA's even directions are
in no game file any more, only in the old SLD.

Which idle plays when (game data, `empires2_x2_p1.dat`, 2026-12-01): a unit has
two standing graphics; the cavalier's are idleC first, idleA second (the pair
1049, 1050 in its records), the Frankish paladin's idleA first, idleB second
(3449, 3448). How much the horse moves in one loop (mean squared change between
neighbouring frames, summed): the game cavalier's idleC 12 (nearly still) and
idleA 173; the paladin's idleA of today 18 (nearly still) and idleB 257; his
idleA and idleB of 2022 264 and 263 - so in 2022 both of the cavalier's idles
were the lively kind, which is the "skittish horse" the user saw. Timing: the
cavalier's idles are 60 frames x 0.05 s = 3.0 s, the paladin's 45 x 0.0778 s =
3.5 s, so `evenly(45, 60)` plays the hero 17% faster than his own; holding frames
(the generator's patterns) would make the movement itself faster still. All
these idles loop cleanly (last frame to first no bigger than a usual step). The
SLD update left the attack alone: the paladin's attackA and the cavalier's own
attackA are the pictures of 2022 (overlap 1.000 and 0.999), and the attack list
read off the earlier mod, is the generator's pattern 5, which puts the
paladin's hit (frame 33) at frame 31 of 60. The data plays the cavalier
attack's hit sound at its frame 26 of 60 and the paladin's own at his frame 26
of 45 (frame 24 after pattern 5, 34 after a plain `evenly(45, 60)`). Since
2026-12-01 the table has `synced(45, 60, 26, 26)` there, which shows it at 26;
pattern 5 is kept in `EARLIER_ATTACKS` (below).

The game data of 2022 (`old_mandala_models/empires2_x2_p1.dat`, VER 7.5, from
the user) against today's (VER 8.9): the pictures stayed, the attack timing did
not. The cavalier's attack was 60 frames x 0.0225 s with its hit sound at frame
30; now 60 x 0.0258 s with it at frame 26 - the sound comes at about the same
time (0.65 s), the animation runs 15% slower. Pattern 5 put the paladin's hit
(frame 33) at frame 31, one after the sound of then; today that is 5 frames
(0.13 s) after the sound. The paladin unit's attack (Vytautas, frames as they
are) was in step in 2022 (sound at 21, Vytautas's own at 21) and is not now
(sound at 13, 8 frames = 0.41 s before Vytautas's 21). Changed the same way: the
scout (sound 9 -> 11, slower), light cavalry (21 -> 10), hussar (15 -> 10),
knight (15 -> 13), steppe lancer (15 -> 14), spearman (12 -> 9), and the
ninja's own sound (42 -> 25); the heavy cavalry archer (Kotyan's pattern) and
all idles, walks and deaths checked are unchanged. Vytautas is another model
(plumed helmet, no lance); he walks like Bernard, but his idles are other
movements.

**Resynced attacks.** Of the 25 attacks, 17 showed the hero's blow or shot
more than a frame from the unit's own in today's game data; their lists are now
`synced(hero's frames, unit's frames, hero's moment, unit's moment)`, which
shows his moment on the unit's frame (the user's choice, 2026-12-01). The earlier mods' lists of those 17 stay in `EARLIER_ATTACKS` in
`unit_conversions.py`, and `earlier()` gives the conversions with them. The
man-at-arms, long swordsman (both), crossbowman, pikeman, samurai, elephant
archer and genitour were within a frame and kept their lists. The moments come
from the game data (`mandala/genie.py`): a shooter's projectile leaves on its
record's frame delay (the cavalry archer's graphic is named by two kinds of
record, `CVRCH` at 35 and `RCARCA` at 17; the one at the graphic's sound, 35,
is the cavalry archer's), a blow has nothing but the attack graphic's sound.
`synced` never shows the hero's moment before its place: where spreading the
frames out would hold it a place early (the janissary, `synced(30, 30, 5, 12)`,
and the heavy cavalry archer, `synced(45, 60, 23, 46)`: their first resynced
files showed it so), the frames before it share the places before it instead.

The skirmishers (added 2026-12-02, 27 attacks now): all four animations, the
game's two and the Chronicles' two, throw on the same frame of 45 (the javelin
leaves the hand between frames 13 and 14, checked in several directions). The game's
skirmishers and the Chronicles' plain one let the projectile go on frame 19 at
0.0267 s a frame, so the plain one is in step as it is. The Chronicles' elite
plays the same 45 frames at 0.0362 s and lets go on 14: the same 0.51 s
after the attack begins, and on his throw. With the game's elite skirmisher data
(19, 0.0267 s) his frames as they are would let go 5 frames after his hand;
`synced(45, 45, 14, 19)` shows his 14 on place 19, so the windup takes
those 0.51 s, as in the Chronicles, and the follow-through is shorter
(`EARLIER_ATTACKS` keeps his frames as they are). His graphic still plays its sound on
19, so `units_mods.moment` now keeps shot records that are not near the
graphic's sound when they are most of its records (his 6 of 6). The militia's
graphic, named by 126 genitour records of 309, still goes by its sound.

**Both versions to try in the game.** `scripts/units_mods.py` (15 s on super,
after `unit_conversions.py`; `--data`, `--data-2022` for the copies of the data
there) writes `output/4_units_animals/units_as_heroes/mods`: `2_attack_resynced/[sempire] units as heroes
resynced` (the files of `output/4_units_animals/units_as_heroes/conversions/mod` under another name) and
`1_earlier_attacks/[sempire] units as heroes earlier attacks` (the attacks of
`EARLIER_ATTACKS`; its `files/` are the results it is made of); `UNITS_MODS.md`
there gives every attack's timing with both lists. If the game data changes
again, the run names every attack of the table that is out of step and the
list that would put it right.

**Idles** (`scripts/idle_survey.py`, 6 s on super, `output/4_units_animals/units_as_heroes/mods/IDLES.md`):
every idle file the game has for the 25 units is replaced (none left out).
New since 2022 on the units' side: the spearman's idleB and idleC, the
pikeman's idleC, the samurai's idleB and the elite genitour's own idleA - the
earlier mods have them too, but for the militia: its earlier mod (Hippeus)
lacks its idleB, which is the militia's first standing graphic (nearly still),
so there the militia most likely showed its own sprite while it stood (how
often the game plays each standing graphic is not in the data). A unit's first
standing graphic is mostly the still one, the second the lively one; the
conversions put still on still and lively on lively wherever the hero has
both (scout, light cavalry, cavalry archer, heavy cavalry archer, paladin,
and the cavalier since the swap above); where the hero has one idle (Savar,
Aristagoras, Hippeus, the elite guardsman, the ninja) both slots show it, so
the steppe lancer and the knight lose the lively idles the game gives them.
Unused: the lively idleB of the Asian hero and of Dagnajan, whose units have
one idle.

**Portraits.** A portrait is the hero's icon from the game's
`widgetui/textures/ingame/units` under the number of the unit's icon (the
"Picture Index" of the unit in `resources/_common/dat/CivTechTrees/*.json`):
011 (pikeman) is the game's 136 (heavy pikeman), 031 (spearman) the game's
606 (elite guardsman), 020 (skirmisher) and 021 (elite skirmisher) the game's
617 and 618 (the Chronicles' skirmishers), all byte for byte; 039 and 044 came from the earlier
mods, 008 and 010 from the user.

## Labels from an old mod (building foundations)

Anne HK's mod "Building Foundation Label (with Player Color)" puts a sign at
the front corner of every building foundation: the building's icon in white
on the player's colour. She drew it in 2021 onto the foundations of that time,
as SMX files; the old mod `[sempire] Building Foundation Label (with Player
Color) - farms` in the game's `mods\local` holds them made into SLD files, and
her SMX files in `anne_orgs`. An SMX has a palette of 1024 colours, so all of
the foundation came out a little off the game's true colours, and the damage
mask is the one of 2021.

`mandala.label` starts from the game's own SLD instead and takes only the
sign from the old file. `find_label(game_frame, old_frame)` lays the two
frames over each other at their anchors and finds what the old one shows that
the game's does not:

* pixels that stand out: solid where the game's frame has nothing or only
  shadow, player colour where the game has a plain pixel or the other way
  round, or more than 60 off the game's colour in a channel (the palette alone
  puts most pixels about 10 off, a few more than 60, here and there);
* of those, the largest group lying together - the sign; the scattered rest is
  the palette's noise (no other group has more than 200 pixels, the sign about
  8,500, the castle's 34,000);
* the label: every solid pixel of the old frame inside the outline drawn
  tightly around that group (its convex hull), so the sign is taken whole,
  even where one of its pixels happens to have the game's colour.

`Label` lays it onto a frame, damage mask included; `Labels((label1, label2,
label3))` gives each frame of a sprite its own (a foundation has three, one a
stage of building). Everything outside the label is the game's, and with the
game's SLD as the source it comes back exactly: only the SLD blocks the sign
touches are packed anew.

`scripts/foundation_labels.py` does it for the 20 foundations of the old mod
and its castle with the banner (taken from the old mod's own SLD, as there is
no SMX of it; Anne's castle sign goes along as `..._castle_x2_non_daut.sld`,
which the game does not load, as in the old mod):

```powershell
.venv\Scripts\python.exe scripts\foundation_labels.py collect
.venv\Scripts\python.exe scripts\foundation_labels.py
```

`collect` copies the inputs into `input_data/5_buildings_walls/foundations` (`org`: the game's
files, `old`: the old mod's, `old/anne_orgs`: Anne's SMX). The run writes
`output/5_buildings_walls/foundations/<name>.sld`, the mod folder `output/5_buildings_walls/foundations/mod/[sempire]
Building Foundation Label (with Player Color) - farms` and two pictures of
every foundation's last stage (`foundation_labels.py pictures` draws only
them again):

* `preview.png`: the old mod's left, the new right;
* `differences.png`: the two and a third that marks every pixel either shows -
  grey the same, yellow a colour more than 30 off in a channel (the old
  palette: 4-8% of a foundation's pixels), red a pixel in one only or player
  colour against plain (17-116 a foundation), cyan shadow in one only (90-560,
  the shadow's edge), blue the sign. The siege workshop stands out: the game
  redrew it after 2021, 1,552 red pixels and 3,852 cyan. The damage masks are
  not compared.

### The palisade wall

Anne HK's "New Palisade Wall (with Player Color) No Flags version" (`[sempire]
sld 55841_Anne_HK - ...` in `mods\local`, SMX of 2022 in its `smx` folder)
shows the palisade wall as a low square fence, the same in all five frames of
`b_dark_wall_palisade`, and empties `b_dark_wall_palisade_flag`. The fence is
the game's own: frame 3 of `b_scen_fence`, the scenario fence, at the same
place to the pixel. All Anne added is a panel in the player's colour between
its two front rails; the rest is the fence in palette colours (a median of 16
of 255 off).

`scripts/palisade_wall.py` builds both sizes, x1 and x2, from the game's files:

```powershell
.venv\Scripts\python.exe scripts\palisade_wall.py collect
.venv\Scripts\python.exe scripts\palisade_wall.py
```

* `sld.pick_frames` writes the fence's frame 3 five times over, every block
  taken over byte for byte (`output/5_buildings_walls/palisade/fence/`);
* `find_label(fence, anne, hull=False)` finds the panel: as it lies in two
  pieces around the inside of the fence, the outline the signs are cut with
  would take that too, so the label is the pixels that stand out themselves,
  in groups of at least 50 (the two pieces: about 1,550 pixels each at x2,
  2,117 in all, of which 5 plain pixels at their edges; the palette's noise:
  groups of at most 31). Laid onto every frame, it changes only the SLD
  blocks it lies in;
* the flags: the game's flag file with every frame emptied, 450 frames as the
  game has now.

The run takes 16 seconds and writes the mod folder into `output/5_buildings_walls/palisade/mod`
and `output/5_buildings_walls/palisade/differences.png` (as for the foundations, the walls drawn
3 and 6 times as large). Against the old mod: 8% of the pixels are more than
30 off (the old palette), 84 (x2) and 39 (x1) are shadow in one only, 2 other.
The old x2 wall had no damage mask at all; now the fence has the game's and
the panel none (Anne's x2 SMX has none to take; her x1 panel's goes along).
The files are larger than the old mod's (x2: 101 KB against 19 KB, the game's
palisade 126 KB): the old ones store frames 2 to 5 as repeats of the first.

### The fish border (an addition in every frame of an animation)

Anne HK's "Bold Fish Border" (subscribed mod 72359, SMX of 2026-03, copied into
`input_data/6_trees_plants_fish/old_visual_mods`) draws a thick ring around
every fish's tiles - light blue, gold around the whale, which also gets a heap
of treasure - into the fish's surface file (`a_fish_<fish>_x1/x2`), the layer
the game draws over the fish under water (`..._underwater_...`). Her
under-water files are the game's pixels in palette colours (a mean of 9 to 30
off; her blue marlin is grey), her whale's under-water file the game's own.

The fish swim through the ring, so it is not one patch in one frame:
`find_overlay(game_frames, old_frames)` takes a pixel for the addition when it
stands out (as for `find_label`) in at least half of the frames, which leaves
out the fish wherever they swim, with the old frames' colour (the median over
the frames in which the game's has nothing there). The `Overlay` it gives lies
under the frame's own picture: its pixels go only where the frame has none.

Two of her surface files lie elsewhere than the game's. Her perch is 55
pixels lower (x2; 30 at x1): the game's perch shoal swims about 57 pixels
below the anchor while its jumps come up at the anchor, and she moved jumps
and ring down onto the shoal. Her whale is 2 pixels higher (1 at x1). The
script finds that by matching her frames, without the ring, against the
game's (cross-correlation, the shift most frames agree on) and moves the
game's file there first: `sld.move(source, target, right, down)` changes only
the anchors and takes every block over byte for byte, by any number of
pixels (the pipeline packs a frame anew when it moves by other than a
multiple of 4).

```powershell
.venv\Scripts\python.exe scripts\fish_border.py collect
.venv\Scripts\python.exe scripts\fish_border.py
```

`collect` copies the game's fish and her files into `input_data/6_trees_plants_fish/fish_border`
(`org`, `old`, `old/mod`). A run (48 s on super, both sizes) writes
`output/6_trees_plants_fish/fish_border/<fish>.sld`, `moved/` (perch and whale, moved), the mod
folder `mod/[sempire] Bold Fish Border (proper SLD) - from 72359_Anne_HK - Bold
Fish Border` (the 20 surface files: the game's under-water files are used as
they are; named, with author "Anne HK; rebuilt by [sempire]" and a description
of what is different, as the Short Walls), `check.txt` and
`compare_1/2.png` (her fish | the new | the game's, five frames each). The
check: her frames now lie where the new ones do; at most 17 pixels of a frame
are hers only, the game's pixels away from the ring are unchanged, and next to
the ring (4 px) up to 9% of them (box turtles; whale 2%, most under 1%) are
more than 40 off: the SLD packs a block of 4 x 4 pixels in at most four
colours, and a block shared by ring and fish is packed anew.

## Small trees on a dark tile (Anne HK's Selected Small Trees)

Anne HK's "Selected Small Trees with Grid Shadow" (subscribed mod 22781, SMX of
2026-09) shows every tree small on a darkened tile. Matching her frames
against every frame of every game tree, shrunk to her tree's size, shows how
she made them: each is one of the game's frames shrunk around its anchor - to
0.42 (the oaks), 0.40, 0.50, 0.37 (rainforest) or 0.75 (bamboo, reeds) - with
its own shadow at about a third of its darkness, laid over the tile diamond
(darkness 26 mostly; 18-20 under bamboo and reeds, 33-38 under the snowy
trees, the mangrove and the felled trees), the two shadows letting each other
show through. Many kinds take another kind's trees: the bushes, green oak,
the green Asian maple and most scenario trees are oaks, the autumn Asian
maple is the autumn oak, cypress (x2) and Italian pine are olives, jungle and
wax palm are palms, the snowy autumn oak is the snowy pine. Her x1 files do
not always follow the x2 ones (her x1 cypress is a cypress). Her felled
generic and lush bamboo trees, three felled bamboo, three dead trees and
three reeds are retouched past a plain shrink and are taken as she drew
them; her stumps are empty frames. Two of her files are called
`n_tree_scenario_d_x2 .smx` and `..._j_x2 .smx`, with a space, so the game
never loaded them; here they have their right names.

New operations for it: `TileShadow(..., over=True)` lays the tile's shadow
over the object's own (each lets the other through, instead of the darker
one staying), `ShadowStrength(factor)` makes a frame's shadow lighter or
darker, `Moved(right, down)` draws a frame elsewhere around its anchor, and
`EachFrame(operations)` gives every frame operations of its own.

```powershell
.venv\Scripts\python.exe scripts\small_trees.py collect
.venv\Scripts\python.exe scripts\small_trees.py
```

`collect` copies the game's trees and her files into `input_data/6_trees_plants_fish/small_trees`.
A run (46 s on super) finds the sources per size (`recipe.json`; an x1 frame
that matches nothing takes its x2 frame's source), lines the chosen game
frames up block for block (`picked/`), shrinks, shades, places and lays every
frame on its tile, and writes `output/6_trees_plants_fish/small_trees/<tree>.sld`, the mod folder
`mod/[sempire] Small Trees (proper SLD) - from 22781_Anne_HK - Selected Small
Trees with Grid Shadow` (named and described as the fish border's; 102 SLD
files, and her 8 empty stump SMX files as they are: the converter writes
an empty frame with an empty picture layer, the game's own empty frames have
none, and that has not been tried in the game), `check.txt` and
`compare_<n>.png` (hers | the new | the game's own tree). Against hers, what a
tree draws overlaps by a median of 0.82-0.97 at x2 for most kinds (thin dead
trees, reeds and bamboo 0.6-0.8, her palette and her resampling against the
new one), the shadows on the ground by a median of 0-7 of 255.

## Particle mods

Not sprites: a particle (the relic's glow, the smoke behind a shot, the flash
when a unit is converted) is a JSON file of settings in
`resources/_common/particles`, named as the game's own, and its pictures a DDS
atlas in `textures/atlases` beside a TexturePacker JSON of where each frame
lies. A mod's file replaces the game's as a whole, settings the game has added
since included; anything under another name, in another folder or in a mod
inside the mod is not loaded.

`scripts/particle_mods.py` brings three old mods (copies in
`input_data/7_effects/particle_mods/old_mods`, the same as in the game's `mods\local`
on 2026-11-30) up to date and writes them into `output/7_effects/particle_mods`, each a
folder that goes as it is into `mods\local`. The old mods count as v1; each
new folder and its title in the game carry its version, and its `info.json` a
description of what changed. `output/7_effects/particle_mods/PARTICLE_MODS.md` describes
every version, setting by setting (written by hand, like the town center's
`TC_DARK_VERSIONS.md`).

```powershell
.venv\Scripts\python.exe scripts\particle_mods.py
```

| Mod | What changes | Size |
|-----|--------------|------|
| `[sempire] relic glow sun light v2` | `relic_glow`: StartMode Fade, SortBias 100, Timer Real, DimInFog false, as the game's; the atlas 4096 x 2048 instead of 4096 x 4096 (its frames reach row 1420, the rest is empty; the pixels kept are the same) | 16.8 -> 8.4 MB |
| `[sempire]Lightning Conversion plus fx v2` | `unit_conversion_*`: Timer Real; left out: three uncompressed atlases no particle uses (100 MB) and the two official mods kept inside it | 117.9 -> 8.5 MB |
| `[sempire] photon-laser v2` | `smoke_trail_gunpowder`: the game's fade-out, AlphaStart 0.6 -> AlphaEnd 0; left out: the renamed muzzle flash, the backup file, the folder `particles — kopia - laser` (none loaded) | 2 files |
| `[sempire] photon-laser v3 aligned` | v2 with `ImageAngles` 16 and no spin, so each piece shows the laser frame of its direction (v2 plays all 16 directions in turn, spinning); replaces the same file, so only one of the two can be on | 2 files |

Not taken from the game's files: `DisplayLevel` High (it may hide the effect
at lower effect settings) and the conversion's `StartDelay2` 0.5 (the
lightning up to half a second late). Tried in the game on 2026-11-30 and
liked: the relic glow v2, the Lightning Conversion v2 and the photon-laser v3
(installed under the old folder names, before the versions were added).

Two official particle mods of 2020 got the same treatment on 2026-12-04, by
`scripts/official_particle_mods.py`, from their copies in
`input_data/9_event_mods/events` (the official mods count as v1):

| Mod | What changed |
|-----|--------------|
| `[sempire] official 15544_[Mayhem] Calculating Research FX v2` | `building_researching_glow_*`: `StartMode` Fade, `SortBias` 100, `Timer` Real, as the game's own research glow |
| `[sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2` | `upgrade_building_*`: `Timer` Real, as the game's own upgrade effect; `building_research_complete_*` as they were |

Not taken, as before: `DisplayLevel` High, the start delay (`StartDelay2`
0.2) and the game's `Alpha` values and fades, which are set for its own faint
glow; the confetti plays to its end (`StopMode` Complete). Atlases and
thumbnails are the official files. Both are in `mods\local` since 2026-12-04,
not yet tried; each replaces the same files as its official mod, which has to
be off.

`mandala.dds.cut_height(data, height)` keeps the top rows of a DXT1/3/5
texture without packing anything anew: such a texture is stored as rows of
4 x 4 blocks from the top down.

### The relic's sun made again (v3)

The relic glow mod is the user's own (2024): the sun of the official
"[SunFestival] Relic Sun Marker" (94225, in
`dds/dds-original-mods`) over the game's beam of light, baked into one atlas
(a particle draws one atlas; the game's `Sprites` lists pick one picture at
random). `scripts/relic_sun_mod.py` makes it anew from those two sources,
with what v2's frames showed to be wrong put right: the beam under the sun as
a layer of light (v2 took each pixel whole from one picture, so the beam made
dark streaks in the glow and vanished inside the sun's box), a round glow
(the official sun's is cut by a square box), loops without a jump (crossfaded
starts), the beam's frames blended at the exact time instead of repeated by a
pattern, the beam at the game's `Alpha` 2, the sun on the official anchor,
transparent pixels in the colour of their neighbours. It writes two mods into
`output/7_effects/particle_mods`, `[sempire] relic glow sun light v3` (the beam one
round a loop, as v2) and `... v3 fast beam` (two rounds, about the game's
speed), and `relic glow v3 previews` (a frame of v2 and both, and a GIF of
each at the game's speed, in the fog and on grass).

```powershell
.venv\Scripts\python.exe scripts\relic_sun_mod.py collect
```

copies the game's relic glow into `input_data/7_effects/particle_mods/relic_sun/game` (on the PC);
then the script without arguments builds, anywhere (on super 38 s, 2026-12-02).

It packs its own atlas: one frame size for all (their joint box), each frame
in cells of whole 4 x 4 blocks, and the frame list in the game's
(TexturePacker's) layout; the game reads only the frames (its own
`rope.json` has no `meta`). `mandala.dds.dxt5_file(rgba)` writes the DXT5:
Pillow can, but its end values are the block's extremes, about twice the
error of TexturePacker's on the glow (alpha 1.9 against 0.9) and up to 96 off
in blue; fitted end values bring it below TexturePacker's (premultiplied rms
1.3 / 1.7 / 2.6 / 0.85 for R G B A on the relic, v2's atlas 1.4 / 1.8 / 3.6 /
0.9). The header is field for field the game's.

## Unit icons on a coloured background (Unit Icon Highlighter)

The "Unit Icon Highlighter" mods (Pasatho; Guaymallen2276's animals and
monks; HeavenlyChorus's Monks - Updated; copies in
`input_data/1_interface/icon_highlighter`) put a plain colour behind a unit's icon in
the selection panel: blue villagers, yellow trade, green fishing ships, grey
siege, purple monks, red herd animals, heroes with a gold band. A file is the
game's icon `widgetui/textures/ingame/units/NNN_50730.dds` under the same
number, so it changes the icon of every unit that uses that number. Which
units those are is read from the game's `empires2_x2_p1.dat` (each unit's
icon, civ by civ): the regional monks and trade carts have one number per
group of civs, the Chronicles civs and Puru their own villagers and monk.

`scripts/icon_highlighter_mods.py` makes three mods of them into
`output/1_interface/icon_highlighter`, each a folder for `mods\local`, beside a
picture of its contents (`<mod>.png`: every icon next to the game's, with
the units and civs it is for and where it comes from):

| Mod | Icons | Taken from the old mods | Made from the game's icon |
|-----|-------|-------------------------|---------------------------|
| `[sempire] icon highlighter - villagers and trade` | 36 | Pasatho: villagers and their tasks, trade carts, Trade Cog, Ox Wagon, Fishing Ship | the villagers of the Chronicles civs and Puru (675-680, 695-700), Donkey, Junk, Merchant Ship, Ox Cart |
| `[sempire] icon highlighter - herd animals` | 10 | Pasatho (= Guaymallen's eight, and the chicken) | Capybara |
| `[sempire] icon highlighter - monks and priests` | 25 | Monks - Updated (all its 18 but 311), Pasatho's Pagan Priest | the monk of the Chronicles civs and Puru (629), Friar Tuck / Archbishop (311), Imam, Jadwiga, Tamar, Yu Ji, Zhang Jue |

```powershell
.venv\Scripts\python.exe scripts\icon_highlighter_mods.py
```

Choices in it: of the monks both Pasatho and HeavenlyChorus drew, the latter's
(newer cut-outs, the Warrior Priest on the same purple as the rest); 311 made
anew, as the old mods' picture is an older icon of the game's (a black tunic
where the game's has the light one that takes the player's colour); the
Chronicles villagers keep the game's small resource above them (Pasatho
redrew the other civs' task icons with a large one). Left out: the horses,
camels, alpaca and Bucephalus (controlled animals in the data, not livestock)
and icon 337 (a wooden mannequin, unit `VMDL`, no name). The three replace
different files and can be on together, not with Pasatho's own mod. Not yet
tried in the game (2026-12-01).

`mandala.highlight.highlight(rgba, colour, halo=False)` makes such an icon by
rule, measured on the old mods' 77 icons: the nearly black pixels connected
to the edge and the large enclosed patches of pure black become the colour,
reaching a few pixels into the dark outline, which fades into the colour
behind it; with `halo` a hero's soft gold glow becomes the mods' solid gold
band. On the 60 icons the mods did not redraw by hand it differs from theirs
in 1.2 % of the pixels on average (by more than 24 of 255), nearly all on the
cut edge. `mandala.dds.read_rgba` / `rgba_file` read and write the icons'
uncompressed 32-bit DDS (byte for byte, the byte order from the header's
masks); `decoded_rgba` also reads the DXT5 ones (255 of the game's 794 icons),
which go back out uncompressed under `rgba_header`.

## Lowered walls (RoomOnFire's Short Walls)

"604137_[RoomOnFire] - Short Walls" (a copy in
`input_data/5_buildings_walls/short_walls/mods`) lowers the stone and fortified walls of
the 13 regular architecture styles: 260 SLD files, x1 and x2 - the wall, its
construction (20 frames) and its three damage stages (5 frames each). In every
column of a frame the wall above a band of plain wall moves down and the foot
stays; broken and sloped parts are squeezed (rows taken out here and there).
Its shadows are cast anew for the lower wall.

Its SLD files (looked at 2026-11-30):

* **the picture is packed anew.** What moved, moved by 54 rows, 62, 27 ... -
  not whole blocks - so it went into other blocks: its colours are off the
  game's by 2.5 on average (of 255; up to 7 in a frame), the player colour
  strength by 0.4 and with a third of its steps left. Of what did not move,
  some blocks come out as the game's (14% of all blocks). The tower (164 rows
  at x2, whole blocks) is nearly exact - the moving, not the tool, costs most.
* **the ground under every wall is filled with shadow 255**, blurred by up to
  four pixels (the game's own shadows never pass about 211). An unbroken wall
  hides it. Beside a wall under construction, through the gaps of a damaged
  one and inside a tower under construction it shows as a dark rectangle:
  169,221 pixels in all, most in the first construction stages and in
  `destr_75`.
* the Norse straight wall (frame 4) has its anchor 16 pixels higher (8 at
  x1): the game draws that frame 16 pixels higher than the other styles do
  theirs, and the mod sets it right. Kept.

`scripts/short_walls.py` makes the same walls from the game's files, in two
versions. Each is a mod of its own name that keeps the original's folder name
in it, in `output/5_buildings_walls/short_walls/mod`, a folder that goes as it is into
`mods\local`; both replace the same files, so one of them is turned on:

| version | mod folder and title | files |
|---------|----------------------|-------|
| `blocks` | `[sempire] Short Walls (proper SLD) - from 604137_[RoomOnFire] - Short Walls` | `sld/` |
| `height` | `[sempire] Short Walls (proper SLD, RoomOnFire height) - from 604137_[RoomOnFire] - Short Walls` | `sld_height/` |

`blocks` rounds the lowered parts to whole blocks (step 2 below): the
sharpest, walls up to 2 pixels off RoomOnFire's height. `height` leaves
every part at RoomOnFire's height: what moved by anything but whole blocks
is packed anew, from the game's pixels. The info.json of each has its title,
"RoomOnFire; rebuilt by [sempire]" as the author and a description of what
was done and what is still RoomOnFire's (`VARIANTS` in the script); the
thumbnail is the original's.

```powershell
.venv\Scripts\python.exe scripts\short_walls.py collect    the game's 260 files into input_data\5_buildings_walls\short_walls\org
.venv\Scripts\python.exe scripts\short_walls.py            both versions
.venv\Scripts\python.exe scripts\short_walls.py height     one of them (or blocks)
.venv\Scripts\python.exe scripts\short_walls.py mod        only the mod folders again, from what was written
```

2.5 minutes a version on this PC (12 files at a time; the server is not
needed). Each also writes `report.txt` / `report_height.txt` (per frame: how
each part was moved, how far the mod's and the new pixels are off the
game's, where the filling showed) and `preview.png` / `preview_height.png`
(the game | the mod | the new, for six files).

How (`mandala.rowmap`):

1. **Which of the game's rows each column shows.** The mod's column is lined
   up with the game's column - the order of the rows is kept, rows may be
   left out, the colour and player colour as close as can be (dynamic
   programming). In every column the shift (how far down a pixel lies from
   its place in the game's frame) then never grows downwards. The mod's
   pixels are 2.5 off the game rows found for them (at most 6.9 in a frame):
   no column was lined up wrong.
2. **Whole blocks.** A shift that a large part of a frame has (4% of its moved
   pixels) is rounded to a multiple of 4, and the shifts between two such
   parts stretched along. Halfway, x1 takes the smaller shift (26 -> 24) and
   x2 twice what its x1 counterpart takes (54 = 2 x 27 -> 2 x 28 = 56). So the
   wall comes out up to 2 pixels lower or higher than the mod drew it. The
   `height` version leaves this step out (`rebuild(..., whole_blocks=False)`).
3. **The game's pixels.** Every pixel and its player colour are the game's,
   from the row the rounded map says; where a whole block moved by whole
   blocks, the block is the game's, byte for byte (the writer takes a block
   over only where it decodes to exactly the pixels wanted). A pixel is drawn
   only where the mod draws that row of the game (rounded, a little apart):
   where the mod cut a piece away - the inner walls of a tower under
   construction - there is a hole here too.
4. **The shadow is the mod's**, but none under the wall (as in the game's
   files), and where its filling shows, the filling and its blur next to it
   are replaced by the shadow of the ground around, carried over smoothly; a
   part that no ground reaches (inside a tower under construction) gets
   none. Its blur in front of an unbroken wall stays: there it is the darker
   line where the wall meets the ground.

| 260 files, 2080 frames | the mod | `blocks` | `height` |
|------------------------|---------|----------|----------|
| off the game's pixels, per colour channel | 2.54 | 0.96 | 2.19 |
| off the game's player colour strength | 0.39 | 0.01 | 0.04 |
| blocks of the picture that are the game's own | 14% | 78% | 47% |
| blocks of the player colour that are the game's own | (not counted) | 86% | 62% |
| outline against the mod's (pixels drawn in one only) | - | 2% | 0.01% |
| filling seen (now the ground's shadow) | 173,177 / 185,231 px | none | none |

The filling seen differs a little between the two because the walls do.
What is still packed anew in `blocks`: the block row at the seam of every
column, and the squeezed parts of broken walls and construction stages (rows
picked one by one: up to 4.6 off in a frame); in `height` also every part
that moved by anything but whole blocks - the gain over the mod is the
player colour, the foot and the tower, and the shadow. Not yet tried in the
game (2026-11-30).

## The interface mod (panels, emblems)

`scripts/ui_mod.py` makes v3 of the [sempire] interface mod
(`input_data/1_interface/ui_mod/[sempire] ui 100-40 bottom - cropped -mix - 4k`, the same as
the installed one on 2026-12-01) in `output/1_interface/ui_mod`. Next to it in `input_data/1_interface/ui_mod`
is the Workshop mod 313241 ("Transparent Bigger Center Minimap and In Game
Tech Tree UI"), where the mod's panels of the newer cultures came from.

* **Only what the game reads.** A widgetui mod replaces a game file under the
  same path; the game reads a picture only under a path its own
  `widgetui/materials.json` names (`"FileName"`). Of the mod's 2,202 files 237
  are such pictures or layout files the game has too; the rest are backups,
  copies and trials (579 MB -> 56 MB). The list of them goes to
  `output/1_interface/ui_mod/<name> - left out.txt`. A name like `resource-panel-disabled.png`
  is the mod's way to switch a file off.
* **The bottom panels fit together.** The mod's panels of the older cultures
  are cut so that the command panel and the single-selection panel meet at
  one pillar: the selection panel's rows above 77 to 85 (82 most often) are
  transparent, so its top bar is gone, and the command panel keeps only
  columns 30 to 530 and, below its top bar, 30 to 495. Those are where the
  layouts put its neighbours on the screen: the map panel covers the command
  panel up to its column 30 (map panel to x 1150, command panel from 1120),
  and the selection panel starts at its column 496 (1616: the `BackgroundRight`
  widget, 3344 wide, aligned right in the 3840 of `xopen`, from 1120). ANDE,
  NORD and the five Chronicles cultures (GREEK, MACEDONIAN, THRACIAN,
  PERSIAN, PURU) were whole frames, so in the game (2026-12-02) the Vikings'
  roof and the Achaemenids' cornice ran into the selection panel, two
  pillars stood side by side, and the Achaemenids' two top bars sat at
  different heights. v3 cuts these seven the same way (`CUT`, at row 82; v2
  had cut only the selection panels of ANDE and NORD). Nothing else in them
  changes: ANDE is at 50% opacity, NORD at 60% as the Workshop mod's, and
  the Chronicles cultures' command panels keep the dark inside, where the
  older cultures' show only their ornament. `output/1_interface/ui_mod/<name> - bottom
  panels.png` shows the seven before and after, put together as on the screen.
* **Emblems** of the newer civs are the game's at alpha `round(a * 128 / 255)`
  (older ones at 96). Danes, Saxons and Varangians (2026-10) had none, and the
  Vikings the old sign; `EMBLEMS` makes the four from the game's.

The civ button that opens the tech tree is the `Techtree` button of
`menupanel.json` (72 x 71 here, 104 x 104 in the game); its pictures,
`civ_techtree_buttons/menu_techtree_<civ>.png`, are the game's for every civ,
the new ones too. The overview it shows is `techtreepreviewpanel.json`.

**Layout files brought up to date.** The mod's `commandpanel.json` is of
December 2023, its `techtreepreviewpanel.json` the game's of August 2025.
What the mod changed in them was told apart from what the game changed
since with the mod's own backups: `widgetui/old/27_backup_org` holds the
game's files of May 2023, `28`-`30` the steps of December 2023 (the `-2` depth
of two stat icons is the user's: the only difference between
`29_backup_pre_new_stats_no_offset` and `30_backup_modded`).

* `commandpanel.json` gets the five stat icons the game added
  (`StatIconHpLoss`, `StatIconDamageBleed`, `StatIconDamageBypass`,
  `StatIconPierceAttackBleed`, `StatIconPierceAttackBypass`), copied from the
  game's file next to the icons they follow there (`NEW_WIDGETS`); the game
  lays the icons of `ObjectStats` out itself, so their place in the file is
  all they need. Six values of the range, conversion and HP-regeneration
  icons that the game changed since and the mod never did are the game's now
  (`GAME_VALUES`). Against the game's file the result differs only in the
  mod's own changes; against the mod's in nothing else.
* `techtreepreviewpanel.json` is not only layout: each button lists the civs
  that have a unit line or tech (`IconValues`, `CivIds`). The game's of
  2026-10-02 has 9 rows (defensive buildings and monastery added) and the
  newer civs' units (Champi line, Ibirapema Warrior, Varangian Guard, Bolas
  Rider, Hulk...), so v2 takes it as it is and keeps from the mod's only the
  size of the panel's frame (`FROM_GAME`: 3890 x 2090 instead of 1790 x 1800),
  which puts the panel further left. Inside, the mod's had the table 50 px
  further right and the rows 90 px lower than the game's has now; the rows
  90 px lower are also where the game had them in 2023, so these look like the
  game's own earlier layout and are not kept.
* `menupanel.json` (May 2023) gets `AccessibilityTextOverride` on its six
  buttons, the names the game's narration reads, added by the game since
  (`NEW_FIELDS`, right after each button's `ViewPort` as in the game's file).

All 14 layout files the mod replaces were compared with the game's field by
field (2026-12-01), three ways with `old/27_backup_org` as the common base:
after the changes above the game has added or changed nothing in them that
the mod lacks. What the mod has differently is its own layout - the panels
moved to the bottom, sizes, depths, font sizes, the bigger minimap, no
tooltips and coloured worker counts in the resource panel - plus the
population count at 38 points in all three of its states (the third added by
the game after 2023, already in the mod's file of August 2025).

`mandala/widgetui.py` makes these edits on the text, so the rest of a file
stays byte for byte (spacing, tabs, CRLF line ends). The files under
`recordedgames/<CULTURE>/` are not read any more: the game now takes
`panels/<CULTURE>/record_panel_table_full.png`; v2 leaves them out like the
other unread files. Not yet tried in the game.

**The minimap marks.** The map panels of all 16 cultures come from
`input_data/1_interface/ui_mod/map_panels_orbit` (`MAP_PANELS`): a grey ring and two lines
crossing at the minimap's centre, drawn first on the ORIE panel
(`map-panel-phos.png`, in the same folder) and carried over to every culture
by the orbit project (`aoe2-mods-ai/orbit`) - only onto the black diamond,
blended with it where it is see-through (ANDE, NORD, PURU). The mod draws the
860 x 413 panel at 1.5 times, and its minimap (`MapView`'s image, 196..1246 x
50..620) has its centre at panel pixel (480.67, 223.33); the game's own layout
puts it at (480, 223.5). The black diamond of each culture's picture is 1 to
2 px off that, differently for each. The lines cross at (480.16, 223.80), on
the centre; the ring was at (475.0, 224.5), 5 px left and 1 px down, already
in the first drawing. `scripts/map_panel_ring.py` moves it by `RING_SHIFT`
(5, -1) to (480.0, 223.5), copying its own pixels: where a line covers it, the
ring is read from its mirror images (its solid core is symmetric, its soft
edge pixels not quite), and the line pixels that were under the ring's core
come from further along the same half-line, by the whole-pixel step that
repeats its pattern best (13 across, 7 down; it matches 96% of the line's
pixels next to the ring - the upper-left half-line is not quite straight).
4,424 pixels change in each panel, all within the ring's 5 px band; the
script stops if the panel rebuilt without a shift is not the same as before.
The map panels the mod had before (ORIE's with the ring and cross 2 px left
and 1 px up of the orbit project's place, the others plain) are kept in
`widgetui/old/map-panels-before-orbit`, which the game does not read.
`map-panel_full.png` is used by no layout and stays as it was.

## The Villager Event mods (Herdable Stew, Boar Banquet, Boxer Villagers)

The three mods of the 2022 villager event exist as official SLD mods by AoE
Official - "[Villager] Herdable Stew" (60286), "[Villager] Boar Banquet"
(60287) and "[Villager] Boxer Villagers" (60285) - and as Zetnus' SMX
versions, whose folders in `input_data/4_units_animals/villager_event` also hold SLD files made from
them in 2024. `scripts/villager_event_mods.py` makes them anew on the game's
current files and the official ones, into `output/4_units_animals/villager_event` (one folder
per mod, named as Zetnus' folders, with the official mod's `info.json` and
thumbnail):

```powershell
.venv\Scripts\python.exe scripts\villager_event_mods.py collect
```

copies the game's files it needs (and its data file) to `input_data/4_units_animals/villager_event/game`
on the PC with the game; then the script without `collect` builds the mods
anywhere - 4 s on super, 84 files, 116 MB.

What the official mods are, found by laying their frames on the game's:

* **Herdable Stew** (11 herdables): a death is the game's own, frame for
  frame, except that the last frame of every direction is a pot of stew - one
  picture for every direction and animal, the sheep's coloured a little
  differently. The decay is the pot emptying and sinking away: one decay for
  all animals with as many frames a direction (30, 45 or 60; the 60 is the 30
  with every frame shown twice). The goat's and the goose's decays have a
  frame too many before their first direction, so that in the game every
  direction but the first would begin with an empty frame: the pot would
  blink out as it starts to decay. That frame is left out (`LEADING` in the
  script), and the script checks that every direction of a decay begins with
  a full frame.
* **Boar Banquet**: a roast boar on a platter that turns with the boar, and
  the platter's decay. The official boar death shows the platter in all its
  frames - the boar does not fall, it turns into the platter - so the game's
  dying boar is kept, with the platter as the last frame of every direction,
  as the stew does it (and as Zetnus' version did). The official `deathB` and
  `decayB` files are left out: the game's data names no such graphics.
* **Boxer Villagers**: the villager's attack (`u_vil_male/female_villager_attackA`)
  is a boxing animation of its own, with player-coloured gloves. The game has
  nothing like it; the official files are copied as they are.

The rebuilt files:

| | Herdable Stew | Boar Banquet | Boxer Villagers |
|---|---|---|---|
| animals / files | all 17 herdables of today's game: the official 11 and the argali, capybara, three chickens, white llama | boar, tapir, javelina | male and female |
| frames before the last of a direction | the game's own | the game's own | the official mod's |
| the pot / platter | official: an animal's own file's, else the brown cow's | the official boar's | - |
| decay | the official one with as many frames a direction | the official boar's | - |
| x1 and x2 | both | both | both |

**With the animal icons mod** ("[sempire] animal icons", which shows golden
sheep and Alfred the alpaca in place of the sheep and the llama): the stew
stands above it in the mod list, so its sheep and llama deaths win. Since
2026-12-02 those deaths are the golden sheep's (x1 and x2, from the official
mod 96732) and Alfred's (x2, from `output/4_units_animals/animals/stand_ins/alfred`) before the pot,
so they no longer fall as a white sheep or an ordinary llama (`STAND_INS` in
the script; `{}` for the stew on the game's animals only). The pots and the
decays are unchanged; `output/4_units_animals/villager_event/previews/stew_golden_sheep_alfred.png`
shows one direction of each, before and after.

Every frame is taken over block for block from the game's or the official
files: nothing is packed anew. The frame counts are the game's, checked
against its data file (where an official file has another number of frames
after its last direction, they are cut, or its last one repeated). Every
animation still has as many frames a direction as in 2022, and the villager's
attack still strikes on the same frames (16 and 23 for the man, 12 for the
woman); only its frame duration is longer now. The official stew decays and
boxers carry a damage layer as large as the picture (blue values only), which
the game's own animal and villager files do not have; it is kept.

**Before the official files turned up** the pot, the platter and the boxers
were taken from Zetnus' SMX files. Their palettes lose colour: palette 28
shows the animals 11 to 19 colour levels darker than the game's SLD files,
with about 560 colours. `mandala/recolour.py` learned a colour change on the
mod's animals against the game's same frames (left out in turn, each animal
came 11.5 -> 7.8 levels off the game's), but measured against the official
pictures it hardly helped the pot (11.1 -> 10.5 levels at x2) and took the
decays further away (8.7 -> 12.8). Against the official files the SMX platter
is 16 to 18 levels off and the boxers 8.6 (palette 21: the man's skin comes
out yellowish - red minus green on light warm pixels 41, where the official
files have 51 and the game's villagers 49; the 2024 SLD files 37, with odd
spots such as a red one on the man's head). The pictures themselves are the
same: the outlines of the official boxers and SMX boxers agree on 99.7 % of
the pixels at x2.

**The SMX shadows.** The mods' SMX files give an empty shadow row no end byte
and can leave a row that its edges call non-empty with nothing but its end
byte. The smx-converter took such a byte for the empty row's end and read the
rest of the frame a row too low: horizontal streaks in the shadow (the 2024
SLD files were right). It now reads a layer the other way when the first does
not use its data up exactly; then the cow's shadow, as the SMX holds it, lies
1.4 levels off the game's own on average.

`output/4_units_animals/villager_event/previews` shows the game's, the 2024 SLD and the
rebuilt files side by side (`stew_*`, `banquet`, `boxer_male/female`), and the
official boxers against the SMX conversions (`boxer_official_*.png`). Not yet
tried in the game (2026-12-01).

## Laser Beam Arrows v2

The official event mod "Feb2021 - Laser Beam Arrows" (Zetnus, 16 SMX files,
copy in `input_data/7_effects/laser_arrows/zetnus_mods`) draws arrows and
spears as laser beams. Its files still match the game's (32 directions, 11
frames for arrows, 10 for spears; the beams centred where the game's
projectiles are), but two units came later and kept their wooden ones: the
Blackwood Archer and its elite (`p_arrow_bwa*`) and the War Chariot
(`p_spear_small*`). `scripts/laser_arrows_v2.py` writes
`output/7_effects/laser_arrows/[sempire] Laser Beam Arrows v2`:

- the mod's 16 files, byte for byte;
- the Blackwood Archer's files as copies of the mod's arrow files: the game's
  arrows of that unit are as long as its plain arrow (within 4 %) and centred
  the same way. The elite gets the same laser. `p_arrow_bwa_elite_shadow` is
  among the game's files though no graphic of the data names it; it is there
  all the same;
- the War Chariot's files as the mod's spear, fire spear and spear shadow
  shrunk to 0.48 around the anchor (the game's small spear is its spear at
  0.46-0.49, shadow included), each new pixel the mean of what it covers;
  written as SLD, in which every drawn pixel stays where it was meant to and
  colours come out 5-10 levels off (the SLD's packing).

`output/7_effects/laser_arrows/check_v2.png` shows the new files next to the
game's. `scripts/official_mods_review.py` drew the review the work started
from (`output/7_effects/laser_arrows/review`: the mod's files against the game's, and
the two sound mods of the same events taken out as `.ogg`). Not yet tried in
the game (2026-12-02).

### v3: on the official SLD files

The official mod itself, "[Feb2021] Laser Beam Arrows" by AoE Official (16 SLD
files, `input_data/9_event_mods/earlier_copies/official_mods/shanavii/21037_...`), holds the same pictures
as Zetnus's SMX copy, packed anew (edges differ by a pixel, colours by the
SLD's packing) - but for `p_spear_x1/x2.sld`: a grey beam in the player's
colour, 40 % longer than the spear, that flies the same arc in all 32
directions. `scripts/laser_arrows_v3.py` writes
`output/7_effects/laser_arrows/[sempire] Laser Beam Arrows v3`, 34 SLD files: 14
official files byte for byte, `p_spear` from Zetnus's SMX written as SLD, the
Blackwood Archer's as copies of the official arrow files, the War Chariot's
shrunk as in v2 (the spear from the SMX, fire and shadow from the official
files). `check_v3.png` shows v3, the official files, v2 and the game's. In
`mods\local` and on since 2026-12-04 (checked there the same day: the spear
turns with the game's, within 0.2 degrees, and is not in the player's
colour); how it looks in the game has not been reported.

The two sound mods there (22306, 22307) hold the same `.wem` files, byte for
byte, as Zetnus's copies (27921, 27925).

## The loading screen (Mr. Bean Loading Screen)

While a game loads, the game shows `wpfg/resources/loading_slash.png` - or,
by its own choice, `loading_slash_alt.png`, the same picture with another face
in the middle: 3313 x 1651 pixels, transparent around the art. The Workshop
mod 37430 (2021, copy in `input_data/2_menus/loading_screen`) puts one
picture in both files: the game's `loading_slash.png`, pixel for pixel, with
Mr. Bean's face over the king's - but on a canvas of 3312 x 1648 with the art
12 pixels to the right and 39 higher (the faint glow above the crown, alpha 16
at most, cut off), and the king fully opaque where the game's is very slightly
see-through (alpha 237-254) and up to 18 levels off in colour.

`scripts/loading_screen_mod.py` lays the mod's picture on the game's at the
shift where they agree, takes the face as the pixels more than those 18 levels
apart (holes inside filled: 228,617 pixels, 1413-1895 x 521-1083) and writes
the game's own picture, transparency and colour profile included, with only
the face's colours from the mod, into both files of
`output/2_menus/loading_screen/[sempire] Mr. Bean Loading Screen v2` (with the mod's
thumbnail and its `info.json`, title and description changed); a folder that
goes as it is into `mods\local`. About 30 s on the PC.

```powershell
.venv\Scripts\python.exe scripts\loading_screen_mod.py
```

`output/2_menus/loading_screen/previews/mr_bean_loading.png` shows the game's, the old and
the new picture, and the crown close up. Not yet tried in the game
(2026-12-02).

The two other menu mods there need no rebuild: **Zetnus No Embers** (2025)
is today's `wpfg/emberwindow.xaml` without its two ember layers, and **No
Intro** (2019, a 0.37 s blank title video) does what the game's own launch
option `SKIPINTRO` does.

## Terrain grid, player colours, minimap colours

Three of the installed mods (copies in
`input_data/3_terrain/grid_colours_minimap/mods`), rebuilt by
`scripts/other2_mods.py` into `output/3_terrain/grid_colours_minimap`, one folder per mod named
as its title; `scripts/other2_mods_review.py` wrote the review they started
from (`output/3_terrain/grid_colours_minimap/review`). The script's docstring says what each
step does and why.

- **Ten Five One Grid v2** (0xDB, with its Dark Snow And Ice add-on and the
  user's grass in place of dirt, desert, quicksand and white beach). Every
  terrain texture covers 10 x 10 tiles whatever its size; the author's lines
  are one blue-grey, (56, 60, 175), at 25 % opacity, 16, 8 and 4 pixels wide
  on a 2048 texture. v2 keeps his 60 files byte for byte, draws the same
  lines on the 11 textures the game added since (pastures, grass with flowers,
  weedy water; soft snow and soft and navigable ice then darkened per channel
  as the add-on darkened snow and ice), and gives grass to the other sandy
  ground (beaches, cracked and gravel desert, savannah) and ordinary water to
  the yellow river (NO_SAND). New files are DXT5 with one level, like the
  mod's, under a header of one of the mod's files.
- **GABES Vibrant Color Palette v2**: the mod's `spritecolors.json` (SLD
  graphics) plus the eight `playercolor_<colour>.pal` that older SMX graphics
  take their player colour from, made from the same colours by the rule the
  game's own follow (within 1 level): 8 rows of 16 shades towards black, greys,
  white and a brown.
- **Simplified Minimap Colors v2**: the game's current `palette.json` with the
  mod's changes (its 2022 copy was 1-4 levels off in 174 others) except its
  lighter water: the game's darker water blues (MINIMAP_GAME) let the blue
  player's light blue show on water as on the brown land. The user's
  `UIColors.json` with UI_CHANGES: the grey player charcoal on the minimap
  (light grey looked like relics) and the blue, yellow and purple interface
  icons in GABES's unit colours; the minimap's yellow stays pure, as golden
  would meet the gold mines.

```powershell
.venv\Scripts\python.exe scripts\other2_mods.py collect
```

then on super (about 4 s): `.venv/bin/python scripts/other2_mods.py`. Pictures
in `output/3_terrain/grid_colours_minimap/previews`. Not yet tried in the game (2026-12-02).

## Short tooltips (instead of editing the game's strings file)

The user used to edit the game's own
`resources/en/strings/key-value/key-value-strings-utf8.txt` by hand after
every patch (copies `_org` ... `_org6` and `_mod` ... `_mod6` beside it in the
game folder): the same interface tooltips cut to their bold title line
("<b>Diplomacy<b>\nChange your diplomatic stance ..." becomes
"<b>Diplomacy<b>"), and two blanked. The game has a file for this,
`key-value-modded-strings-utf8.txt`: a mod that carries it replaces only the
strings listed there, and the rest comes from the game's file of the day, so
the mod outlives patches as long as the game keeps the string numbers.

`scripts/short_tooltips_mod.py` writes the 16 strings of `SHORTEN` (13 cut in
every copy, 3 cut only in the older copies) into
`output/1_interface/short_tooltips/[sempire] short tooltips v2`, a folder that goes as it is
into `mods\local`, and prints each string with the game's text it replaces,
plus any number the game no longer has. Titles are read from the game's
current file, so a rerun after a patch picks up a renamed title.

```powershell
.venv\Scripts\python.exe scripts\short_tooltips_mod.py
```

The first version also had the two strings the copies blank, as empty
strings (300190 "Show player tech progress panels", 170068 "Click to open
the Options menu."). The game's file with it laid over it equalled each
hand-edited copy (`_org6` + mod = `_mod6`, and so on back to the first),
except for "Options" (the copies had "Options.", a full stop left over from
the cut) and the strings only the older copies cut. In the game (2026-12-02)
the tooltips came out short, but with the game's file restored from `_org6`
the game crashed in 3 of 4 launches, each time while quitting or reloading
the mods, just after "Terminating Localization Manager" in `MainLog.txt`;
with the mod removed it ran fine. The crash dumps
(`%LOCALAPPDATA%\CrashDumps`) show null pointers inside the game's code,
which does not tell what in the file it disliked. Empty strings work in the
game's own file, so in this one they are only the main suspect: v2 leaves
them out. v2 in the game (2026-12-02, game's file restored from `_org6`): two
launches, both quit cleanly, and the user found it working.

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
.venv\Scripts\python.exe -m mandala compare ..\output\4_units_animals\mangonel\u_sie_mangonel_idleA_x2 ..\input_data\4_units_animals\mangonel\old\u_sie_mangonel_idleA_x2
```

Lists, per frame, how many pixels differ - in the picture, the data mask and
the damage mask - and where they are relative to the anchor. Frames of
different sizes are laid over each other at their anchors. Exit code 0 when the
projects are identical.

## Checked against the old tool

`tests/test_mangonel_reference.py` runs the ring on `input_data/4_units_animals/mangonel/org` and
compares with the old tool's output in `input_data/4_units_animals/mangonel/old`:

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
`input_data/5_buildings_walls/town_center_dark/b_dark_town_center_age1_main_x2-astra` and compares with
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
as drawn - and a building with its damage mask. `tests/test_icon.py` checks an
icon's pixels at its own size and scaled, its place on the frame, and its way
through an SLD: the unit exact, the icon's blue the player's colour at full
strength. `tests/test_player_ring.py` checks the player ring: its size, that
it is drawn on the ground and over the shadow but not over the unit, and its
way through an SLD - the unit exact but for the blocks it shares with the
ring, the ring the player's colour at full strength. `tests/test_retime.py`
checks the lists of frames, that frames picked from an SLD are the source's in
every layer with no block packed anew, and that a ring drawn afterwards leaves
them so. `tests/test_recolour.py` checks that a learned colour change is
undone, that pixels are paired by their anchors and away from edges and player
colour, and that an SLD of frames from several sources takes the stored ones
over and packs only the others.

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests
```

## Using it from Python

```python
from mandala import FarmOutlines, Icon, PlayerRing, RangeRing, evenly, retime, run

run("unit.sld", "out", [RangeRing(tiles=7)], to_sld=True, log=print)
run("town_center.sld", "out", [FarmOutlines()], to_sld=True, log=print)
run("monk.sld", "out", [Icon("icons/folded-hands.256x247_blue.png", width=62)], to_sld=True)
run("chicken.sld", "out", [PlayerRing()], to_sld=True)
retime("hero_walk.sld", "out/unit_walk.sld", evenly(30, 60))   # 30 frames a direction as 60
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

The data lies beside this folder, in `../input_data` and `../output`, both as
`<group>/<topic>` with the same topic name on both sides (the groups are the
game's mod list's: `1_interface` ... `9_event_mods`). `../DATA.md` lists every
topic with what it holds, its scripts and its mods.

```
mandala/
  frame.py        a frame: picture, data mask, damage mask, anchor; growing the canvas
  slx.py          reading and writing SLX projects, frame by frame
  tiles.py        the size of a tile, and where a place on the ground is on screen
  range_ring.py   the range ring: which pixels it covers, the operation
  farms.py        the farm outlines: which pixels they cover, the operation
  icon.py         an icon above a unit: reading and scaling it, the operation
  scale.py        a unit drawn larger or smaller around its anchor
  player_ring.py  a ring in the player's colour behind a unit, the operation
  tile_shadow.py  a shadow over the tiles an object stands on, the operation
  label.py        what an old mod drew onto a sprite, found and laid onto the game's
  dds.py          DDS textures: the particles' atlases (size, cutting off empty rows, writing DXT5), the unit icons' pixels
  highlight.py    a unit icon on a coloured background, as the Unit Icon Highlighter mods
  rowmap.py       a sprite another tool lowered (rows taken out), rebuilt from the game's SLD
  retime.py       another number of frames: the lists of frames, the step
  recolour.py     an old sprite's colours brought to the game's, learned from the same frames in both
  genie.py        the game's data file: an animation's timing and sounds, a unit's frame delay
  pipeline.py     SLD -> SLX -> operations -> SLX -> SLD
  workers.py      sharing the frames out between several processes
  sld.py          the SLD steps, handed to the smx-converter; picking frames from an SLD, or from several sources
  compare.py      comparing two SLX projects
  widgetui.py     small edits to the interface layout files (widgetui/*.json), on the text
  cli.py          the command line
scripts/
  mangonel_range.py       the mangonel's three animations with their range ring
  mameluke_heroes.py      the Mameluke as the old Jarl, the elite one as Shah Ismail, with a ring
  unit_conversions.py     23 units shown as heroes, as the earlier mods; the mod folder
  read_frame_lists.py     which frame of the hero each frame of an earlier mod shows
  check_unit_conversions.py  the results against the game's files and the earlier mods
  units_mods.py           the mod with its resynced attacks and with the earlier ones, side by side
  idle_survey.py          the units' and heroes' idles: which, how lively, which the unit shows first
  town_center_farms.py    the dark age town center with the outlines of its farms
  buildings_farms.py      the game's other town centers, mills and folwarks with farms
  mill_foundation.py      the mill's foundation with Anne HK's sign and the farms
  town_center_ranges.py   the same with three range rings around it
  unit_icons.py           monks and animals with an icon above them
  stand_in_animals.py     the reindeer for the deer, Alfred the alpaca for the llama, with icons
  animal_mod.py           all the animal changes in one mod, "[sempire] animal icons v3"
  icon_colours.py         icons recoloured: deer, chicken green borders; sheep, cow gold; javelina brighter
  animal_previews.py      a picture of every animal from eight directions, with its icon
  chicken_rings.py        the herded chickens with a ring in their owner's colour
  mule_cart_smaller.py    the mule cart at 0.75 of its size
  berry_shadows.py        the berry bushes at half their size on a dark tile
  foundation_labels.py    the game's building foundations with Anne HK's signs; the mod folder
  palisade_wall.py        Anne HK's palisade wall: the game's fence with her panel, no flags
  panel_transparency.py   the interface panels at half opacity like input_data/1_interface/panels/ande-ref, to output/1_interface/panels (PNG -> PNG)
  particle_mods.py        three old particle mods (relic glow, conversion lightning, photon laser) brought up to date
  relic_sun_mod.py        the relic glow (official sun over the game's beam) made again from its sources: v3, v3 fast beam
  short_walls.py          RoomOnFire's Short Walls (260 files) made from the game's SLD files; the mod folder
  icon_highlighter_mods.py  three Unit Icon Highlighter mods (villagers and trade, herd animals, monks), missing icons added
  map_panel_ring.py       moves the ring of the minimap marks on the map panels by whole pixels (for ui_mod.py)
  ui_mod.py               the [sempire] interface mod cleaned up, the bottom panels fitted together, new emblems,
                          the minimap marks; v3 to output/1_interface/ui_mod
  villager_event_mods.py  the Villager Event mods (stew, banquet, boxers) on the game's current files; to output/4_units_animals/villager_event
  loading_screen_mod.py   Mr. Bean's face on the game's current loading picture; to output/2_menus/loading_screen
  mod_map.py              output/0_mod_list/mod_map/MODS.md: every mod built here, its game folder, place in the mod list,
                          whether the installed copy is the build, description and changelog (reads only)
  data_map.py             ../DATA.md: every topic of input_data and output side by side, with its scripts
                          and the mods built there (reads only)
icons/            the icons' PNG files
tests/
```

## Not handled yet

* Only x2 graphics (tile 192 x 96).
* From the old range tools: the second, dashed ring (onager with siege
  engineers) and the other units (priest, trebuchet, ...).
* Another number of frames starts from an SLD file; a sprite that exists only
  as an SLX project cannot be given one yet. No command for it on the command
  line either: it is used from Python.
* From the old farm tools: the farms around the mill and the folwark.
