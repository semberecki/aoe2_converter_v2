r"""Read-only audit of the mods in the game's mods folder (2026-12-03).

    cd new_mandala\mandala
    .venv\Scripts\python.exe ..\experiments\2026-12-03_mod_audit\audit_installed.py > ..\experiments\2026-12-03_mod_audit\report.txt

Reads the game's mod list (mods\mod-status.json), every mod folder it names,
the game's own graphics and its data file. Writes nothing but its report (to
stdout). Runs on this PC: the game and the installed mods are not on super,
and it reads only file headers and frame headers.

1. The mod list: entries whose folder is missing; local folders not listed.
2. Files that two or more switched-on mods carry: which one the game takes
   (priority 1 wins), and mods that lose all or part of their files that way.
3. Every SLD of a [sempire] mod: readable to its last byte; its frame count
   against the game's own file of that name and against the data file
   (frames x angles); frames wider than 4096 px (the game drops the shadow
   then); for files that keep the game's picture, whether the anchor moved by
   a multiple of 4 px (else the 4x4 blocks are cut anew and the picture
   blurs); whether the data file names the sprite at all.
4. Particle .json of [sempire] mods: the textures they name exist.
5. info.json parses.
6. The newest file of the game's install (a patch after the builds would
   make the copies the mods were built from stale).
7. Every mod built in output/ against its installed copy, with mod_map.py's
   own comparison (imported, so output/0_mod_list/mod_map/MODS.md is not rewritten).
"""
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2] / "mandala"
sys.path.insert(0, str(PROJECT))
from mandala import genie  # noqa: E402

MODS = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods")
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE")
GRAPHICS = INSTALL / "resources" / "_common" / "drs" / "graphics"
PARTICLES = INSTALL / "resources" / "_common" / "particles"
DAT = INSTALL / "resources" / "_common" / "dat" / "empires2_x2_p1.dat"
REL_GRAPHICS = ("resources", "_common", "drs", "graphics")
# folders the install no longer has (its audio moved into wwise\*.pck in 2025) where the
# game still reads loose files from mods (sound mods tested in game 2026-12-02)
MOD_ONLY_DIRS = {"resources/_common/drs/sounds", "resources/_common/sound/music"}
OUTPUT = Path(__file__).resolve().parents[2] / "output"
WIDE = 4096


def walk_sld(path: Path):
    """(frames as (width, height, anchor_x, anchor_y, type)), problem or None)."""
    frames = []
    size = path.stat().st_size
    with open(path, "rb") as f:
        head = f.read(16)
        if len(head) < 16 or head[:4] != b"SLDX":
            return frames, "not an SLD"
        _version, count, _zero, unknown, _opacity = struct.unpack_from("<HHHHI", head, 4)
        f.seek(14 if unknown == 14 else 16)
        for i in range(count):
            fh = f.read(12)
            if len(fh) < 12:
                return frames, f"ends after {i} of {count} frames"
            width, height, ax, ay, ftype, _flags, _index = struct.unpack("<HHhhBBH", fh)
            frames.append((width, height, ax, ay, ftype))
            for bit in (1, 2, 4, 8, 16):
                if ftype & bit:
                    raw = f.read(4)
                    if len(raw) < 4:
                        return frames, f"ends inside frame {i}"
                    length, = struct.unpack("<I", raw)
                    if length < 4:
                        return frames, f"bad layer length in frame {i}"
                    f.seek(((length + 3) & ~3) - 4, 1)
        rest = size - f.tell()
    if rest < 0:
        return frames, f"layers run {-rest} bytes past the end"
    if rest > 3:
        return frames, f"{rest} bytes after the last frame"
    return frames, None


def smx_count(path: Path):
    with open(path, "rb") as f:
        head = f.read(8)
    if head[:4] != b"SMPX":
        return None
    return struct.unpack_from("<H", head, 6)[0]


def dat_names(data: bytes):
    """Every text of the data file, lower case -> as written."""
    names = {}
    for m in re.finditer(rb"`\n(..)", data, re.S):
        length, = struct.unpack("<H", m.group(1))
        if 3 <= length <= 80:
            text = data[m.end():m.end() + length]
            if all(32 <= c < 127 for c in text):
                names.setdefault(text.decode("ascii").lower(), text.decode("ascii"))
    return names


def files_of(root: Path):
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}


