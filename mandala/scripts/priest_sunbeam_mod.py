r"""The relic glow mod's sun above every monk who carries a relic, as a mod for the game:
"[sempire] priests with relic sunbeam".

    .venv\Scripts\python.exe scripts\priest_sunbeam_mod.py               the whole mod
    .venv\Scripts\python.exe scripts\priest_sunbeam_mod.py sample orie   only the carriers whose
                                            files have "orie" in their names (the Saracens',
                                            Persians' and Turks' monk), with previews

Run it after unit_icons.py (its output/4_units_animals/priests/icons is copied into the mod), best on super.

The sun is proposition 5 of relic_icon_propositions.py, which the user tried in the
game on the western monk's relic cart and chose (2026-12-02: "create me a mod for all
priest with the approach from option 5, I liked it"): the mod's own animation, its whole
loop in each direction's round - the sun shimmering and turning by two rays - its glow
drawn behind the monk, the sun over him, with a rim in the player's colour. Every
carrier gets it in as many pictures as his animation has frames a direction (60, or 45
or 30: the game plays those slower a frame, so that the sun turns as fast on all of
them), its middle 190 px above the anchor, where today's sun's is.

Without 5's beam of light (the user, 2026-12-02: "can you remove the ray of lights from
the icon? I did not see them on the carry monk"). SOURCE = "official" takes the sun's
frames from the official "[SunFestival] Relic Sun Marker" mod, the source of the relic
glow mod, which is that sun with a beam of light the user laid over it ("I added the
beams by myself"): the same sun, cut as the relic glow mod's frames are, with its own
glow and nothing to take out. SOURCE = "glow mod" takes 5's frames: then without the beam
unless BEAM, the glow round about the sun as in proposition 2, and only what is at least
SOLID opaque is sun, so that the top of the beam does not bulge out under it; with
BEAM = True the sun is 5 itself, as it was on the western monk's relic cart.

Less wobbly (the user, 2026-12-02: "is it possible to make the icon less wobbly,
especially for idle?"): with SMOOTH, each picture is the animation at its exact place,
averaged over SMOOTH of its frames each way, the nearer the more. The sun turns as fast,
its rays shimmer less from picture to picture, and the round starts again without a jump.

A sample goes to OUTPUT/sample_<word>/ (sample_<word>_official from the official
frames, _smooth<n> with SMOOTH): the carriers' SLD files, preview.png (the
walk's eight directions, at the usual zoom and full size), preview_idle.gif and
preview_walk.gif (one direction as fast as the game plays it: right for files of 60
frames a direction, timed as the western monk's), and work/ with the SLX projects.

Written to OUTPUT:

    work/<file>.sld, work/<file>/, work/org/<file>/
                                each carrier with the sun, and its SLX projects
    MOD_NAME/                   the mod, a folder that goes as it is into the game's mods\local:
        resources/_common/drs/graphics/     the SLD files: every file of output/4_units_animals/priests/icons
                                            (unit_icons.py: folded hands above the monks,
                                            priests, priestess and warrior priest), the
                                            carriers' with this sun in place of today's
        info.json, thumbnail.png
    carriers.png                every carrier's file, the first frame of a direction, at
                                the usual zoom (half size)

The carriers are those of unit_icons.py's groups "relics" (input_data/4_units_animals/priests/game) and
"priests-carry" (input_data/4_units_animals/priests/carry_2022): the western monk carries his relic on the
2022 cart, as in the user's "[sempire] new priest_mod".
"""
import json
import shutil
import sys
import time
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from mandala import run, sld
from mandala import modinfo  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animal_previews  # noqa: E402 - how a frame looks on grass
import relic_icon_propositions as propositions  # noqa: E402 - the sun of proposition 5
import unit_icons  # noqa: E402 - which files are the carriers'

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
PRIESTS = PROJECT.parent / "output" / "4_units_animals" / "priests" / "icons"         # what unit_icons.py wrote
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "priests" / "priest_sunbeam_mod"
MOD_NAME = "[sempire] priests with relic sunbeam v3"     # v2: the sun less wobbly (SMOOTH);
                                                        # v3: a round border (RIM, ROUND)
GRAPHICS = Path("resources") / "_common" / "drs" / "graphics"
CARRIERS = ("relics", "priests-carry")  # unit_icons.py's groups; a later one's file in place of
                                        # an earlier one's of the same name
SOURCE = "official"     # the sun's frames: "official" - the official "[SunFestival] Relic Sun
                        # Marker" mod's, the sun alone; "glow mod" - the relic glow mod's, that sun
                        # with the beam of light the user laid over it (5's frames)
SMOOTH = 8              # each picture the animation averaged over this many of its frames each way:
                        # the rays shimmer less ("less wobbly"); 0 = its nearest frame, as 5
