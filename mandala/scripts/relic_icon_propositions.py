r"""Propositions for a prettier relic icon: the relic glow mod's sun, shining as it does there.

The relic glow mod (``[sempire] relic glow sun light``) draws over every relic
a golden sun in a soft glow, with a beam of light falling from it: 156 frames,
5.2 seconds a loop, in which the sun's wavy rays shimmer and the sun turns by
two of its 16 rays - two nearly alike halves. The sun above monks who carry a relic
(``unit_icons.SUN``) is that same sun - the mod's frame 0001 - with its glow
taken away, which made it pale, and a thick rim in the player's colour.

A sprite has no half see-through pixels, so a glow is drawn as a scatter of
solid pixels, the denser the brighter the glow (an ordered dither). At the
usual zoom the game draws x2 sprites at half their size, and there the scatter
blends into a glow; zoomed in all the way it shows as a fine pattern. The glow
and the beam are drawn behind the unit - only where its frame is empty - the
sun itself over it.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\relic_icon_propositions.py          all of them
    .venv\Scripts\python.exe scripts\relic_icon_propositions.py 2 4      only these

For every proposition this is written to OUTPUT/<number>_<name>/:

    icon.png  or  icon/01.png ...    the icon as it is drawn (pure blue: the
                                     player's colour), one picture a frame
                                     if it moves; icon_idle and icon_walk if
                                     the standing and walking files differ
    <unit's files>.sld               the test files for the game: UNITS with
                                     this icon in place of the sun
    <unit's files>/, org/            their SLX projects, as unit_icons.py writes them
    preview.png                      eight directions on grass from the SLD, at
                                     the game's usual zoom (half size) and at full size
    preview_idle.gif, preview_walk.gif   (moving icons) one direction, all its
                                     frames, as fast as the game plays them

and OUTPUT/propositions.png puts all the propositions there are side by side
with the sun of today.
"""
import math
import json
import sys
import time
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw

from mandala import run, sld
from mandala.frame import MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW, Frame

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animal_previews  # noqa: E402 - a frame on grass, as the game shows it to the blue player
import relic_goldwork  # noqa: E402 - artwork for the miniature reliquary and garnet sun

PROJECT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- settings
MOD = PROJECT.parent / "input_data" / "7_effects" / "particle_mods" / "old_mods" / "[sempire] relic glow sun light"
OFFICIAL = PROJECT.parent / "dds" / "dds-original-mods" / "94225_[SunFestival] Relic Sun Marker"
OFFICIAL_CUT = (100, 72)    # where the relic glow mod's frames lie in the official mod's (2026-12-02)
UNITS = PROJECT.parent / "input_data" / "4_units_animals" / "priests" / "carry_2022"         # the test files get the icons
OUTPUT = PROJECT.parent / "output" / "4_units_animals" / "priests" / "relic_icons"
TODAY = PROJECT.parent / "output" / "4_units_animals" / "priests" / "carry_2022"             # the same files with today's sun

CENTRE = 190            # the sun's middle this many pixels above the anchor: where today's sun's is
SCALE = 1.1             # the mod's sun drawn this much larger: its rays 81 pixels across, its glow 161
PER_DIRECTION = 60      # frames a direction in UNITS: a moving icon goes round once in them
FRAME_TIME = {"idle": 0.05, "walk": 0.0142}     # seconds a frame of UNITS in the game (its data,
                        # mandala.genie.graphics, 2026-12): a round lasts 3 s standing, 0.85 s walking
TURN = 22.5             # 4 shining: degrees the sun turns in one round - one of its 16 rays
BREATH = 0.35           # 4 shining: the glow grows and fades by this much of itself in one round
GLOW_GOLD = (210, 148, 33)      # the mod's glow, away from the sun
GLOW_PLAYER = (60, 60, 255)     # 3: the glow in the player's colour, a shade lighter than pure blue
RIM = 3                 # pixels of player's colour around the sun, on every proposition: it shows
                        # whose monk carries the relic, as the rim of today's icon does
TALL = 1.228            # 14, 15: the game draws the mod's sun over a relic this much taller than wide:
                        # its ray tips lie on an ellipse of 108 x 132 px in the user's movie
                        # (input_data/4_units_animals/priests/carry_2022/AoE2DE_s_yL8Tb12RUt.gif, 2026-12-02); 1-13 are round
LIFT = 9                # 14, 15: pixels the taller sun is moved up, so that its lowest point stays where
                        # 13's is, at the tip of the monk's crook
RAYS = 205              # 15: beyond the sun's round middle only the rays, this bright, are solid; the
                        # darker gaps between them show the glow, as the game shows them
HALO = (255, 204, 112)  # 15: the glow's pixels, light gold: the game lays the mod's glow on the ground as
HALO_SHARE = 0.8        # light, which brightens it; this much as many of them as of the mod's glow,
HALO_ENDS = (42, 62)    # fading out between these distances (the mod's: GLOW_ENDS), as in the movie
PNG = True
WORKERS = None
# -------------------------------------------------------------------------

