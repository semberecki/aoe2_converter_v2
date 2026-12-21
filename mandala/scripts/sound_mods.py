r"""Two old sound mods brought up to today's game: Original Sounds (2397) and Clear Villager Creation Sound (14329).

    .venv\Scripts\python.exe scripts\sound_mods.py collect     (on the PC with the game)
    .venv/bin/python scripts/sound_mods.py                     (anywhere, e.g. on super)

`collect` copies the game's data file and dat/sounds.json into GAME, so
that the mods can be built and checked where the game is not installed.

How a mod replaces a sound today: since update 141935 (April 2025) the game
keeps all its audio in Wwise packages (wwise/*.pck) and has no
resources/_common/drs/sounds folder of its own, but it still takes loose .wem
files from a mod's resources/_common/drs/sounds by name -

* unit, building and ambient sounds by the file names of the data file's sound
  table (``ready.wav`` -> ``ready.wem``), with the data's capitals;
* alert and interface sounds by their Wwise event names in dat/sounds.json
  without ``Play_`` (``Play_Age_Up`` -> ``Age_Up.wem``).

A file under any other name is never loaded; every file written is checked to
have one of these names.

Original Sounds (2397, StepS, 2019-2020) holds 510 sounds of the original
game under the names the Definitive Edition used in 2019, and one tiny silent
file copied under 263 more names: it mutes what the original game had nothing
of - animals' select, move and attack-order calls, saddles, flails, debris, the
bow and crossbow releases (the original arrow sound comes from the arrow
itself). What changed since, and what is done about it:

* names the game renamed: ``fdie2`` is now ``fdie7`` (a female villager's
  death), ``milibla2``/``miliblad`` ``millbla2``/``millblad`` (the mill),
  ``rhinodie1`` ``rhinodie``, the gate orders' events
  ``Play_Order_Gate_Close``/``_Open`` - RENAMED;
* names the game no longer has: cow and llama idles, dim1-3, dis1-3, dolphin
  splash-outs 4 and 5, a copy of ARRG and the silent template - LEFT_OUT;
* the sheep's bleats (``sselect``, ``smove``, ``sfid1``-``3``) - SHARED, left
  out since 2026-12-14: the Capybara's unit and idle animations name the same
  three entries of the sound table (458 select, 457 move and attack order,
  456 idle), so these files make it bleat like a sheep (heard in game on a
  move order); without them both animals play the game's own events
  (``Play_Sheep_Select``, ``Play_Capybara_Move``, ...). Copies of the five
  files are in output/24_sound_mods/removed_sheep_sounds;
* sounds added since: the second goose idle gets the first one's sound and the
  wild camel's and dromedary's death the camel's (COPIED); dolphin splash-ins
  4 and 5 are muted like 1-3 and the mounted crossbowman's shot like the foot
  crossbowman's release (MUTED); so are the calls (CALLS) of the animals new in
  the game (NEW_ANIMALS), as the old animals' calls are - their attack, death
  and thud sounds stay the game's, as the old animals keep their fight sounds.

The 37 alert and interface sounds keep their names, which match the events'
capitals. (They played silence after update 141935; update 145651 fixed a
sound-mod bug, and players report such files working again when the capitals
match. Not tried here.)

Clear Villager Creation Sound (14329, ShadowLike66, 2020) is one file,
``ready.wem``: a voice saying "Villager", 1.17 s, with a quarter of a second
of near silence (about -65 dBFS) before the word and as much after it, in two
identical channels. Kept: VILLAGER_KEEP of it, faded in and out over
VILLAGER_FADE at the cuts, in one channel, at its own level (peak -3.2 dBFS).

Written to OUTPUT, one folder per mod with a new title and description in its
info.json and the source's thumbnail; the villager clip before and after also
as plain .wav files in OUTPUT/previews, to listen to outside the game.
"""
import json
import re
import shutil
import struct
import sys
from pathlib import Path
from typing import Dict, Set, Tuple

import numpy as np

