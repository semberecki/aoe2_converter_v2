"""Unit icons on a coloured background, as the "Unit Icon Highlighter" mods draw them.

The game's unit icons (``widgetui/textures/ingame/units``) show the unit on
black; their alpha channel is not an outline but the player's colour mask.
The mods by Pasatho, Guaymallen2276 and HeavenlyChorus put a plain colour
behind the unit instead - blue for villagers, yellow for trade, red for herd
animals, purple for monks - so a group is told apart at a glance in the
selection panel. They cut the units out by hand. ``highlight`` does the same
from the game's icon by rule, measured on their 77 icons (2026-12-01):

* **background**: the nearly black pixels (brightest channel at most
  ``CORE``) connected to the icon's edge, and every enclosed patch of pure
  black of at least ``HOLE_AREA`` pixels (gaps between a siege engine's
  beams, under a cart); from there it reaches ``REACH`` pixels further into
  the dark ones (at most ``DARK``), the unit's outline fading into black.
  Dark parts of the unit itself stay: a black robe or hair is never pure
  black, and a dark belt that runs into the black beside the body is
  entered only those few pixels (with the dark pixels connected all the way,
  the belt of the Chronicles villager turned blue). Becomes the plain colour;
* **edge**: the unit's pixels next to the background are its edge faded into
  black; the colour goes in behind them in the measure they are dark:
  ``pixel + colour * (1 - a)``, ``a`` rising from 0 at ``DARK`` to 1 at
  ``SOFT``;
* the unit's other pixels and the whole alpha channel stay as in the game.

Against the mods' own icons (the 60 not redrawn by hand) 1.2 % of the pixels
differ by more than 24 of 255 on average, 4.3 % at worst, nearly all on the
cut edge.

**Heroes** (``halo=True``): a hero's icon has a soft gold glow around the
figure. The mods turned it into a solid gold band (``GOLD``) on the colour:
where the glow is brighter than about 50 it is gold, fading into the colour
outside. Here the glow is told from the figure by being gold in hue (a shade
of ``GOLD`` towards black, within ``HALO_TOL``) and smooth (standard deviation
of the brightest channel at most ``HALO_SMOOTH`` over 5 x 5 pixels) - brown
hair or wood have the hue but not the smoothness. A glow pixel becomes gold in
the measure its brightness lies between ``HALO_LO`` and ``HALO_HI``, the rest
of the background the colour; the figure's edge fades into gold. No enclosed
patches for heroes: a portrait has no gaps, and a dark book cover would be
taken for one.
"""
from collections import deque

import numpy as np

# the mods' colours
BLUE = (64, 144, 250)          # villagers
YELLOW = (254, 247, 104)       # trade
GREEN = (121, 196, 113)        # fishing ships
RED = (223, 0, 36)             # herd animals
PURPLE = (145, 0, 123)         # monks and priests
GOLD = (255, 200, 80)          # the band around a hero

CORE = 9
DARK = 18
REACH = 3
SOFT = 30
HOLE_AREA = 150
HALO_LO, HALO_HI = 45, 65
HALO_TOL = 8
HALO_SMOOTH = 12


def highlight(rgba, colour, halo=False):
    """The icon (RGBA uint8, h x w x 4) with ``colour`` behind the unit; a gold band too if ``halo``."""
    rgba = np.asarray(rgba)
    rgb = rgba[..., :3].astype(float)
    colour = np.asarray(colour, float)
    gold = np.asarray(GOLD, float)
    bright = rgb.max(axis=2)
    dark = bright <= DARK
    core = _from_edge(bright <= CORE)
    if not halo:
        core |= _enclosed(bright == 0, HOLE_AREA)
    black = _reach(core, dark, REACH)
    if halo:
        glow = _gold_hue(rgb) & (_local_std(bright, 2) <= HALO_SMOOTH)
        back = _from_edge(black | glow)
        share = np.clip((bright - HALO_LO) / (HALO_HI - HALO_LO), 0, 1)[..., None]
        behind = colour * (1 - share) + gold * share
        under_edge = gold
    else:
        back = black
        behind = np.broadcast_to(colour, rgb.shape)
        under_edge = colour
    out = rgb.copy()
    out[back] = behind[back]
    edge = _dilate(back) & ~back
    a = np.clip((bright - DARK) / (SOFT - DARK), 0, 1)[..., None]
    faded = rgb + under_edge * (1 - a)
    out[edge] = faded[edge]
    result = rgba.copy()
    result[..., :3] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return result


def _dilate(mask):
    """mask grown by one pixel towards its four neighbours."""
    out = mask.copy()
    out[1:] |= mask[:-1]
    out[:-1] |= mask[1:]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


def _grow(seed, within):
    """seed and every pixel of ``within`` connected to it through ``within``."""
    seed = seed.copy()
    while True:
        nxt = (_dilate(seed) & within) | seed
        if (nxt == seed).all():
            return seed
        seed = nxt


def _reach(seed, within, steps):
    """seed and the pixels of ``within`` at most ``steps`` pixels from it, through ``within``."""
    out = seed.copy()
    for _ in range(steps):
        out |= _dilate(out) & within
    return out


def _from_edge(mask):
    """The pixels of mask connected to the image's edge through mask."""
    seed = np.zeros_like(mask)
    seed[0], seed[-1], seed[:, 0], seed[:, -1] = mask[0], mask[-1], mask[:, 0], mask[:, -1]
    return _grow(seed, mask)


def _enclosed(mask, min_area):
    """The patches of mask (four-connected) that touch no edge and have at least min_area pixels."""
    h, w = mask.shape
    seen = np.zeros_like(mask)
    out = np.zeros_like(mask)
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        seen[y0, x0] = True
        patch, touches, todo = [], False, deque([(y0, x0)])
        while todo:
            y, x = todo.popleft()
            patch.append((y, x))
            touches |= y in (0, h - 1) or x in (0, w - 1)
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    todo.append((yy, xx))
        if not touches and len(patch) >= min_area:
            ys, xs = zip(*patch)
            out[ys, xs] = True
    return out


def _gold_hue(rgb):
    """Pixels that are a shade of GOLD towards black (the glow fading out)."""
    unit = np.asarray(GOLD, float) / np.linalg.norm(GOLD)
    along = rgb @ unit
    off = np.linalg.norm(rgb - along[..., None] * unit, axis=2)
    return off <= HALO_TOL + 0.08 * along


def _local_std(a, r):
    """Standard deviation of a over (2r+1) x (2r+1) pixels around each pixel (edges mirrored)."""
    k = 2 * r + 1
    p = np.pad(a.astype(float), r, mode="reflect")

    def mean(x):
        c = np.pad(x, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)

    m = mean(p)
    return np.sqrt(np.maximum(mean(p * p) - m * m, 0))