SUN_MIDDLE = (200.0, 92.0)      # in the mod's 400 x 400 frames (pixel edges, not middles)
SUN_RADIUS = 40                 # in the mod's frames: the rays end at 37; beyond 40 lies the beam
BRIGHT = 182                    # the sun's rays and middle are this bright (0-255); the orange
                                # between and around them, darker, is its glow
TRIMMED = (122, 14, 278, 249)   # the part of a mod frame its atlas keeps (left, top, right, bottom)
GLOW_ENDS = (66, 78)            # the glow fades out between these distances from the sun's middle
BEAM = 36                       # 5: the beam of light: this far left and right of the sun's middle
HALF = 78                       # 6: the mod's frames in which its sun turns by one ray: half its loop
CORE = 26                       # 15: the sun's round middle reaches this far, in the mod's frames
GIF_SHORTEST = 0.02             # seconds: browsers slow down GIF frames shorter than this
HALF_SOLID = 128
CANVAS = (240, 440)             # an icon is built on this, the sun's middle at (120, 200), then cut
BAYER = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26],
                  [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
                  [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
                  [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]])
THRESHOLD = (BAYER + 0.5) / 64  # a glow pixel is drawn where its strength is over this


@lru_cache(maxsize=1)
def mod_frames():
    """The mod's 156 frames, 400 x 400, see-through around the sun: cut out of its atlas."""
    return atlas_frames(MOD, "relic_sunlight")


@lru_cache(maxsize=1)
def official_frames():
    """The official mod's 156 frames: the same sun without the beam of light, which the user
    laid over it to make the relic glow mod. Its frames are 600 x 600; the relic glow mod's are
    those cut at OFFICIAL_CUT to 400 x 400, not made smaller, so cut so they lie as those do."""
    x, y = OFFICIAL_CUT
    return [frame.crop((x, y, x + 400, y + 400)) for frame in atlas_frames(OFFICIAL, "relic_sun")]


def atlas_frames(mod, name):
    """The frames of a particle mod's atlas ``name`` (.dds, with its .json), each as large as
    its whole frame, see-through where the atlas keeps nothing of it."""
    atlases = mod / "resources" / "_common" / "particles" / "textures" / "atlases"
    listing = json.loads((atlases / f"{name}.json").read_text())
    with Image.open(atlases / f"{name}.dds") as opened:
        atlas = opened.convert("RGBA")
    frames = []
    for entry in listing["frames"]:
        x, y, w, h = (entry["frame"][key] for key in "xywh")
        if entry["rotated"]:        # stored turned a quarter clockwise
            piece = atlas.crop((x, y, x + h, y + w)).rotate(90, expand=True)
        else:
            piece = atlas.crop((x, y, x + w, y + h))
        whole = Image.new("RGBA", (entry["sourceSize"]["w"], entry["sourceSize"]["h"]))
        whole.paste(piece, (entry["spriteSourceSize"]["x"], entry["spriteSourceSize"]["y"]))
        frames.append(whole)
    return frames


def placed(picture, turn=0.0, tall=1.0):
    """A mod frame on the CANVAS, SCALE times as large and ``tall`` times as tall again, turned
    ``turn`` degrees: (rgb, opacity 0-1)."""
    width, height = CANVAS
    mx, my = width / 2, 200
    angle = math.radians(turn)
    cos, sin = math.cos(angle) / SCALE, math.sin(angle) / SCALE
    sx, sy = SUN_MIDDLE
    # for every pixel of the canvas, where in the mod frame it comes from: the extra height
    # taken back first, then the turn and the size
    coefficients = (cos, sin / tall, sx - cos * mx - sin * my / tall,
                    -sin, cos / tall, sy + sin * mx - cos * my / tall)
    turned = picture.convert("RGBa").transform(CANVAS, Image.AFFINE, coefficients, Image.BICUBIC)
    pixels = np.asarray(turned.convert("RGBA")).astype(np.float32)
    return pixels[..., :3], pixels[..., 3] / 255


def mixed(*parts):
    """Placed pictures laid over each other, each ``(rgb, opacity, share)`` with its share of
    the result (the shares adding up to 1), as light mixes: (rgb, opacity)."""
    opacity = sum(share * alpha for _, alpha, share in parts)
    light = sum(share * rgb * alpha[..., np.newaxis] for rgb, alpha, share in parts)
    return light / np.maximum(opacity, 1e-6)[..., np.newaxis], opacity


def at(position, tall=1.0):
    """The mod's animation, placed, at a ``position`` counted in its frames, which may fall
    between two of them: then those two mixed, the nearer the more."""
    frames = mod_frames()
    first = math.floor(position)
    part = position - first
    here = placed(frames[first % len(frames)], tall=tall)
    if part == 0:
        return here
    return mixed((*here, 1 - part), (*placed(frames[(first + 1) % len(frames)], tall=tall), part))