from mandala import genie
from mandala import modinfo  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
SOURCE = PROJECT.parent / "input" / "mods_others"     # the source mods, as downloaded
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\dat")
GAME = PROJECT.parent / "input" / "game" / "24_sound_mods"   # the game's data file and sounds.json,
                                                        # as `collect` copies them
OUTPUT = PROJECT.parent / "output" / "24_sound_mods"
SOUNDS = "2397_Original Sounds"                       # the source mods, in SOURCE
VILLAGER = "14329_Clear Villager Creation Sound"
SOUNDS_V2 = "[sempire] 2397_Original Sounds v2"       # the mods written, in OUTPUT
VILLAGER_V2 = "[sempire] 14329_Clear Villager Creation Sound v2"
RENAMED = {"fdie2": "fdie7", "milibla2": "millbla2", "miliblad": "millblad", "rhinodie1": "rhinodie",
           "Gate_Close": "Order_Gate_Close", "Gate_Open": "Order_Gate_Open"}
LEFT_OUT = ["cowidle1", "cowidle2", "llamaidle1", "llamaidle2", "dim1", "dim2", "dim3", "dis1", "dis2", "dis3",
            "dolphinsplashout4", "dolphinsplashout5", "ARRG - Copy", "!_empty_ultrasmall_audio_file"]
SHARED = ["sselect", "smove", "sfid1", "sfid2", "sfid3"]     # the sheep's bleats, which the Capybara would play too
COPIED = {"gooseidle2": "gooseidle1",
          "wcamdie1": "camdie1", "wcamdie2": "camdie2", "wcamdie3": "camdie3", "wcamdie4": "camdie4"}
MUTED = ["dolphinsplashin4", "dolphinsplashin5"] + [f"Shoot_Mounted_Crossbowman_{i}" for i in range(1, 7)]
NEW_ANIMALS = ("seal", "lynx", "elk", "pheasant", "flaming_bird", "walrus", "raven")
CALLS = ("idle", "select", "move", "attack_order", "running")    # muted: <Animal>_<Call>_<n>
SILENT = "!_empty_ultrasmall_audio_file"     # the source's own silent file, copied for every muted sound
# loaded by the game though neither of its lists names it (it went silent with the others in 2025)
UNLISTED = ["Chat_Received_2"]
VILLAGER_KEEP = (0.235, 0.920)               # seconds of the clip kept: from the breath to the word's end
VILLAGER_FADE = (0.010, 0.030)               # fade in, fade out (seconds)
DATE = "2026-12-02"
SOUNDS_INFO = {
    "Author": "Unpublished",
    "Description": "The original game's sounds instead of the Definitive Edition's; sounds the original game had "
                   "nothing of are muted (Original Sounds, 2397, by StepS). v2 (" + DATE + "): names the game has "
                   "changed since 2019 follow it (female villager death, mill, rhino death, gate orders); sounds "
                   "added since get the original or are muted by the same rule (dolphin splashes, goose, wild camel "
                   "and dromedary death, mounted crossbowman shot, the calls of seal, lynx, elk, pheasant, walrus, "
                   "raven and flaming bird); files the game no longer asks for left out. 2026-12-14: the sheep's "
                   "select, move and idle bleats left out, as the Capybara would play them too.",
}
VILLAGER_INFO = {
    "Author": "ShadowLike66",
    "Description": "The villager creation sound replaced by a voice saying 'Villager', to notice each new villager "
                   "(Clear Villager Creation Sound, 14329, by ShadowLike66). v2 (" + DATE + "): the quarter second "
                   "of silence before the word cut, so the word comes as the villager appears; one channel instead "
                   "of two identical ones.",
}
# -------------------------------------------------------------------------

SOUND_DIR = Path("resources") / "_common" / "drs" / "sounds"
DATA_FILE = "empires2_x2_p1.dat"
EVENTS_FILE = "sounds.json"


def collect():
    """Copy the game's data file and sounds.json into GAME (those not there yet, or changed)."""
    GAME.mkdir(parents=True, exist_ok=True)
    copied = 0
    for name in (DATA_FILE, EVENTS_FILE):
        path, target = INSTALL / name, GAME / name
        if not target.exists() or target.stat().st_size != path.stat().st_size:
            shutil.copy2(path, target)
            copied += 1
    print(f"{copied} of 2 files copied to {GAME}")


