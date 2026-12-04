r"""[sempire] relic glow sun light v3: the relic's sun and beam put together anew from their sources.

The user's mod (v1, 2024; v2 = v1 with the game's newer settings, 2026-11-30, by
particle_mods.py) shows a sun over every relic: the sun of the official mod
"[SunFestival] Relic Sun Marker" (94225; 156 frames of 600 x 600, 5.2 s a
loop) with the game's own relic glow, a beam of light rising from the relic
(relic_glow: 90 frames of 400 x 400, 3 s a loop, drawn at "Alpha": 2). A
particle shows one atlas only (the game's "Sprites" lists are a random choice
of one picture, as for blood), so the two are baked into every frame.

How the 2024 mod was made (the user's scripts in dds/dds_processor): the beam
stretched from 90 frames to 156 by showing frames once or twice by a
hand-made pattern; the sun's box cut out and laid over the beam with its
anchor 1 px off; a pixel taken whole from one picture or the other (the sun's
where it is opaque or the beam is under alpha 55, the beam's elsewhere);
TexturePacker packed 156 frames into a DXT5 atlas of 4096 x 4096 (v2: the
empty lower half cut off, 8.4 MB).

What this script does differently, each found by looking at v2's frames:

* the beam lies under the sun as a second layer of light ("over" in
  premultiplied alpha): where the beam crossed the sun's glow, v2 swapped
  bright glow pixels for fainter beam pixels (dark streaks in the glow), and
  the faint beam vanished inside the sun's box and came back below it;
* the glow is round: the official sun's glow is cut by its square box
  (alpha up to 28 at the box's edges, a lighter square on dark ground and in
  the fog, where the glow is not dimmed); here it goes on past the box as the
  glow fades (its fall-off fitted on every frame) and dies away smoothly at
  R_END pixels from the sun's centre;
* both loops run on without a jump: the official sun's last frame differs
  from its first by 2.8 times its usual step, the beam's by 1.7 times; the
  first frames of each loop fade over from the last ones (SUN_CROSSFADE,
  BEAM_CROSSFADE), so the loop is that many frames shorter;
* the beam moves evenly: its frames for the loop are blended between its
  own frames at the exact time, not repeated by a pattern; one round a loop
  (0.6 of the game's speed; v2 0.58) or, in the "fast beam" mod, two (1.2
  times the game's speed, the nearest to it that fits the loop);
* the beam as the game draws it: its alpha doubled, for the game's "Alpha" 2
  (v2's beam was 1.87 times the game's current one);
* the sun where the official mod puts it, its anchor on the relic's (v2: 1 px
  lower);
* transparent pixels carry the colour of the nearest visible ones instead of
  black, so that the texture filter does not darken the glow's edge, and the
  atlas is packed by this script: every frame in its own 4 x 4 blocks, DXT5
  written by mandala.dds (fitted end values; less error than the TexturePacker
  atlas of v2).

Settings as in v2 (the game's own relic_glow ones): StartMode Fade, SortBias
100, Timer Real, DisplayInFog, DimInFog false; Alpha 1.0, Scale 0.5.

    .venv\Scripts\python.exe scripts\relic_sun_mod.py collect    (on the PC with the game)
    .venv/bin/python scripts/relic_sun_mod.py                    (anywhere, e.g. on super)

`collect` copies the game's relic glow (particle and atlas) into
input_data/7_effects/particle_mods/relic_sun/game. The build writes the mods into output/7_effects/particle_mods
and pictures to compare them with v2 into PREVIEWS.
"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mandala import dds        # noqa: E402
from mandala import modinfo  # noqa: E402

# ---------------------------------------------------------------- settings
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\AoE2DE\resources\_common\particles")
GAME = PROJECT.parent / "input_data" / "7_effects" / "particle_mods" / "relic_sun" / "game"   # the game's relic glow, as `collect` copies it
OFFICIAL = PROJECT.parent / "dds" / "dds-original-mods" / "94225_[SunFestival] Relic Sun Marker"
OUTPUT = PROJECT.parent / "output" / "7_effects" / "particle_mods"
V2 = OUTPUT / "[sempire] relic glow sun light v2"            # compared with in the previews
PREVIEWS = OUTPUT / "relic glow v3 previews"
# a patch of grass from the user's movie of the relic, for the previews (left, top, right, bottom)
MOVIE = PROJECT.parent / "input_data" / "4_units_animals" / "priests" / "carry_2022" / "AoE2DE_s_yL8Tb12RUt.gif"
GRASS = (1150, 700, 1350, 960)
FOG = 0.45                       # how dark the previews' fog of war is

ATLAS = "relic_sunlight"         # the atlas's name, as in v1 and v2
BEAM_ALPHA = 2.0                 # the game draws its relic glow at "Alpha": 2
SUN_CROSSFADE = 6                # frames the sun's loop fades over from its end to its start
BEAM_CROSSFADE = 4               # the same for the beam
FIT = (60, 76)                   # radii (px from the sun's centre) the glow's fall-off is fitted on
GLOW_COLOUR = (68, 76)           # radii the colour of the glow outside the box is taken from
R_FADE, R_END = 72, 89           # the glow fades out between these radii
MODS = [
    dict(name="[sempire] relic glow sun light v3", beam_rounds=1,
         description="Sunlight glowing over relics: the official Relic Sun Marker's sun over the "
                     "game's beam of light. v3 (2026-12-02), made again from the two: the beam "
                     "under the sun as a layer of light (no dark streaks), a round glow (no "
                     "square edge), both loops without a jump, the beam moving evenly, one round "
                     "a loop as in v2."),
    dict(name="[sempire] relic glow sun light v3 fast beam", beam_rounds=2,
         description="Sunlight glowing over relics: the official Relic Sun Marker's sun over the "
                     "game's beam of light. v3 (2026-12-02) with the beam at about the game's own "
                     "speed (two rounds a loop) instead of v2's slower one."),
]
# the particle's settings; ImageCount and Duration are set from the loop
RELIC_GLOW = {
    "AtlasFile": f"textures\\atlases\\{ATLAS}.dds",
    "ImageFirst": 0,
    "ImageCount": 0,
    "Type": "Loop",
    "Duration": 0,
    "Scale": 0.5,
    "Alpha": 1.0,
    "StartMode": "Fade",
    "SortBias": 100,
    "Timer": "Real",
    "DisplayInFog": True,
    "DimInFog": False,
}
# -------------------------------------------------------------------------

PARTICLES = Path("resources/_common/particles")
ATLASES = PARTICLES / "textures/atlases"
MAX_SIDE = 4096


def collect():
    """Copy the game's relic glow (its particle settings, atlas and frame list) into GAME."""
    for relative in ("relic_glow.json", "textures/atlases/relic_glow.dds", "textures/atlases/relic_glow.json"):
        target = GAME / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(INSTALL / relative, target)
        print("copied", target)