def smoothed(frames, position, smooth):
    """The animation ``frames`` at a ``position`` counted in its frames, which may fall between
    two of them, averaged over ``smooth`` frames each way, the nearer the more: its shimmer
    calmed, so that its rays change less from picture to picture (the user, 2026-12-02: "is it
    possible to make the icon less wobbly, especially for idle?"). A PIL picture, as a frame."""
    first = math.floor(position)
    part = position - first
    light, total = 0.0, 0.0
    for k in range(-smooth, smooth + 2):
        weight = 1 - abs(k - part) / (smooth + 1)
        if weight > 0:
            light = light + np.asarray(frames[(first + k) % len(frames)].convert("RGBa"), np.float32) * weight
            total += weight
    return Image.fromarray(np.clip(light / total + 0.5, 0, 255).astype(np.uint8), "RGBa").convert("RGBA")


def offsets(tall=1.0):
    """Every canvas pixel's place from the sun's middle, in pixels of the mod's frames placed
    ``tall`` times as tall: (dx, dy)."""
    rows, columns = np.mgrid[:CANVAS[1], :CANVAS[0]]
    return (columns + 0.5 - CANVAS[0] / 2) / SCALE, (rows + 0.5 - 200) / (SCALE * tall)


def distance(tall=1.0):
    """Every canvas pixel's distance from the sun's middle, in pixels of the mod's frames."""
    return np.hypot(*offsets(tall))


def fading(tall=1.0, ends=GLOW_ENDS):
    """0-1: 1 near the sun, falling to 0 between the two distances ``ends``."""
    near, far = ends
    return np.clip((far - distance(tall)) / (far - near), 0, 1)


def glow(opacity, strength=1.0):
    """The mod's glow around its sun, round (0-1): as strong as in a placed mod frame near
    the sun, between its rays, and further out as it is on average there (measured on
    frame 0001), so that neither the beam nor the edge of the atlas piece shows."""
    r = distance()
    average = 134 / 255 * np.exp(-(r - 42) / 20)
    shines = np.where(r < 44, opacity, average) * strength
    return np.clip(shines * fading(), 0, 1)


def glow_and_beam(opacity, tall=1.0, ends=GLOW_ENDS, beam=True):
    """The mod's glow as it is in a placed frame, with its beam of light: faded out round the
    sun between the distances ``ends``, except below it, where the beam falls (not with
    ``beam=False``), and at the edge of the atlas piece."""
    dx, dy = offsets(tall)
    beam = np.clip((BEAM - np.abs(dx)) / 8, 0, 1) * np.clip(dy / 20, 0, 1) * beam
    x, y = dx + SUN_MIDDLE[0], dy + SUN_MIDDLE[1]
    left, top, right, bottom = TRIMMED
    edge = np.clip(np.minimum.reduce([x - left, right - x, y - top, bottom - y]) / 12, 0, 1)
    return opacity * np.maximum(fading(tall, ends), beam) * edge


def dithered(strength):
    """Which pixels of a glow of this strength (0-1) are drawn."""
    rows, columns = np.mgrid[:CANVAS[1], :CANVAS[0]]
    return strength > THRESHOLD[rows % 8, columns % 8]


def widened(solid, by):
    """``solid`` and every pixel within ``by`` pixels of it."""
    out = solid.copy()
    for dy in range(-by, by + 1):
        for dx in range(-by, by + 1):
            if dx * dx + dy * dy <= by * by + by:
                out |= np.roll(np.roll(solid, dy, axis=0), dx, axis=1)
    return out


@dataclass(frozen=True, eq=False)
class Picture:
    """One picture of an icon on the CANVAS: what is drawn over the unit, and what behind it."""
    colour: np.ndarray              # (h, w, 3) uint8
    front: np.ndarray               # (h, w) bool - drawn over the unit
    back: np.ndarray                # (h, w) bool - drawn only where the frame is empty
    player: np.ndarray              # (h, w) bool - in the player's colour