def game_names() -> Tuple[Set[str], Set[str]]:
    """The names the game takes sounds by: the sound table's file names and the events' names."""
    names = genie.sound_names(genie.load(GAME / DATA_FILE))
    events = json.loads((GAME / EVENTS_FILE).read_text(encoding="utf-8"))["sound_list"]
    return names, {e["name"][len("Play_"):] for e in events if e["name"].startswith("Play_")}


def _new_folder(name: str) -> Path:
    folder = OUTPUT / name
    if folder.exists():
        shutil.rmtree(folder)
    (folder / SOUND_DIR).mkdir(parents=True)
    return folder


def _write_info(source: Path, folder: Path, title: str, info: Dict[str, str]):
    content = {"Author": info["Author"], "CacheStatus": 0, "Description": info["Description"], "Title": title}
    modinfo.write(folder / "info.json", content, compact=True)
    shutil.copy2(source / "thumbnail.jpg", folder / "thumbnail.jpg")


def sounds_plan(files: Dict[str, Path], names: Set[str], events: Set[str]) -> Dict[str, Path]:
    """What Original Sounds v2 holds: name -> the source file it is a copy of."""
    # the data spells them Seal_Idle_1, Elk_Attack_Order_1: found ignoring case, written as spelled
    calls = re.compile(r"(%s)_(%s)_\d+" % ("|".join(NEW_ANIMALS), "|".join(CALLS)), re.IGNORECASE)
    new_calls = sorted(n for n in names if calls.fullmatch(n))
    if not new_calls:
        raise ValueError("the game's data names no calls of the new animals")
    plan: Dict[str, Path] = {}
    for stem, path in files.items():
        if stem not in LEFT_OUT and stem not in SHARED:
            plan[RENAMED.get(stem, stem)] = path
    added = [(stem, files[source]) for stem, source in COPIED.items()]
    added += [(stem, files[SILENT]) for stem in MUTED + new_calls]
    for stem, path in added:
        if stem in plan:
            raise ValueError(f"{stem}: the source has it already")
        plan[stem] = path
    for stem in LEFT_OUT:
        if stem in names or stem in events:
            raise ValueError(f"{stem} is left out, but the game asks for it")
    unknown = sorted(s for s in plan if s not in names and s not in events and s not in UNLISTED)
    if unknown:
        raise ValueError(f"names the game never loads: {unknown}")
    return plan


def build_sounds(names: Set[str], events: Set[str]):
    source = SOURCE / SOUNDS
    files = {p.stem: p for p in (source / SOUND_DIR).glob("*.wem")}
    plan = sounds_plan(files, names, events)
    folder = _new_folder(SOUNDS_V2)
    for stem, path in sorted(plan.items()):
        shutil.copyfile(path, folder / SOUND_DIR / f"{stem}.wem")
    _write_info(source, folder, SOUNDS_V2, SOUNDS_INFO)
    silent = (files[SILENT]).read_bytes()
    muted = sum(1 for p in plan.values() if p.read_bytes() == silent)
    print(f"{SOUNDS_V2}: {len(plan)} files ({len(plan) - muted} sounds, {muted} muted) from {len(files)}: "
          f"{len(RENAMED)} renamed, {len(LEFT_OUT) + len(SHARED)} left out, "
          f"{len(plan) - len(files) + len(LEFT_OUT) + len(SHARED)} added; "
          f"{sum(1 for s in plan if s in events)} alert/interface sounds by event name")


def read_pcm(path: Path) -> Tuple[int, np.ndarray]:
    """A 16-bit PCM .wem (or .wav): its rate and samples (frames x channels)."""
    data = path.read_bytes()
    chunks, p = {}, 12
    while p + 8 <= len(data):
        cid, size = struct.unpack_from("<4sI", data, p)
        chunks[cid] = data[p + 8:p + 8 + size]
        p += 8 + size + (size & 1)
    tag, channels, rate, _avg, _align, bits = struct.unpack_from("<HHIIHH", chunks[b"fmt "])
    if tag not in (0x0001, 0xFFFE) or bits != 16:
        raise ValueError(f"{path.name}: not 16-bit PCM (format {tag:#x}, {bits} bits)")
    return rate, np.frombuffer(chunks[b"data"], dtype="<i2").reshape(-1, channels)