def installed_against_builds(out):
    """Section 7, with mod_map.py's own comparison (SHA-1 file by file, info.json by title)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("mod_map", PROJECT / "scripts" / "mod_map.py")
    mod_map = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod_map)
    out("## 7. Installed copies against the builds in output/ (mod_map.py's comparison)")
    built = sorted({p.parent for p in OUTPUT.rglob("info.json")
                    if "org" not in p.relative_to(OUTPUT).parts and p.parent.parent != OUTPUT})
    for mod in built:
        game = MODS / "local" / mod.name
        if not game.is_dir():
            out(f"- not installed: `{mod.relative_to(OUTPUT).as_posix()}`")
            continue
        status, details = mod_map.compare_mod(mod, game)
        out(f"- `{mod.name}`: {status}")
        for line in details:
            out(f"    {line}")
    for game, parts, _text in mod_map.LOOSE:
        folders = [OUTPUT / folder for folder, _ in parts]
        status, details = mod_map.compare_loose(folders, MODS / "local" / game)
        out(f"- `{game}` (from {', '.join(f for f, _ in parts)}): {status}")
        for line in details:
            out(f"    {line}")
    out()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = print
    status = json.loads((MODS / "mod-status.json").read_text(encoding="utf-8"))["Mods"]
    out("# Audit of the installed mods (read-only), mod-status.json has", len(status), "entries\n")

    # ---------------------------------------------------------------- 1. mod list
    out("## 1. Mod list against the folders")
    listed = set()
    mods = []           # (priority, enabled, name, folder)
    for m in status:
        rel = m["Path"].replace("//", "/")
        folder = MODS / rel
        listed.add(rel.lower())
        if not folder.is_dir():
            out(f"- entry {m['Priority']} ({'on' if m['Enabled'] else 'off'}) `{rel}`: folder missing")
            continue
        mods.append((m["Priority"], m["Enabled"], rel, folder))
    for kind in ("local", "subscribed"):
        for folder in sorted((MODS / kind).iterdir()):
            if folder.is_dir() and f"{kind}/{folder.name}".lower() not in listed:
                out(f"- folder `{kind}/{folder.name}` is not in the list (the game adds a new one at the end)")
            elif folder.is_file():
                out(f"- loose file `{kind}/{folder.name}` (not a mod), dated "
                    f"{__import__('datetime').datetime.fromtimestamp(folder.stat().st_mtime):%Y-%m-%d %H:%M}")
    for p in sorted(MODS.iterdir()):
        if p.name not in ("local", "subscribed", "mod-status.json") and not p.name.startswith("local-redundant"):
            out(f"- loose item in the mods folder (the game does not read it): `{p.name}`")
    out()

    # ---------------------------------------------------------------- 2. overlaps
    # A mod's file counts only where the game has a folder of that name: files in side
    # folders (old/, smx/, backups) are never asked for.
    game_dirs, game_paths, newest = set(), set(), []
    for p in INSTALL.rglob("*"):
        low = p.relative_to(INSTALL).as_posix().lower()
        if p.is_dir():
            game_dirs.add(low)
        else:
            game_paths.add(low)
            newest.append((p.stat().st_mtime, p))
    out("## 2. What each mod's files are, and files carried by two or more switched-on mods (priority 1 wins)")
    carriers = defaultdict(list)            # rel path (lower) -> [(priority, mod)]
    mod_files = {}
    kinds = {}
    for prio, enabled, rel, folder in mods:
        fs = files_of(folder)
        mod_files[rel] = fs
        kind = Counter()
        for name in fs:
            low = name.lower()
            if "/" not in low:
                kind["mod root (info.json, thumbnail)"] += 1
                continue
            parent = low.rsplit("/", 1)[0]
            if parent in MOD_ONLY_DIRS:
                kind["loose sounds or music (read from mods only)"] += 1
                if enabled:
                    carriers[low].append((prio, rel))
                continue
            if parent not in game_dirs:
                kind["side folders the game does not have"] += 1
                continue
            kind["replace a game file" if low in game_paths else "new files in game folders"] += 1
            if enabled:
                carriers[low].append((prio, rel))
        kinds[rel] = kind
    lost = defaultdict(Counter)             # loser -> Counter(winner)
    for name, who in carriers.items():
        if len(who) > 1:
            who.sort()
            for _p, loser in who[1:]:
                lost[loser][who[0][1]] += 1
    for prio, enabled, rel, folder in mods:
        kind = kinds[rel]
        live = (kind["replace a game file"] + kind["new files in game folders"]
                + kind["loose sounds or music (read from mods only)"])
        line = f"- {prio} {'on ' if enabled else 'off'} `{rel}`: " + ", ".join(f"{v} {k}" for k, v in kind.items())
        if enabled and rel in lost:
            lose = sum(lost[rel].values())
            whole = " - ALL of them, the mod adds nothing" if lose >= live else ""
            winners = ", ".join(f"{w} ({c})" for w, c in lost[rel].most_common())
            line += f"; loses {lose} of its {live} live files{whole} to: {winners}"
        out(line)
    # the same graphic as .sld in one mod and .smx in another
    stems = defaultdict(set)
    for name, who in carriers.items():
        if name.endswith((".sld", ".smx", ".slp")):
            for _p, rel in who:
                stems[name.rsplit(".", 1)[0]].add((name.rsplit(".", 1)[1], rel))
    mixed = {s: v for s, v in stems.items() if len({e for e, _ in v}) > 1 and len({r for _, r in v}) > 1}
    if mixed:
        out(f"- {len(mixed)} graphics come as .sld from one mod and .smx from another, e.g.:")
        for s, v in list(mixed.items())[:10]:
            out(f"    {s.rsplit('/', 1)[-1]}: " + "; ".join(f"{e} in {r}" for e, r in sorted(v)))
    out()

    # ---------------------------------------------------------------- 3. sprites
    out("## 3. Sprites of the [sempire] mods")
    data = genie.load(DAT)
    names = dat_names(data)
    game_files = {p.name.lower(): p for p in GRAPHICS.iterdir() if p.is_file()}
    game_walk = {}

    def game_frames(name):
        if name not in game_walk:
            p = game_files.get(name)
            game_walk[name] = walk_sld(p) if p is not None and name.endswith(".sld") else (None, None)
        return game_walk[name]

    for prio, enabled, rel, folder in mods:
        if "[sempire]" not in rel:
            continue
        notes = []
        counts = Counter()
        side = Counter()
        for name, path in sorted(mod_files[rel].items()):
            parts = tuple(name.split("/"))
            low = path.name.lower()
            if not low.endswith((".sld", ".smx")):
                continue
            counts["sprites"] += 1
            if parts[:4] != REL_GRAPHICS or len(parts) != 5:
                counts["in side folders (not read)"] += 1
                side["/".join(parts[:-1])] += 1
                continue
            stem = low.rsplit(".", 1)[0]
            x1 = re.sub(r"_x2$", "_x1", stem)
            in_dat = x1 in names or stem in names
            graphics = genie.graphics(data, names[x1]) if x1 in names else []
            expected = sorted({g.frames * g.angles for g in graphics})
            if low.endswith(".smx"):
                n = smx_count(path)
                counts["smx"] += 1
                game = game_files.get(low)
                gn = smx_count(game) if game is not None and low.endswith(".smx") else None
                if not in_dat and game is None and (stem + ".sld") not in game_files:
                    counts["smx not asked for"] += 1
                    notes.append(f"  - {path.name}: SMX, neither the data file nor the game's folder has this name")
                continue
            frames, problem = walk_sld(path)
            if problem:
                counts["broken"] += 1
                notes.append(f"  - {path.name}: BROKEN: {problem}")
                continue
            n = len(frames)
            wide = max((f[0] for f in frames), default=0)
            if wide > WIDE:
                counts["wider than 4096"] += 1
                notes.append(f"  - {path.name}: frames up to {wide} px wide (the game drops the shadow over {WIDE})")
            gframes, gproblem = game_frames(low)
            if gframes is None:
                if not in_dat:
                    counts["name not in the game"] += 1
                    notes.append(f"  - {path.name}: the game has no file and the data file no sprite of this name")
                else:
                    counts["new file (no game file)"] += 1
                    if expected and n not in expected and n - 1 not in expected:
                        counts["frame count off"] += 1
                        notes.append(f"  - {path.name}: {n} frames, the data file wants {expected}")
                continue
            gn = len(gframes)
            if n != gn and abs(n - gn) != 1:
                counts["frame count off"] += 1
                notes.append(f"  - {path.name}: {n} frames, the game's file {gn}, the data file {expected}")
                continue
            if n != gn:
                counts["frame count +-1"] += 1
            # anchor shift against the game's own file, frame by frame
            shifts = Counter((a[2] - b[2], a[3] - b[3]) for a, b in zip(frames, gframes))
            off = sum(c for (dx, dy), c in shifts.items() if dx % 4 or dy % 4)
            if off:
                counts["anchor off the 4-px grid"] += 1
                top = ", ".join(f"({dx},{dy})x{c}" for (dx, dy), c in shifts.most_common(3))
                notes.append(f"  - {path.name}: {off} of {min(n, gn)} frames moved by a non-multiple of 4 "
                             f"against the game's file: {top}")
            else:
                counts["on the grid"] += 1
        notes[:0] = [f"  - side folder {d}: {c} sprites" for d, c in sorted(side.items())]
        summary = ", ".join(f"{k} {v}" for k, v in counts.items())
        out(f"- {prio} {'on ' if enabled else 'off'} `{rel}`: {summary or 'no sprites'}")
        limit = 25
        for line in notes[:limit]:
            out(line)
        if len(notes) > limit:
            out(f"  - ... and {len(notes) - limit} more")
    out()

    # ---------------------------------------------------------------- 4. particles
    out("## 4. Particle files of the [sempire] mods")
    game_particles = {p.name.lower() for p in PARTICLES.rglob("*") if p.is_file()} if PARTICLES.is_dir() else set()
    for prio, enabled, rel, folder in mods:
        if "[sempire]" not in rel:
            continue
        jsons = [p for n, p in mod_files[rel].items() if "/particles/" in n.lower() and n.lower().endswith(".json")]
        if not jsons:
            continue
        theirs = {p.name.lower() for p in mod_files[rel].values()}
        for j in jsons:
            text = j.read_text(encoding="utf-8-sig", errors="replace")
            try:
                json.loads(text)
            except ValueError as problem:
                out(f"- `{rel}` {j.name}: does not parse ({problem})")
            # textures are .dds; the .png names in a TexturePacker atlas description are
            # its frames inside the atlas, not files
            refs = set(re.findall(r'"([^"]+\.dds)"', text, re.I))
            missing = [r for r in refs if Path(r).name.lower() not in theirs | game_particles]
            frames = len(set(re.findall(r'"([^"]+\.png)"', text, re.I)))
            copies = len(set(re.findall(r'"([^"]+ — kopia\.png)"', text, re.I)))
            out(f"- `{rel}` {j.name}: names {len(refs)} textures" +
                (f", MISSING: {missing}" if missing else ", all there") +
                (f"; an atlas description with {frames} frame names" if frames else "") +
                (f" ({copies} of them named '... — kopia.png')" if copies else ""))
    out()

    # ---------------------------------------------------------------- 5. info.json
    out("## 5. info.json")
    for prio, enabled, rel, folder in mods:
        info = folder / "info.json"
        if not info.is_file():
            out(f"- {prio} `{rel}`: no info.json")
            continue
        text = info.read_text(encoding="utf-8-sig")
        try:
            json.loads(text, strict=False)
        except ValueError as problem:
            out(f"- {prio} `{rel}`: info.json does not parse ({problem}) - the game wrote a \" "
                f"inside a text without escaping it")
            continue
        built = next((p for p in OUTPUT.rglob("info.json") if p.parent.name == folder.name), None)
        if built is not None and '\\"' in built.read_text(encoding="utf-8-sig"):
            out(f"- {prio} `{rel}`: the build's texts hold a \" - the game cut its description there")
    out("- (every other info.json parses)\n")

    # ---------------------------------------------------------------- 6. game install
    out("## 6. Newest files of the game's install")
    from datetime import datetime
    for t, p in sorted(newest, reverse=True)[:6]:
        out(f"- {datetime.fromtimestamp(t):%Y-%m-%d %H:%M} {p.relative_to(INSTALL)}")
    data_files = [(t, p) for t, p in newest if p.relative_to(INSTALL).parts[0] in ("resources", "widgetui", "wwise")]
    t, p = max(data_files)
    out(f"- newest data file (resources, widgetui, wwise): {datetime.fromtimestamp(t):%Y-%m-%d %H:%M} "
        f"{p.relative_to(INSTALL)}")
    out()
    installed_against_builds(out)


if __name__ == "__main__":
    main()
