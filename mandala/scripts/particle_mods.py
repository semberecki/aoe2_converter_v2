r"""Three particle mods of the [sempire] set brought up to date with the game (2026-11-30).

INPUT holds the mods as they are in the game's mods\local: a particle is a
JSON file of settings in resources\_common\particles, its pictures a DDS
atlas in textures\atlases beside a TexturePacker JSON of where each frame
lies. The game takes a particle by the name of its file and ignores anything
else in the mod: files under other names, other folders, mods inside the mod.

What the script does to them (settings below):

* only what the game loads goes along. Left out: the Lightning Conversion's
  three uncompressed atlases that no particle uses (conversion,
  conversion_2_3, conversion_shrink: 100 MB) and the two official mods kept
  inside it (Return of Rome Lightning Conversion, Mayhem Monk Unit Conversion
  FX: 8.6 MB); the photon-laser's renamed muzzle flash (the game's own
  muzzle_laser_attack_01 settings, never loaded), its _backup file and the
  folder "particles — kopia - laser";
* the relic glow's atlas without its empty lower half: 4096 x 2048 instead
  of 4096 x 4096, 8 MB instead of 16 (dds.cut_height: the same pixels);
* settings the game's own files of these particles have gained, which a mod's
  file replaces as a whole: relic_glow StartMode Fade, SortBias 100, Timer
  Real, DimInFog false; unit_conversion_* Timer Real; smoke_trail_gunpowder
  the fade-out AlphaStart 0.6 -> AlphaEnd 0. Not taken: DisplayLevel High
  (both; it may hide the effect at lower effect settings) and the conversion's
  StartDelay2 0.5 (would start the lightning up to half a second late).

And one mod more: "[sempire] photon-laser v3 aligned". The laser atlas has
one frame per direction (laser.dds, 16 frames, as the game's laser.json uses
it with ImageAngles 16); the photon-laser plays all 16 in turn on every piece
of the trail and spins it. The aligned one gives each piece the frame of its
direction and no spin. It replaces the same file as v2, so only one of the
two can be on; v3 is the one the user put into mods\local (2026-11-30).

The old mods count as v1: every mod's folder and title carry its version, and
its info.json a description of what changed. OUTPUT/PARTICLE_MODS.md
describes them all (written by hand).

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\particle_mods.py

It writes OUTPUT/<mod>, each a folder that goes as it is into the game's
mods\local, and replaces those folders if they are there already.
"""
import json
import shutil
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import dds        # noqa: E402

# ---------------------------------------------------------------- settings
INPUT = PROJECT.parent / "input_data" / "mods_for_inverstigation"
OUTPUT = PROJECT.parent / "output" / "particle_mods"
PARTICLES = Path("resources/_common/particles")
ATLASES = PARTICLES / "textures/atlases"

RELIC_GLOW = {
    "AtlasFile": "textures\\atlases\\relic_sunlight.dds",
    "ImageFirst": 0,
    "ImageCount": 156,
    "Type": "Loop",
    "Duration": 5.2,
    "Scale": 0.5,
    "Alpha": 1.0,
    "StartMode": "Fade",            # new, as the game's relic_glow
    "SortBias": 100,                # new
    "Timer": "Real",                # new
    "DisplayInFog": True,
    "DimInFog": False,              # new
}


def conversion(first):
    """unit_conversion_large/medium/small: 70 frames each of the one atlas."""
    return {
        "AtlasFile": "textures\\atlases\\conversion_2_3_shrink.dds",
        "ImageFirst": first,
        "ImageCount": 70,
        "Type": "Once",
        "Duration": 2.3,
        "Scale": 1,
        "Timer": "Real",            # new, as the game's unit_conversion_*
    }


LASER_TRAIL = {
    "AtlasFile": "textures\\atlases\\laser.dds",    # the game's own atlas
    "ImageFirst": 0,
    "ImageCount": 16,
    "ImageAngles": 1,
    "Type": "Once",
    "Duration": 1.0,
    "StopMode": "Complete",
    "AlphaStart": 0.6,              # new, as the game's smoke_trail_gunpowder
    "AlphaEnd": 0,                  # new
    "Rotation1": -360,
    "Rotation2": 360,
    "RotationSpeed1": -180,
    "RotationSpeed2": 180,
    "Scale": 0.05,
    "QuickCull": {"L": 0, "T": 0, "R": 0, "B": 0},
}

LASER_TRAIL_ALIGNED = {k: v for k, v in LASER_TRAIL.items() if not k.startswith("Rotation")}
LASER_TRAIL_ALIGNED["ImageAngles"] = 16

