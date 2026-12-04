r"""Two official particle mods brought up to date with the game (2026-12-04).

INPUT holds the event mods by "AoE Official" as downloaded
(input_data\9_event_mods\events\<event>\official\<mod>). Two of them replace particle
files whose own versions in the game have gained settings since the mods
were made (2020); a mod's file replaces the game's as a whole, so the mod's
effect goes without them:

* 15544 [Mayhem] Calculating Research FX - the formulas over a building
  that is researching (building_researching_glow_2x2, _3x3, _4x4);
* 19319 [Anniversary2020] Research Complete Confetti FX - confetti when a
  research or an upgrade is done (building_research_complete_*,
  upgrade_building_*).

What is taken from the game's files of the same names, and what is not:

* taken, as they say how the effect behaves and not how the game's own
  picture looks: StartMode Fade (fades in), SortBias 100 (drawn above what
  stands next to it) and Timer Real (runs in real time, not at the game's
  speed) for the researching glow; Timer Real for the upgrade effect;
* not taken: Alpha 2 / 0.5 and AlphaStart 3 -> AlphaEnd 0 (set for the
  game's own faint glow; the mods bring their own pictures), the fades of
  the game's research-complete glow (StartMode/StopMode Fade with their
  durations: the confetti plays to its end, StopMode Complete), StartDelay2
  0.2 (the effect up to 0.2 s late) and DisplayLevel High (it may hide the
  effect at lower effect settings) - the same choices as for the [sempire]
  particle mods on 2026-11-30 (particle_mods.py).

So the confetti's three building_research_complete files stay as they are:
the game's file has gained nothing that fits them.

The official mods count as v1; the results are "... v2", named as the other
fixed official mods: "[sempire] official <the mod's folder> v2". Atlases and
thumbnails are copied as they are.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\official_particle_mods.py

It writes OUTPUT/<mod>, each a folder that goes as it is into the game's
mods\local, and replaces those folders if they are there already. Turn the
official mod off when using its v2: both replace the same files.
"""
import json
import shutil
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import modinfo                      # noqa: E402
from particle_mods import particle_text          # noqa: E402

# ---------------------------------------------------------------- settings
INPUT = PROJECT.parent / "input_data" / "9_event_mods" / "events"
OUTPUT = PROJECT.parent / "output" / "7_effects" / "particle_mods"
PARTICLES = Path("resources/_common/particles")

GLOW = {"StartMode": "Fade", "SortBias": 100, "Timer": "Real"}     # as the game's building_researching_glow_*
UPGRADE = {"Timer": "Real"}                                         # as the game's upgrade_building_*

MODS = [
    # source: the official mod under INPUT; name: the folder written and the
    # mod's title; add: particle file -> the settings added to it (a file
    # not named is copied as it is)
    dict(source="2020_05_Mayhem/official/15544_[Mayhem] Calculating Research FX",
         name="[sempire] official 15544_[Mayhem] Calculating Research FX v2",
         description="Calculating effects on buildings researching technologies or upgrading units. "
                     "The official mod [Mayhem] Calculating Research FX (15544, by AoE Official), v2 "
                     "(2026-12-04): fades in, is drawn above what stands next to the building and runs "
                     "in real time, as the game's own research glow now does. Pictures as in the "
                     "official mod. Turn the official one off when using this one: both replace the "
                     "same files.",
         add={"building_researching_glow_2x2": GLOW,
              "building_researching_glow_3x3": GLOW,
              "building_researching_glow_4x4": GLOW}),
    dict(source="2020_11_Anniversary_Event/official/19319_[Anniversary2020] Research Complete Confetti FX",
         name="[sempire] official 19319_[Anniversary2020] Research Complete Confetti FX v2",
         description="Confetti effect when research is completed. The official mod [Anniversary2020] "
                     "Research Complete Confetti FX (19319, by AoE Official), v2 (2026-12-04): the "
                     "confetti of a finished upgrade runs in real time, as the game's own upgrade effect "
                     "now does. Everything else is the official mod's, file for file. Turn the official "
                     "one off when using this one: both replace the same files.",
         add={"upgrade_building_2x2": UPGRADE,
              "upgrade_building_3x3": UPGRADE,
              "upgrade_building_4x4": UPGRADE}),
]
AUTHOR = "AoE Official; updated by [sempire]"
# -------------------------------------------------------------------------


def build(mod):
    source = INPUT / mod["source"]
    target = OUTPUT / mod["name"]
    if target.exists():
        shutil.rmtree(target)
    changed = []
    for path in sorted(p for p in source.rglob("*") if p.is_file()):
        rel = path.relative_to(source)
        out = target / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if rel.name == "info.json" and len(rel.parts) == 1:
            info = json.loads(path.read_text(encoding="utf-8"))
            info["Title"] = mod["name"]
            info["Author"] = AUTHOR
            info["Description"] = mod["description"]
            info["CacheStatus"] = 0
            modinfo.write(out, info, compact=True)
        elif rel.parent == PARTICLES and rel.stem in mod["add"]:
            settings = json.loads(path.read_text(encoding="utf-8-sig"))
            for key, value in mod["add"][rel.stem].items():
                if key in settings:
                    raise ValueError(f"{rel}: already has {key}")
                settings[key] = value
            out.write_bytes(particle_text(settings).encode("utf-8"))
            changed.append(rel.as_posix())
        else:
            shutil.copyfile(path, out)
    missing = set(mod["add"]) - {Path(c).stem for c in changed}
    if missing:
        raise ValueError(f"{mod['source']}: no particle file {sorted(missing)}")
    return target, changed


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for mod in MODS:
        target, changed = build(mod)
        files = sorted(f.relative_to(target).as_posix() for f in target.rglob("*") if f.is_file())
        print(f"{mod['name']}: {len(files)} files, {len(changed)} changed")
        for name in files:
            print("   ", "*" if name in changed else " ", name)


if __name__ == "__main__":
    main()