# ---------------------------------------------------------------- reading
def atlas_frames(folder, name):
    """The frames of an atlas, each on its full canvas (sourceSize), straight RGBA float32;
    with the canvas point the frame is anchored at (its pivot) and the rectangles the frames
    were cut to on the canvas."""
    picture = np.asarray(Image.open(folder / f"{name}.dds").convert("RGBA"))
    frames, anchors, boxes = [], set(), []
    for frame in json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))["frames"]:
        x, y, w, h = (frame["frame"][k] for k in "xywh")
        if frame["rotated"]:          # TexturePacker turns a frame clockwise; turn it back
            region = np.rot90(picture[y:y + w, x:x + h], 1)
        else:
            region = picture[y:y + h, x:x + w]
        size, place = frame["sourceSize"], frame["spriteSourceSize"]
        canvas = np.zeros((size["h"], size["w"], 4), np.float32)
        canvas[place["y"]:place["y"] + h, place["x"]:place["x"] + w] = region
        frames.append(canvas)
        anchors.add((frame["pivot"]["x"] * size["w"], frame["pivot"]["y"] * size["h"]))
        boxes.append((place["x"], place["y"], place["x"] + w, place["y"] + h))
    if len(anchors) != 1:
        raise ValueError(f"{name}: frames with different anchors {anchors}")
    return np.stack(frames), anchors.pop(), boxes