def pcm_wem(rate: int, samples: np.ndarray) -> bytes:
    """One channel of 16-bit samples as a Wwise PCM .wem, laid out as the game's mods have it."""
    pcm = samples.astype("<i2").tobytes()
    # format 0xFFFE, 1 channel, rate, bytes a second, block, 16 bits, 6 bytes more: 0 and the
    # channel layout (1 channel, the centre speaker), as the silent file of Original Sounds
    fmt = struct.pack("<HHIIHHHHI", 0xFFFE, 1, rate, rate * 2, 2, 16, 6, 0, 0x4101)
    body = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"JUNK" + struct.pack("<I", 4) + b"\0" * 4
    body += b"data" + struct.pack("<I", len(pcm)) + pcm + (b"\0" if len(pcm) & 1 else b"")
    return b"RIFF" + struct.pack("<I", len(body)) + body


def plain_wav(rate: int, samples: np.ndarray) -> bytes:
    """16-bit samples (frames x channels, or one channel) as a plain .wav any player opens."""
    samples = samples.reshape(len(samples), -1)
    channels = samples.shape[1]
    pcm = samples.astype("<i2").tobytes()
    fmt = struct.pack("<HHIIHH", 1, channels, rate, rate * 2 * channels, 2 * channels, 16)
    body = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
    return b"RIFF" + struct.pack("<I", len(body)) + body


def trimmed(rate: int, samples: np.ndarray, keep: Tuple[float, float], fade: Tuple[float, float]) -> np.ndarray:
    """``samples`` from keep[0] to keep[1] seconds, the channels mixed into one, faded at both cuts."""
    start, end = (round(t * rate) for t in keep)
    mono = samples[start:end].astype(float).mean(axis=1)
    fade_in, fade_out = (round(t * rate) for t in fade)
    mono[:fade_in] *= np.linspace(0.0, 1.0, fade_in, endpoint=False)
    mono[len(mono) - fade_out:] *= np.linspace(1.0, 0.0, fade_out)
    return np.round(mono).astype(np.int16)


def build_villager(names: Set[str]):
    if "ready" not in names:
        raise ValueError("the game's data has no sound named ready")
    source = SOURCE / VILLAGER
    rate, samples = read_pcm(source / SOUND_DIR / "ready.wem")
    if samples.shape[1] > 1 and not all((samples[:, 0] == samples[:, c]).all() for c in range(samples.shape[1])):
        print("  (the channels differ; they are mixed)")
    out = trimmed(rate, samples, VILLAGER_KEEP, VILLAGER_FADE)
    folder = _new_folder(VILLAGER_V2)
    (folder / SOUND_DIR / "ready.wem").write_bytes(pcm_wem(rate, out))
    _write_info(source, folder, VILLAGER_V2, VILLAGER_INFO)
    previews = OUTPUT / "previews"          # .wem plays only in the game: the clip before and after
    previews.mkdir(parents=True, exist_ok=True)
    (previews / "villager_ready_v1.wav").write_bytes(plain_wav(rate, samples))
    (previews / "villager_ready_v2.wav").write_bytes(plain_wav(rate, out))

    def peak(a):
        return 20 * np.log10(max(np.abs(a.astype(float)).max(), 1) / 32768)
    print(f"{VILLAGER_V2}: ready.wem {len(samples) / rate:.3f} s -> {len(out) / rate:.3f} s, "
          f"{samples.shape[1]} -> 1 channel; peak {peak(samples):.1f} -> {peak(out):.1f} dBFS")


def main():
    if sys.argv[1:] == ["collect"]:
        collect()
        return
    names, events = game_names()
    print(f"the game takes sounds by {len(names)} file names and {len(events)} event names")
    build_sounds(names, events)
    build_villager(names)


if __name__ == "__main__":
    main()