RIM = 8                 # pixels of the player's colour beyond the sun (v3, "go with 8"; v1, v2: 3,
                        # along its outline)
ROUND = True            # the rim a circle about the sun's middle, RIM px beyond the farthest the sun
                        # reaches, filling the gaps between its rays ("make it circular the
                        # border"); False: RIM px along the sun's outline
REACH = 41              # pixels from its middle the smoothed sun reaches at most (40.4-40.9)
BEAM = False            # with the glow mod's frames: keep their beam of light, behind the monk
SOLID = 0.9             # with them, without the beam: only what is this opaque is sun, not the beam's top
DATE = "2026-12-02"
AUTHOR = ("[sempire]; the sun from AoE Official's \"[SunFestival] Relic Sun Marker\"" if SOURCE == "official"
          else "[sempire]; the sun from the relic glow mod")
DESCRIPTION = (
    "Monks and priests with an icon above them, so you can tell at a glance who they are and "
    f"who carries a relic ({DATE}):\n"
    "- folded hands above every monk, missionary, priest, priestess and warrior priest standing, "
    "walking, working and attacking\n"
    + ("- carrying a relic, the shining sun the official \"[SunFestival] Relic Sun Marker\" mod "
       "puts over relics" if SOURCE == "official" else
       "- carrying a relic, the shining sun of the relic glow mod")
    + ": its wavy rays shimmering and turning as there, in its golden glow"
    + (", with its beam of light falling behind the monk" if BEAM and SOURCE != "official" else "")
    + ", and a rim in the owner's colour\n\n"
    + ("v2: the sun's shimmer smoothed, so that it turns calmly, standing and walking.\n"
       if SMOOTH else "")
    + (f"v3: a round border in the owner's colour, {RIM} px beyond the sun's rays.\n" if ROUND else "")
    + "\nThe western monk carries his relic on a cart (the 2022 animations). The icons are drawn into "
    "the units' own graphics, high-resolution graphics (x2) only. Turn off the earlier versions of "
    "\"[sempire] priests with relic sunbeam\", \"[sempire] new priest_mod\" and other mods that "
    "change the same monks when using this one: they replace the same files.")