def frames_per_second(particle_file):
    settings = json.loads(particle_file.read_text(encoding="utf-8"))
    return settings["ImageCount"] / settings["Duration"]


# ---------------------------------------------------------------- pictures
def premultiplied(rgba):
    out = rgba.copy()
    out[..., :3] *= rgba[..., 3:4] / 255
    return out


def straight(rgba):
    out = rgba.copy()
    alpha = rgba[..., 3:4]
    out[..., :3] = np.where(alpha > 0, rgba[..., :3] * 255 / np.maximum(alpha, 1e-6), 0)
    return out


def over(top, bottom):
    """``top`` laid over ``bottom``, both premultiplied."""
    return top + bottom * (1 - top[..., 3:4] / 255)


def smooth_end(r, start, end):
    """1 inside ``start``, 0 beyond ``end``, smooth between."""
    t = np.clip((r - start) / (end - start), 0, 1)
    return 1 - t * t * (3 - 2 * t)


def round_glow(sun, boxes):
    """The sun's frames (straight RGBA, on the beam's canvas) with the glow carried on past the
    box the official frames are cut to and faded out round; returns the frames and the centre."""
    opaque = (sun[..., 3] >= 250).mean(0)
    ys, xs = np.mgrid[0:sun.shape[1], 0:sun.shape[2]].astype(np.float32)
    centre = ((xs * opaque).sum() / opaque.sum(), (ys * opaque).sum() / opaque.sum())
    r = np.hypot(xs - centre[0], ys - centre[1])
    if centre[1] - R_END < 0 or centre[0] - R_END < 0 or centre[0] + R_END >= sun.shape[2]:
        raise ValueError(f"a glow of radius {R_END} around {centre} leaves the canvas")
    fade = smooth_end(r, R_FADE, R_END)
    out = np.empty_like(sun)
    for i, (frame, (left, top, right, bottom)) in enumerate(zip(sun, boxes)):
        inside = (xs >= left) & (xs < right) & (ys >= top) & (ys < bottom)
        ring = inside & (r >= FIT[0]) & (r < FIT[1]) & (frame[..., 3] > 0)
        slope, level = np.polyfit(r[ring], np.log(frame[..., 3][ring]), 1)
        tail = np.exp(level + slope * r)
        band = inside & (r >= GLOW_COLOUR[0]) & (r < GLOW_COLOUR[1])
        weights = frame[..., 3][band]
        colour = (frame[..., :3][band] * weights[:, None]).sum(0) / weights.sum()
        out[i, ..., :3] = np.where(inside[..., None], frame[..., :3], colour)
        out[i, ..., 3] = np.where(inside, frame[..., 3], tail) * fade
    return out, centre


def seamless(frames, crossfade):
    """A loop of len(frames) - crossfade frames whose first frames fade over from the clip's last
    ones into its first, so that its end runs into its start (premultiplied frames)."""
    period = len(frames) - crossfade
    loop = frames[:period].copy()
    for p in range(crossfade):
        t = (p + 1) / (crossfade + 1)
        loop[p] = (1 - t) * frames[p + period] + t * frames[p]
    return loop


def at(loop, phase):
    """The loop's picture at a time between its frames (in frames), blended from the two nearest."""
    first = int(np.floor(phase)) % len(loop)
    share = phase - np.floor(phase)
    return (1 - share) * loop[first] + share * loop[(first + 1) % len(loop)]