def picture(rgb, opacity, around=None, around_colour=None, rim=0, tall=1.0, rays=None,
            solid=HALF_SOLID / 255, round_rim=0):
    """An icon picture: the sun of a placed mod frame, and a glow ``around`` it (0-1) behind,
    in the mod's own colours or in ``around_colour``. With ``rays``, beyond the sun's round
    middle (CORE) only what is this bright belongs to the sun: its rays, not the gaps. Only
    what is at least ``solid`` opaque belongs to the sun; with 0.9 the top of the beam of light,
    less opaque, no longer does (it bulges out under the sun otherwise). The player's colour:
    ``rim`` pixels around the sun's outline, or with ``round_rim`` all of a circle of that many
    pixels about the sun's middle that the sun leaves, its gaps between the rays too."""
    brightness = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    sun = (opacity >= solid) & (brightness >= BRIGHT) & (distance(tall) <= SUN_RADIUS)
    if rays is not None:
        sun &= (distance(tall) <= CORE) | (brightness >= rays)
    colour = np.where(sun[..., np.newaxis], rgb, 0)
    rgb = np.where((opacity < 0.02)[..., np.newaxis], GLOW_GOLD, rgb)   # beyond the mod's picture
    player = np.zeros_like(sun)
    front = sun
    if rim:
        ring = widened(sun, rim) & ~sun
        colour[ring] = (0, 0, 255)
        player |= ring
        front = sun | ring
    if round_rim:
        rows, columns = np.mgrid[:CANVAS[1], :CANVAS[0]]
        ring = (np.hypot(columns + 0.5 - CANVAS[0] / 2, rows + 0.5 - 200) <= round_rim) & ~sun
        colour[ring] = (0, 0, 255)
        player |= ring
        front = front | ring
    back = np.zeros_like(sun)
    if around is not None:
        back = dithered(around) & ~front
        if around_colour is None:   # the glow's own colours
            colour[back] = rgb[back]
        elif around_colour == GLOW_GOLD:    # its own colours between the rays, the
            between = back & (distance(tall) < 40)      # average further out: no beam
            colour[back] = GLOW_GOLD
            colour[between] = rgb[between]
        else:
            colour[back] = around_colour
            if around_colour[2] - max(around_colour[:2]) >= 128:
                player |= back
    return Picture(np.clip(colour, 0, 255).astype(np.uint8), front, back, player)