THUMBNAIL_UNITS = [
    ("western monk", "u_monk_west_carryidleA_x2"), ("monk", "u_monk_medi_carryidleA_x2"),
    ("African monk", "u_monk_afri_carryidleA_x2"), ("Asian monk", "u_monk_asia_carryidleA_x2"),
    ("missionary", "u_monk_missionary_carryidleA_x2"), ("priest", "u_monk_priest_carryidleA_x2"),
    ("priestess", "u_priestess_carryidleA_x2"),
    ("warrior priest", "u_inf_warrior_priest_carryidleA_x2"),
]
THUMBNAIL = (1280, 720)
GRASS = animal_previews.GRASS
FONTS = (Path("C:/Windows/Fonts/arial.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
PNG = True
WORKERS = None
# -------------------------------------------------------------------------


def font(size):
    for path in FONTS:
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def carriers():
    """The carriers' SLD files: {name: path}, a later group's in place of an earlier one's."""
    groups = {group.name: group for group in unit_icons.GROUPS}
    found = {}
    for name in CARRIERS:
        group = groups[name]
        for path in unit_icons.sources(group.folder, group.pattern):
            found[path.name] = path
    return dict(sorted(found.items()))


@lru_cache(maxsize=None)
def sunbeam(per_direction):
    """Proposition 5's pictures for an animation of ``per_direction`` frames a direction: the
    156 frames of SOURCE shown as that many - without the beam unless BEAM; cut, with the sun's
    middle in them."""
    official = SOURCE == "official"
    frames = propositions.official_frames() if official else propositions.mod_frames()
    rim = dict(round_rim=REACH + RIM) if ROUND else dict(rim=RIM)
    pictures = []
    for step in range(per_direction):
        if SMOOTH:
            frame = propositions.smoothed(frames, step * len(frames) / per_direction, SMOOTH)
        else:
            frame = frames[step * len(frames) // per_direction]
        rgb, opacity = propositions.placed(frame)
        if official:            # no beam to take out: the official mod's glow and colours, as 5's
            one = propositions.picture(rgb, opacity, propositions.glow_and_beam(opacity, beam=False),
                                       **rim)
        elif BEAM:
            one = propositions.picture(rgb, opacity, propositions.glow_and_beam(opacity), **rim)
        else:
            one = propositions.picture(rgb, opacity, propositions.glow(opacity), propositions.GLOW_GOLD,
                                       solid=SOLID, **rim)
        pictures.append(one)
    return propositions.cut(pictures)


def with_sun(sources, work):
    """Every carrier's file with the sun: {name: the new SLD}."""
    work.mkdir(parents=True, exist_ok=True)
    made = {}
    for name, source in sources.items():
        each = sld.frame_count(source) // 16
        pictures, middle = sunbeam(each)
        result = run(source, work, [propositions.SunIcon(pictures, middle, each)], to_sld=True,
                     overwrite=True, png=PNG, log=lambda line: None, workers=WORKERS)
        made[name] = result.sld
        print(f"  {source.parent.name}/{name}: {each} frames a direction")
    return made


def first_frame(path):
    frames = sld.read_frames(path)
    return frames[2 * (len(frames) // 16)]


def thumbnail(graphics, columns=4, rows=2):
    """Some of the carriers with the sun on grass, each with a label below."""
    width, height = THUMBNAIL
    cell_w, cell_h = width // columns, height // rows
    picture = Image.new("RGB", THUMBNAIL, GRASS)
    draw = ImageDraw.Draw(picture)
    for index, (label, stem) in enumerate(THUMBNAIL_UNITS):
        frame = first_frame(graphics / f"{stem}.sld")
        x0, y0 = (index % columns) * cell_w, (index // columns) * cell_h
        image = Image.fromarray(animal_previews.on_grass(frame))
        ground = y0 + cell_h - 50                   # where the anchor goes
        picture.paste(image, (x0 + cell_w // 2 - frame.anchor_x, ground - frame.anchor_y))
        size = draw.textbbox((0, 0), label, font=font(26))
        draw.text((x0 + (cell_w - size[2]) // 2, y0 + cell_h - 36), label, fill=(255, 255, 255),
                  font=font(26))
    return picture


def overview(paths, columns=8, cell=(150, 190)):
    """Every carrier's file, the first frame of a direction, at the usual zoom, labelled."""
    rows = -(-len(paths) // columns)
    sheet = Image.new("RGB", (columns * cell[0], rows * cell[1]), GRASS)
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(paths):
        frame = first_frame(path)
        image = Image.fromarray(animal_previews.on_grass(frame))
        image = image.resize((image.width // 2, image.height // 2), Image.BOX)
        x0, y0 = (index % columns) * cell[0], (index // columns) * cell[1]
        ground = y0 + cell[1] - 22
        sheet.paste(image, (x0 + cell[0] // 2 - frame.anchor_x // 2, ground - frame.anchor_y // 2))
        label = path.stem.removeprefix("u_").removesuffix("_x2")
        draw.text((x0 + 4, y0 + cell[1] - 16), label, fill=(255, 255, 255), font=font(11))
    return sheet


def main(output=OUTPUT):
    started = time.perf_counter()
    sources = carriers()
    print(f"{len(sources)} carriers' files")
    made = with_sun(sources, output / "work")
    mod = output / MOD_NAME
    graphics = mod / GRAPHICS
    if graphics.exists():
        shutil.rmtree(graphics)
    graphics.mkdir(parents=True)
    priests = sorted(PRIESTS.glob("*.sld"))
    unknown = sorted(set(made) - {path.name for path in priests})
    if unknown:
        raise SystemExit(f"carriers' files that output/4_units_animals/priests/icons does not have: {unknown}")
    others = [path for path in priests if path.name not in made]
    for path in others:
        shutil.copy2(path, graphics / path.name)
    for name, path in made.items():
        shutil.copy2(path, graphics / name)
    print(f"{len(others)} files of output/4_units_animals/priests/icons, {len(made)} carriers' with the sun")
    thumbnail(graphics).save(mod / "thumbnail.png")
    modinfo.write(mod / "info.json", {
        "Author": AUTHOR, "CacheStatus": 0, "Description": DESCRIPTION, "Title": MOD_NAME})
    overview([graphics / name for name in made]).save(output / "carriers.png")
    files = list(graphics.glob("*.sld"))
    print(f"{mod}: {len(files)} files, {sum(p.stat().st_size for p in files) / 2**20:.0f} MB")
    print(f"done in {time.perf_counter() - started:.0f} s")


def sample(word, output=OUTPUT):
    """Only the carriers whose file names have ``word`` in them, with previews: to look at
    before the whole mod is made."""
    sources = {name: path for name, path in carriers().items() if word in name}
    if not sources:
        raise SystemExit(f"no carrier's file has {word!r} in its name")
    folder = output / (f"sample_{word}" + ("_official" if SOURCE == "official" else "")
                       + (f"_smooth{SMOOTH}" if SMOOTH else ""))
    made = with_sun(sources, folder / "work")
    for name, path in made.items():
        shutil.copy2(path, folder / name)
    propositions.preview(folder, moving=True)
    print(f"{folder}: {', '.join(made)}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["sample"]:
        sample(sys.argv[2])
    else:
        main()