def box_sum(values, radius):
    """The sum of ``values`` (h, w, ...) over a square of side 2 radius + 1 around every pixel."""
    padded = np.pad(values, [(radius + 1, radius)] * 2 + [(0, 0)] * (values.ndim - 2))
    table = padded.cumsum(0).cumsum(1)
    side = 2 * radius + 1
    return table[side:, side:] - table[:-side, side:] - table[side:, :-side] + table[:-side, :-side]


def bleed(rgba):
    """Transparent pixels given the colour of the visible ones near them (straight RGBA uint8)."""
    seen = rgba[..., 3] > 0
    colour = rgba[..., :3].astype(np.float64) * seen[..., None]
    known = seen.astype(np.float64)
    radius = 1
    while not seen.all():
        weights = box_sum(known, radius)
        new = ~seen & (weights > 0)
        colour[new] = box_sum(colour, radius)[new] / weights[new][:, None]
        seen = seen | new
        known = seen.astype(np.float64)
        colour *= known[..., None]
        radius *= 2
    out = rgba.copy()
    out[..., :3] = np.rint(colour)
    return out


# ---------------------------------------------------------------- the atlas
def pack(count, width, height):
    """Columns, cell size and atlas size for ``count`` frames of width x height: every frame in
    cells of whole 4 x 4 blocks with at least a pixel of space around it, the atlas as small as
    can be with no side over MAX_SIDE."""
    cell = ((width + 2 + 3) // 4 * 4, (height + 2 + 3) // 4 * 4)
    best = None
    for columns in range(1, count + 1):
        rows = -(-count // columns)
        size = (columns * cell[0], rows * cell[1])
        if max(size) > MAX_SIDE:
            continue
        key = (size[0] * size[1], max(size))
        if best is None or key < best[0]:
            best = (key, columns, size)
    if best is None:
        raise ValueError(f"{count} frames of {width} x {height} do not fit {MAX_SIDE} x {MAX_SIDE}")
    return best[1], cell, best[2]


def atlas_text(entries, size):
    """The frame list in the layout of the game's (TexturePacker's) atlas files, CRLF."""
    parts = []
    for e in entries:
        parts.append("{\r\n"
                     f'\t"filename": "{e["name"]}",\r\n'
                     f'\t"frame": {{"x":{e["x"]},"y":{e["y"]},"w":{e["w"]},"h":{e["h"]}}},\r\n'
                     '\t"rotated": false,\r\n'
                     '\t"trimmed": true,\r\n'
                     f'\t"spriteSourceSize": {{"x":{e["left"]},"y":{e["top"]},"w":{e["w"]},"h":{e["h"]}}},\r\n'
                     f'\t"sourceSize": {{"w":{e["canvas"][0]},"h":{e["canvas"][1]}}},\r\n'
                     f'\t"pivot": {{"x":{e["pivot"][0]:.6g},"y":{e["pivot"][1]:.6g}}}\r\n'
                     "}")
    meta = ("\"meta\": {\r\n"
            "\t\"app\": \"new_mandala scripts/relic_sun_mod.py\",\r\n"
            "\t\"version\": \"1.0\",\r\n"
            f"\t\"image\": \"{ATLAS}.dds\",\r\n"
            "\t\"format\": \"RGBA8888\",\r\n"
            f"\t\"size\": {{\"w\":{size[0]},\"h\":{size[1]}}},\r\n"
            "\t\"scale\": \"1\"\r\n"
            "}\r\n")
    return "{\"frames\": [\r\n\r\n" + ",\r\n".join(parts) + "],\r\n" + meta + "}\r\n"


def particle_text(settings):
    """A particle's settings the way the game writes its own: a setting a line, tabs, CRLF."""
    lines = [f"\t{json.dumps(key)}: {json.dumps(value)}" for key, value in settings.items()]
    return "{\r\n" + ",\r\n".join(lines) + "\r\n}\r\n"


def write_mod(mod, frames, anchor, fps):
    """The mod's folder: info.json, the particle's settings, the atlas and its frame list.
    ``frames``: straight RGBA uint8 on the canvas. Returns the folder and the trimmed box."""
    target = OUTPUT / mod["name"]
    if target.exists():
        shutil.rmtree(target)
    (target / ATLASES).mkdir(parents=True)
    seen = frames[..., 3].max(0) > 0
    rows, cols = np.nonzero(seen.any(1))[0], np.nonzero(seen.any(0))[0]
    left, top, right, bottom = int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1
    width, height = right - left, bottom - top
    columns, cell, size = pack(len(frames), width, height)
    picture = np.zeros((size[1], size[0], 4), np.uint8)
    canvas = (frames.shape[2], frames.shape[1])
    pivot = (anchor[0] / canvas[0], anchor[1] / canvas[1])
    entries = []
    for i, frame in enumerate(frames):
        x = i % columns * cell[0] + (cell[0] - width) // 2
        y = i // columns * cell[1] + (cell[1] - height) // 2
        picture[y:y + height, x:x + width] = bleed(frame[top:bottom, left:right])
        entries.append(dict(name=f"{i + 1:04d}.png", x=x, y=y, w=width, h=height, left=left, top=top,
                            canvas=canvas, pivot=pivot))
    (target / ATLASES / f"{ATLAS}.dds").write_bytes(dds.dxt5_file(picture))
    (target / ATLASES / f"{ATLAS}.json").write_bytes(atlas_text(entries, size).encode("utf-8"))
    settings = dict(RELIC_GLOW, ImageCount=len(frames), Duration=round(len(frames) / fps, 6))
    (target / PARTICLES / "relic_glow.json").write_bytes(particle_text(settings).encode("utf-8"))
    info = {"Author": "Unpublished", "CacheStatus": 0, "Description": mod["description"], "Title": mod["name"]}
    modinfo.write(target / "info.json", info, compact=True)
    return target, (left, top, right, bottom)


# ---------------------------------------------------------------- checks and previews
def steps(frames):
    """Root-mean-square change from each frame to the next (premultiplied, last to first included)."""
    p = premultiplied(frames.astype(np.float32))
    return np.array([np.sqrt(((p[(i + 1) % len(p)] - p[i]) ** 2).mean()) for i in range(len(p))])


def on(background, rgba):
    alpha = rgba[..., 3:4].astype(np.float32) / 255
    return np.clip(background * (1 - alpha) + rgba[..., :3] * alpha, 0, 255).astype(np.uint8)


def previews(versions, region):
    """compare.png: a frame of each version, 2x, on dark ground, in the fog of war and on grass;
    <version>.gif: each moving at the game's speed for one loop, in the fog and on grass (one GIF
    a version: their loops are of different lengths, and a GIF of them side by side would jump
    where it starts again)."""
    if PREVIEWS.exists():
        shutil.rmtree(PREVIEWS)
    PREVIEWS.mkdir(parents=True)
    left, top, right, bottom = region
    movie = Image.open(MOVIE)
    movie.seek(0)
    grass = np.asarray(movie.convert("RGB").crop(GRASS).resize((right - left, bottom - top)), np.float32)
    grounds = [np.full_like(grass, 25), grass * FOG, grass]
    rows = [np.concatenate([on(g, v[0][top:bottom, left:right]) for v in versions.values()], 1) for g in grounds]
    still = Image.fromarray(np.concatenate(rows, 0))
    still.resize((still.width * 2, still.height * 2), Image.NEAREST).save(PREVIEWS / "compare.png")
    for name, frames in versions.items():
        pictures = [Image.fromarray(np.concatenate([on(g, f[top:bottom, left:right]) for g in grounds[1:]], 0))
                    for f in frames]
        durations = [40 if k % 3 == 2 else 30 for k in range(len(pictures))]      # 30 frames a second
        pictures[0].save(PREVIEWS / f"{name.replace(' ', '_')}.gif", save_all=True,
                         append_images=pictures[1:], duration=durations, loop=0, optimize=False)


def main():
    if sys.argv[1:] == ["collect"]:
        collect()
        return
    started = time.time()
    beam, beam_anchor, _ = atlas_frames(GAME / "textures" / "atlases", "relic_glow")
    sun_folder = OFFICIAL / PARTICLES / "textures" / "atlases"
    sun_full, sun_anchor, sun_boxes = atlas_frames(sun_folder, "relic_sun")
    fps = frames_per_second(OFFICIAL / PARTICLES / "relic_glow.json")
    if abs(fps - frames_per_second(GAME / "relic_glow.json")) > 1e-6:
        raise ValueError("the sun and the beam run at different frame rates")
    # the sun on the beam's canvas, its anchor on the beam's
    dx, dy = (int(round(b - s)) for b, s in zip(beam_anchor, sun_anchor))
    h, w = beam.shape[1:3]
    sun = sun_full[:, -dy:-dy + h, -dx:-dx + w]
    if sun.shape[1:3] != (h, w) or (sun_full[..., 3] > 0).sum() != (sun[..., 3] > 0).sum():
        raise ValueError("the sun does not fit the beam's canvas")
    boxes = [(l + dx, t + dy, r + dx, b + dy) for l, t, r, b in sun_boxes]
    sun, centre = round_glow(sun, boxes)
    beam[..., 3] = np.minimum(beam[..., 3] * BEAM_ALPHA, 255)
    sun_loop = seamless(premultiplied(sun), SUN_CROSSFADE)
    beam_loop = seamless(premultiplied(beam), BEAM_CROSSFADE)
    length = len(sun_loop)
    print(f"sun {len(sun_full)} frames, loop {length}; beam {len(beam)} frames, loop {len(beam_loop)}; "
          f"{fps:g} frames a second; sun centre {centre[0]:.1f}, {centre[1]:.1f}; sun moved by {dx}, {dy}")

    v2, _, _ = atlas_frames(V2 / ATLASES, ATLAS)
    versions = {"v2": np.rint(v2).astype(np.uint8)}
    region = None
    for mod in MODS:
        rate = mod["beam_rounds"] * len(beam_loop) / length
        frames = np.stack([over(sun_loop[k], at(beam_loop, k * rate)) for k in range(length)])
        frames = np.rint(np.clip(straight(frames), 0, 255)).astype(np.uint8)
        target, box = write_mod(mod, frames, beam_anchor, fps)
        region = box if region is None else tuple(f(a, b) for f, a, b in zip((min, min, max, max), region, box))
        # read the atlas back as the game would and compare with the frames it was made from
        back, anchor, _ = atlas_frames(target / ATLASES, ATLAS)
        error = premultiplied(back) - premultiplied(frames.astype(np.float32))
        visible = frames[..., 3] > 0
        rms = np.sqrt((error[visible] ** 2).mean(0))
        size = sum(f.stat().st_size for f in target.rglob("*") if f.is_file())
        s = steps(frames)
        print(f"{mod['name']}: {length} frames, {length / fps:g} s, beam {rate:.3f} of its frames a frame "
              f"({rate * fps / frames_per_second(GAME / 'relic_glow.json') * len(beam) / len(beam_loop):.2f} x the game's speed); "
              f"box {box}; atlas {dds.info((target / ATLASES / f'{ATLAS}.dds').read_bytes())[:2]}, "
              f"{size / 1e6:.1f} MB; anchor {anchor}; DXT5 error (premultiplied rms) {rms.round(2)}; "
              f"steps mean {s[:-1].mean():.2f} max {s[:-1].max():.2f}, last to first {s[-1]:.2f}")
        versions[mod["name"].replace("[sempire] relic glow sun light ", "")] = back.astype(np.uint8)
    s = steps(versions["v2"])
    print(f"v2: steps mean {s[:-1].mean():.2f} max {s[:-1].max():.2f}, last to first {s[-1]:.2f}")
    previews(versions, (region[0] - 8, max(region[1] - 8, 0), region[2] + 8, min(region[3] + 8, h)))
    print(f"previews in {PREVIEWS}; {time.time() - started:.0f} s")


if __name__ == "__main__":
    main()