MODS = [
    # name: the folder written and the mod's title, with its version (the old
    # mods in INPUT are v1); source: the folder in INPUT it is made from;
    # description: for info.json, shown in the game's list of mods;
    # copy: files taken as they are; particles: written anew;
    # atlases: atlas name -> its height in the result (None: as it is)
    dict(name="[sempire] relic glow sun light v2",
         source="[sempire] relic glow sun light",
         description="Sunlight glowing over relics. v2 (2026-11-30): fades in, drawn above what "
                     "stands next to the relic, runs in real time and is not dimmed in the fog, "
                     "as the game's own relic glow now does; the atlas 8 MB instead of 16, same "
                     "pixels.",
         copy=[],
         particles={"relic_glow": RELIC_GLOW},
         atlases={"relic_sunlight": 2048}),
    dict(name="[sempire]Lightning Conversion plus fx v2",
         source="[sempire]Lightning Conversion plus fx",
         description="Lightning effect that strikes any converted unit, with a coloured smoke "
                     "cloud. v2 (2026-11-30): runs in real time, as the game's own conversion "
                     "effect; 8.5 MB instead of 118 (unused atlases and the two official mods "
                     "it was made from left out).",
         copy=["thumbnail.png"],
         particles={"unit_conversion_large": conversion(0),
                    "unit_conversion_medium": conversion(70),
                    "unit_conversion_small": conversion(140)},
         atlases={"conversion_2_3_shrink": None}),
    dict(name="[sempire] photon-laser v2",
         source="[sempire] photon-laser",
         description="Gunpowder shots leave a trail of small spinning laser pieces instead of "
                     "smoke. v2 (2026-11-30): the pieces fade out, as the game's smoke does; "
                     "files the game never loaded left out.",
         copy=[],
         particles={"smoke_trail_gunpowder": LASER_TRAIL},
         atlases={}),
    dict(name="[sempire] photon-laser v3 aligned",
         source="[sempire] photon-laser",
         description="Gunpowder shots leave a trail of small laser pieces instead of smoke. "
                     "v3 (2026-11-30): v2 with every piece showing the laser in its own direction "
                     "and not spinning.",
         copy=[],
         particles={"smoke_trail_gunpowder": LASER_TRAIL_ALIGNED},
         atlases={}),
]


# ---------------------------------------------------------------- the work
def particle_text(settings):
    """A particle's JSON the way the game writes its own: a setting a line, tabs, CRLF."""
    lines = [f"\t{json.dumps(key)}: {json.dumps(value)}" for key, value in settings.items()]
    return "{\r\n" + ",\r\n".join(lines) + "\r\n}\r\n"


def lowest_frame(atlas_json):
    """How far down the atlas its frames reach, in pixels."""
    frames = json.loads(atlas_json)["frames"]
    bottom = 0
    for frame in frames:
        place = frame["frame"]
        height = place["w"] if frame.get("rotated") else place["h"]
        bottom = max(bottom, place["y"] + height)
    return bottom


def copy_atlas(source, target, name, height):
    """An atlas (DDS and its JSON), the DDS cut to ``height`` rows when one is given."""
    picture = (source / f"{name}.dds").read_bytes()
    text = (source / f"{name}.json").read_bytes().decode("utf-8")
    if height is not None:
        width, old_height, _ = dds.info(picture)
        if lowest_frame(text) > height:
            raise ValueError(f"{name}: its frames reach row {lowest_frame(text)}, below {height}")
        picture = dds.cut_height(picture, height)
        size = f'"size": {{"w":{width},"h":{old_height}}}'
        if text.count(size) != 1:
            raise ValueError(f"{name}.json: no single {size}")
        text = text.replace(size, f'"size": {{"w":{width},"h":{height}}}')
    (target / f"{name}.dds").write_bytes(picture)
    (target / f"{name}.json").write_bytes(text.encode("utf-8"))


def build(mod):
    source = INPUT / mod["source"]
    target = OUTPUT / mod["name"]
    if target.exists():
        shutil.rmtree(target)
    (target / PARTICLES).mkdir(parents=True)
    for name in mod["copy"]:
        shutil.copyfile(source / name, target / name)
    info = json.loads((source / "info.json").read_text(encoding="utf-8"))
    info["Title"] = mod["name"]
    info["Description"] = mod["description"]
    (target / "info.json").write_text(json.dumps(info, separators=(",", ":"), ensure_ascii=False),
                                      encoding="utf-8")
    for name, settings in mod["particles"].items():
        (target / PARTICLES / f"{name}.json").write_bytes(particle_text(settings).encode("utf-8"))
    if mod["atlases"]:
        (target / ATLASES).mkdir(parents=True)
    for name, height in mod["atlases"].items():
        copy_atlas(source / ATLASES, target / ATLASES, name, height)
    return target


def folder_size(folder):
    return sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for mod in MODS:
        target = build(mod)
        before = folder_size(INPUT / mod["source"])
        files = sorted(f.relative_to(target).as_posix() for f in target.rglob("*") if f.is_file())
        print(f"{mod['name']}: {len(files)} files, {folder_size(target) / 1e6:.1f} MB "
              f"(the old mod {before / 1e6:.1f} MB)")
        for name in files:
            print("   ", name)


if __name__ == "__main__":
    main()