def cut(pictures):
    """The pictures cut to what any of them draws; (pictures, the sun's middle in them)."""
    drawn = np.zeros(pictures[0].front.shape, bool)
    for one in pictures:
        drawn |= one.front | one.back
    rows, columns = np.nonzero(drawn)
    top, bottom, left, right = rows.min(), rows.max() + 1, columns.min(), columns.max() + 1
    part = (slice(top, bottom), slice(left, right))
    out = tuple(Picture(*(np.ascontiguousarray(getattr(one, name)[part])
                          for name in ("colour", "front", "back", "player"))) for one in pictures)
    return out, (int(CANVAS[0] // 2 - left), int(200 - top))


# ------------------------------------------------------------ the propositions
def gold():
    """1 - the mod's sun in its own colours, with a thin rim in the player's colour (as all of them)."""
    return [picture(*placed(mod_frames()[0]), rim=RIM)]


def gold_glow():
    """2 - the mod's sun in its glow."""
    rgb, opacity = placed(mod_frames()[0])
    return [picture(rgb, opacity, glow(opacity), GLOW_GOLD, rim=RIM)]


def player_glow():
    """3 - the mod's sun in a glow of the player's colour."""
    rgb, opacity = placed(mod_frames()[0])
    return [picture(rgb, opacity, glow(opacity, 1.3), GLOW_PLAYER, rim=RIM)]


def shining():
    """4 - as 2, moving: the sun turns by one ray and its glow breathes, once a round."""
    pictures = []
    for step in range(PER_DIRECTION):
        phase = step / PER_DIRECTION
        rgb, opacity = placed(mod_frames()[0], TURN * phase)
        strength = 1 + BREATH * math.sin(2 * math.pi * phase)
        pictures.append(picture(rgb, opacity, glow(opacity, strength), GLOW_GOLD, rim=RIM))
    return pictures


def sunbeam():
    """5 - the mod's own animation: its sun shimmering, its glow and beam of light behind the unit."""
    frames = mod_frames()
    pictures = []
    for step in range(PER_DIRECTION):
        rgb, opacity = placed(frames[step * len(frames) // PER_DIRECTION])
        pictures.append(picture(rgb, opacity, glow_and_beam(opacity), rim=RIM))
    return pictures


def sunbeam_slow():
    """6 - as 5 at half its speed: a round shows half the mod's loop, in which the sun turns by
    one ray. The two halves are nearly alike, so the half that follows is mixed in more and
    more as the round goes on: it ends where it starts, without a jump. The round shows the
    mod's second half fading into its first, so the mod's own small jump from its last frame
    back to its first comes as the second half has all but faded out."""
    pictures = []
    for step in range(PER_DIRECTION):
        share = step / PER_DIRECTION
        position = share * HALF
        rgb, opacity = mixed((*at(HALF + position), 1 - share), (*at(position), share))
        pictures.append(picture(rgb, opacity, glow_and_beam(opacity), rim=RIM))
    return pictures


def sunbeam_slow_walking_still():
    """7 - as 6 standing; walking, which the game plays 3.5 times as fast, still: 6's first
    picture, where its standing round starts."""
    standing = sunbeam_slow()
    return {"idle": standing, "walk": standing[:1]}


def sunbeam_slow_walking_slow():
    """13 - as 6 standing; walking, the sun turns as fast as it does standing, not 3.5 times
    as fast. The game plays a walking round in 0.85 s and starts it again, so a round has to
    end where it starts: it can't turn the sun a whole ray, as a standing round does, and
    showing pictures twice would only make the jump back larger. So a walking round shows the
    mod's animation on from where 6's standing round starts, as far as standing shows it in
    0.85 s, and mixes in more and more the same stretch just before it, which ends where the
    round started. Each of the two turns on all the time; midway through the round they are
    mixed half and half, a quarter of a ray apart, and the rays look a little softer."""
    standing = sunbeam_slow()
    span = HALF * FRAME_TIME["walk"] / FRAME_TIME["idle"]   # the mod's frames a walking round shows
    walking = []
    for step in range(PER_DIRECTION):
        share = step / PER_DIRECTION
        position = HALF + share * span
        rgb, opacity = mixed((*at(position), 1 - share), (*at(position - span), share))
        walking.append(picture(rgb, opacity, glow_and_beam(opacity), rim=RIM))
    return {"idle": standing, "walk": walking}


def slow_rounds(make, tall):
    """13's two rounds - standing, half the mod's loop; walking, as much of it as standing shows
    in a walking round - from the mod's animation placed ``tall`` times as tall, each picture
    made by ``make(rgb, opacity)``: {kind of FRAME_TIME: pictures}."""
    rounds = {}
    for kind, seconds in FRAME_TIME.items():
        span = HALF * seconds / FRAME_TIME["idle"]
        pictures = []
        for step in range(PER_DIRECTION):
            share = step / PER_DIRECTION
            position = HALF + share * span
            rgb, opacity = mixed((*at(position, tall), 1 - share), (*at(position - span, tall), share))
            pictures.append(make(rgb, opacity))
        rounds[kind] = pictures
    return rounds


def fast_round(make, tall):
    """A round at 5's speed - the sun turns two rays, 2.6 of the mod's frames a picture, standing
    and walking alike - but without the jump where the mod's loop starts again, which 5 has:
    6's round, which turns one ray without a jump, twice. From the mod's animation placed
    ``tall`` times as tall, each picture made by ``make(rgb, opacity)``."""
    steps = PER_DIRECTION // 2
    half = []
    for step in range(steps):
        share = step / steps
        position = share * HALF
        rgb, opacity = mixed((*at(HALF + position, tall), 1 - share), (*at(position, tall), share))
        half.append(make(rgb, opacity))
    return half + half


def lifted(one, by=LIFT):
    """A picture moved up ``by`` pixels on the canvas."""
    def up(layer):
        out = np.zeros_like(layer)
        out[:-by] = layer[by:]
        return out
    return Picture(*(up(getattr(one, name)) for name in ("colour", "front", "back", "player")))


def tall_picture(rgb, opacity):
    """14, 16: a picture as 13's, but as tall as the game draws the mod's sun over a relic: TALL
    times its width, moved up by LIFT so that it reaches no lower than 13's."""
    return lifted(picture(rgb, opacity, glow_and_beam(opacity, TALL), rim=RIM, tall=TALL))


def game_picture(rgb, opacity):
    """15, 17: as ``tall_picture``, and the rest as the game shows the mod's sun over a relic too:
    its rays apart, with the glow between them (RAYS), and the glow around it lighter and nearer
    the sun (HALO): the game lays the glow on the ground as light, so that it brightens the
    ground, where the mod's own orange pixels darken it."""
    return lifted(picture(rgb, opacity, HALO_SHARE * glow_and_beam(opacity, TALL, HALO_ENDS), HALO,
                          rim=RIM, tall=TALL, rays=RAYS))


def sunbeam_tall():
    """14 - as 13, as tall as the game draws the mod's sun over a relic (``tall_picture``)."""
    return slow_rounds(tall_picture, TALL)


def sunbeam_as_in_game():
    """15 - as 13, the sun as the game shows it over a relic (``game_picture``)."""
    return slow_rounds(game_picture, TALL)


def sunbeam_5_tall():
    """16 - 14's sun at 5's speed, without 5's jump (``fast_round``; asked for 2026-12-02: "the
    option 5 have good speed both on walking and in standing")."""
    return fast_round(tall_picture, TALL)


def sunbeam_5_as_in_game():
    """17 - 15's sun at 5's speed, without 5's jump."""
    return fast_round(game_picture, TALL)


def enamel_frames(art, glint, steps=PER_DIRECTION):
    """Keep the engraved silhouette and player rim fixed while light crosses the face."""
    layer = Image.new("RGBA", CANVAS)
    layer.paste(art, (CANVAS[0] // 2 - art.width // 2, 200 - art.height // 2))
    data = np.asarray(layer)
    solid = data[..., 3] > 0
    front = widened(solid, RIM)
    rim = front & ~solid
    back = np.zeros_like(solid)
    base = data[..., :3].astype(np.float32)
    y, x = np.indices(front.shape)
    # Reflections follow a diagonal and leave the metal completely before the loop ends.
    across = x - CANVAS[0] // 2 + 0.38 * (y - 200)
    frames = []
    for step in range(steps):
        strength = glint(across, step / steps)
        colour = np.clip(base + (255 - base) * strength[..., None], 0, 255).astype(np.uint8)
        colour[rim] = (0, 0, 255)
        frames.append(Picture(colour, front, back, rim))
    return frames


def gold_reflection(across, phase):
    band = np.clip(1 - np.abs(across - (132 * phase - 66)) / 9, 0, 1)
    return 0.58 * band**2 * (3 - 2*band)


def pilgrim_shrine():
    standing = enamel_frames(relic_goldwork.shrine(), gold_reflection)
    return {"idle": standing, "walk": standing[:1]}


def garnet_sun():
    art = relic_goldwork.rose()
    def gem_light(across, phase):
        return (0.09 * math.sin(math.pi * phase)**2
                * np.exp(-((across + 4) / 7)**2))
    return {"idle": enamel_frames(art, gold_reflection), "walk": enamel_frames(art, gem_light)}


def relic_light(player_streams):
    """Keep the original gold sun and sample the shaft separately, behind the carrier."""
    dx, dy = offsets()
    r = np.hypot(dx, dy)
    # Spread the shaft below the sun so that its two original streaks show beside the crook.
    # Anchor it at the sun. Fade out the join inside the glow and soften the foot.
    spread = 1 + 0.72 * np.clip((dy - 28) / 58, 0, 1)
    rows, cols = np.indices(r.shape)
    source_x = np.rint(CANVAS[0] / 2 + (cols - CANVAS[0] / 2) / spread).astype(int)
    beam_rgb, beam_alpha = placed(mod_frames()[HALF])
    beam_rgb, beam_alpha = beam_rgb[rows, source_x], beam_alpha[rows, source_x]
    shaft = (np.clip((dy - 33) / 40, 0, 1)
             * np.clip((40 - np.abs(dx)/spread) / 12, 0, 1)
             * np.clip((154 - dy) / 16, 0, 1))
    # The source streaks are pale yellow. Exclude the amber circular halo from this layer.
    pale = np.clip((beam_rgb[..., 2] - 56) / 48, 0, 1)
    stream_strength = np.minimum(1, beam_alpha * 1.65) * shaft * pale
    streams = dithered(stream_strength)
    # Restrict the pale player tint to the dim flanks, leaving the hot centre gold.
    team = streams & (beam_alpha < 0.30) & (dy > 40) if player_streams else np.zeros_like(streams)
    pictures = []
    for step in range(PER_DIRECTION):
        phase = step / PER_DIRECTION
        rgb, alpha = mixed((*at(HALF + HALF*phase), 1-phase), (*at(HALF*phase), phase))
        sun = (alpha >= 0.90) & (rgb[..., 1] >= 180) & (r <= SUN_RADIUS)
        front = widened(sun, RIM)
        rim = front & ~sun
        halo = dithered(glow(alpha) * np.clip((72 - r) / 22, 0, 1) * 0.78)
        back = (halo | streams) & ~front
        colour = np.full(rgb.shape, GLOW_GOLD, dtype=np.uint8)
        colour[halo & (r < 42)] = rgb[halo & (r < 42)]
        colour[streams] = beam_rgb[streams]
        colour[team] = (110, 110, 255)
        colour[sun] = rgb[sun]
        colour[rim] = (0, 0, 255)
        pictures.append(Picture(colour, front, back, rim | (team & back)))
    return {"idle": pictures, "walk": pictures[:1]}


def relic_sunbeam():
    return relic_light(player_streams=False)


def relic_player_sunbeam():
    return relic_light(player_streams=True)


def wide_player_sunbeam():
    """Two tapered shafts flank the priest, leaving the original gold sun and core visible."""
    dx, dy = offsets()
    fall = np.clip((dy - 18) / 88, 0, 1)
    centre = 16 + 17 * fall
    width = 8 + 4 * fall
    # One long ray and one shorter reflection, like the two unequal streaks of the relic.
    emerge = np.clip((dy - 18) / 19, 0, 1)
    right = (np.exp(-((dx - centre) / width)**2)
             * np.clip((150 - dy) / 43, 0, 1))
    left = (0.86 * np.exp(-((dx + centre) / (width * 0.88))**2)
            * np.clip((119 - dy) / 45, 0, 1))
    intensity = emerge * (left + right)
    rays = dithered(intensity)
    # Player pixels encode their shade as lightness. Give each shaft a light core.
    light = np.rint(16 + 124 * intensity**2).astype(np.uint8)
    made = relic_sunbeam()
    pictures = []
    for base in made["idle"]:
        visible = rays & ~base.front
        colour = base.colour.copy()
        colour[visible, 0] = light[visible]
        colour[visible, 1] = light[visible]
        colour[visible, 2] = 255
        pictures.append(Picture(colour, base.front, base.back | visible, base.player | visible))
    return {"idle": pictures, "walk": pictures[:1]}


# a proposition makes the pictures of its icon - or {kind of FRAME_TIME: pictures} when the
# standing and the walking files get different ones
PROPOSITIONS = [(1, "gold", gold), (2, "gold-glow", gold_glow), (3, "player-glow", player_glow),
                (4, "shining", shining), (5, "sunbeam", sunbeam), (6, "sunbeam-slow", sunbeam_slow),
                (7, "sunbeam-slow-walking-still", sunbeam_slow_walking_still),
                (8, "pilgrim-shrine", pilgrim_shrine), (9, "garnet-sun", garnet_sun),
                (10, "relic-sunbeam", relic_sunbeam), (11, "relic-player-sunbeam", relic_player_sunbeam),
                (12, "wide-player-sunbeam", wide_player_sunbeam),
                (13, "sunbeam-slow-walking-slow", sunbeam_slow_walking_slow),
                (14, "sunbeam-tall", sunbeam_tall), (15, "sunbeam-as-in-game", sunbeam_as_in_game),
                (16, "sunbeam-5-tall", sunbeam_5_tall),
                (17, "sunbeam-5-as-in-game", sunbeam_5_as_in_game)]


# ------------------------------------------------------------ drawing it on the frames
class SunIcon:
    """Frame operation: an icon of one or more pictures, its sun CENTRE pixels above the anchor.

    A moving icon goes through its pictures once in every PER_DIRECTION frames,
    so it starts over with each direction and the extra frame after the last.
    """
    numbered = True

    def __init__(self, pictures, middle, per_direction=PER_DIRECTION, centre=CENTRE):
        self.pictures, self.middle = pictures, middle
        self.per_direction, self.centre = per_direction, centre

    def __call__(self, frame: Frame, index: int) -> Frame:
        icon = self.pictures[(index % self.per_direction) * len(self.pictures) // self.per_direction]
        height, width = icon.front.shape
        mx, my = self.middle
        top = self.centre + my                          # the icon's top edge above the anchor
        frame = frame.with_room(left=mx, top=top, right=width - mx, bottom=height - top)
        x, y = frame.anchor
        where = (slice(y - top, y - top + height), slice(x - mx, x - mx + width))
        image, mask = frame.image.copy(), frame.mask.copy()
        empty = (np.all(mask[where] == MASK_EMPTY, axis=2)
                 | np.all(mask[where] == MASK_SHADOW, axis=2))
        drawn = icon.front | (icon.back & empty)
        image[where][drawn] = icon.colour[drawn]
        mask[where][drawn] = MASK_NORMAL
        mask[where][drawn & icon.player] = MASK_PLAYER
        return frame.drawn(image, mask)


def save_icon(pictures, folder, name="icon"):
    """The icon's pictures as PNG files, see-through where nothing is drawn: ``name``.png, or
    ``name``/01.png ... if there are more."""
    def rgba(one):
        alpha = np.where(one.front | one.back, 255, 0).astype(np.uint8)
        return Image.fromarray(np.dstack([one.colour, alpha]))
    if len(pictures) == 1:
        rgba(pictures[0]).save(folder / f"{name}.png")
        return
    (folder / name).mkdir(exist_ok=True)
    for number, one in enumerate(pictures, 1):
        rgba(one).save(folder / name / f"{number:02d}.png")


# ------------------------------------------------------------ previews
GRASS = animal_previews.GRASS


def on_grass(frames, size=None):
    """Frames side by side on grass, anchors on one line; (picture, the size used)."""
    if size is None:
        up = max(f.anchor_y for f in frames) + 8
        down = max(f.height - f.anchor_y for f in frames) + 8
        side = max(max(f.anchor_x, f.width - f.anchor_x) for f in frames) + 8
        size = (up, down, side)
    up, down, side = size
    cells = []
    for frame in frames:
        cell = np.broadcast_to(np.array(GRASS, np.uint8), (up + down, 2 * side, 3)).copy()
        top, left = up - frame.anchor_y, side - frame.anchor_x
        cell[top:top + frame.height, left:left + frame.width] = animal_previews.on_grass(frame)
        cells.append(cell)
    return Image.fromarray(np.concatenate(cells, axis=1)), size


def half(picture):
    """As the game shows an x2 sprite at its usual zoom: half the size, four pixels made one."""
    return picture.resize((picture.width // 2, picture.height // 2), Image.BOX)


def directions(path, every=2):
    """The first frame of every ``every``-th direction of an SLD file."""
    frames = sld.read_frames(path)
    each = len(frames) // 16
    return [frames[d * each] for d in range(0, 16, every)]


def moving_preview(sld_path, out_path, seconds):
    """One direction of an SLD, all its frames, as a GIF that plays ``seconds`` a frame as the
    game does: every second frame if they are too short for a GIF."""
    frames = sld.read_frames(sld_path)
    each = len(frames) // 16
    save_motion(frames[2 * each:3 * each], out_path, seconds)


def save_motion(one, out_path, seconds):
    """Render one complete direction at half and full size with game timing."""
    each = len(one)
    every = math.ceil(GIF_SHORTEST / seconds - 1e-9)
    _, size = on_grass(one)
    pictures = []
    for frame in one[::every]:
        big, _ = on_grass([frame], size)
        both = Image.new("RGB", (big.width + big.width // 2 + 8, big.height), GRASS)
        both.paste(half(big), (0, big.height // 2))
        both.paste(big, (big.width // 2 + 8, 0))
        pictures.append(both)
    # Round cumulative time so a 0.852 s walk takes 0.85 s instead of 0.90 s.
    ticks = [round(i * seconds * 100) for i in range(0, each, every)] + [round(each * seconds * 100)]
    pictures[0].save(out_path, save_all=True, append_images=pictures[1:],
                     duration=[10 * (b - a) for a, b in zip(ticks, ticks[1:])], loop=0)


def preview(folder, moving):
    files = sorted(folder.glob("*.sld"))
    full, _ = on_grass(directions(next(p for p in files if "walk" in p.name)))
    small = half(full)
    sheet = Image.new("RGB", (full.width, small.height + full.height), GRASS)
    sheet.paste(small, (0, 0))
    sheet.paste(full, (0, small.height))
    sheet.save(folder / "preview.png")
    if moving:
        for path in files:
            kind = next(kind for kind in FRAME_TIME if kind in path.name)
            moving_preview(path, folder / f"preview_{kind}.gif", FRAME_TIME[kind])


def overview():
    """All propositions made so far above each other, today's sun first, at the game's zoom
    and at full size."""
    unit = sorted(UNITS.glob("*walk*.sld"))[0].name
    rows = [("0 today", TODAY / unit)] + [(f"{number} {name}", OUTPUT / f"{number}_{name}" / unit)
                                          for number, name, _ in PROPOSITIONS]
    rows = [(label, path) for label, path in rows if path.exists()]
    sets = [directions(path, every=4) for _, path in rows]
    size = (max(f.anchor_y for s in sets for f in s) + 8,
            max(f.height - f.anchor_y for s in sets for f in s) + 8,
            max(max(f.anchor_x, f.width - f.anchor_x) for s in sets for f in s) + 8)
    lines = []
    for (label, _), frames in zip(rows, sets):
        full, _ = on_grass(frames, size)
        small = half(full)
        line = Image.new("RGB", (small.width + full.width + 16, full.height), GRASS)
        line.paste(small, (0, full.height - small.height - 8))
        line.paste(full, (small.width + 16, 0))
        ImageDraw.Draw(line).text((6, 6), label, fill=(255, 255, 255))
        lines.append(line)
    sheet = Image.new("RGB", (lines[0].width, sum(line.height for line in lines)), GRASS)
    y = 0
    for line in lines:
        sheet.paste(line, (0, y))
        y += line.height
    sheet.save(OUTPUT / "propositions.png")


def main(chosen=PROPOSITIONS):
    started = time.perf_counter()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for number, name, make in chosen:
        folder = OUTPUT / f"{number}_{name}"
        folder.mkdir(exist_ok=True)
        made = make()
        apart = isinstance(made, dict)          # the standing and the walking files differ
        kinds = made if apart else {kind: made for kind in FRAME_TIME}
        everything, middle = cut([one for kind in FRAME_TIME for one in kinds[kind]])
        for kind in FRAME_TIME:                 # cut together: all the same size
            kinds[kind], everything = everything[:len(kinds[kind])], everything[len(kinds[kind]):]
        height, width = kinds["idle"][0].front.shape
        for kind, pictures in kinds.items():
            if apart or kind == "idle":
                save_icon(pictures, folder, f"icon_{kind}" if apart else "icon")
                print(f"{number} {name}{f' ({kind})' if apart else ''}: "
                      f"{len(pictures)} picture(s) of {width} x {height}")
        for source in sorted(UNITS.glob("*.sld")):
            kind = next(kind for kind in FRAME_TIME if kind in source.name)
            each = sld.frame_count(source) // 16
            result = run(source, folder, [SunIcon(kinds[kind], middle, each)], to_sld=True, overwrite=True,
                         png=PNG, log=lambda line: None, workers=WORKERS)
            print(f"  -> {result.sld}")
        (folder / "preview.gif").unlink(missing_ok=True)       # the earlier single GIF
        preview(folder, moving=any(len(pictures) > 1 for pictures in kinds.values()))
    overview()
    print(f"done in {time.perf_counter() - started:.0f} s")


if __name__ == "__main__":
    numbers = {int(arg) for arg in sys.argv[1:]}
    main([p for p in PROPOSITIONS if not numbers or p[0] in numbers])
