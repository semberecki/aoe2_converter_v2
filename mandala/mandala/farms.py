"""Farm outlines: where the farms go around a building, drawn on the ground.

A farm covers 3 x 3 tiles, which the game's camera shows as a diamond::

              N
          NW  .  NE
           .     .
        W           E
           .     .
          SW  .  SE
              S

Its outline is a band along the four edges, inside the farm. Every pixel is
tested on its own: it belongs to the outline when its centre lies in the farm
and no further than the band's width from one of the edges.

The outline is a shadow - a darkened pixel in the picture, red in the data
mask - and is drawn only where the ground shows, never over the building.

Around a town center (4 x 4 tiles) fit eight farms, two on each side, each
pair moved along by a tile so that the eight turn like a pinwheel. Seen from
above, one letter a tile (``se`` grows to the right, ``sw`` downwards)::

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
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterator, Sequence, Tuple

import numpy as np

from .frame import MASK_SHADOW, Frame, shadow_colour
from .tiles import TILE_HEIGHT, TILE_WIDTH, on_screen

FARM_SIZE = 3           # tiles along each side of a farm
OUTLINE_WIDTH = 6.0     # thickness of the outline, in pixels

# The middle of every farm around a town center, in tiles from the building's
# anchor (the middle of its 4 x 4 tiles): A and B, C and D, E and F, G and H.
TOWN_CENTER: Tuple[Tuple[float, float], ...] = (
    (3.5, -0.5), (3.5, 2.5),        # on the SE side
    (0.5, 3.5), (-2.5, 3.5),        # SW
    (-3.5, 0.5), (-3.5, -2.5),      # NW
    (-0.5, -3.5), (2.5, -3.5),      # NE
)

# The ground shows where the picture is empty or holds only a faint shadow.
# The old tool told that from the picture alone - red and blue both brighter
# than this, which is magenta or nearly so - and so it is done here.
GROUND_SHOWS_ABOVE = 220


def _whole(pixels: float, what: str) -> int:
    if not float(pixels).is_integer():
        raise ValueError(f"{what} does not fall on whole pixels")
    return int(pixels)


def farm_reach(size: float = FARM_SIZE) -> Tuple[int, int]:
    """How far a farm reaches from its middle to the sides and up/down, in pixels."""
    return (_whole(size * TILE_WIDTH / 2, f"a farm of {size} tiles"),
            _whole(size * TILE_HEIGHT / 2, f"a farm of {size} tiles"))


@lru_cache(maxsize=8)
def outline_pixels(size: float = FARM_SIZE, width: float = OUTLINE_WIDTH) -> np.ndarray:
    """The outline of one farm: booleans, ``2 * reach_y`` rows of ``2 * reach_x``.

    The middle of the farm is the corner where the four middle pixels meet.
    """
    reach_x, reach_y = farm_reach(size)
    # pixel centres, measured from the middle of the farm
    x = np.arange(-reach_x, reach_x) + 0.5
    y = (np.arange(-reach_y, reach_y) + 0.5)[:, np.newaxis]
    # How far each lies from the middle towards the SE edge and towards the NE
    # edge, in pixels straight across those edges; the edges are `edge` away.
    slope = TILE_WIDTH / TILE_HEIGHT
    across = math.hypot(1, slope)
    to_se = (x + slope * y) / across
    to_ne = (x - slope * y) / across
    edge = reach_x / across
    inside = (np.abs(to_se) < edge) & (np.abs(to_ne) < edge)
    # The old tool measured the two upper edges from a line half a step outside
    # the farm and the two lower edges from a line half a step inside it (a
    # step: one pixel sideways, which is 0.45 pixels straight across an edge).
    # Its lower edges are therefore one step thicker than its upper ones. Kept
    # as it was, so that the pictures are the old tool's, pixel for pixel.
    lean = 0.5 / across
    upper = (edge + to_se < width - lean) | (edge - to_ne < width - lean)       # NW, NE
    lower = (edge - to_se < width + lean) | (edge + to_ne < width + lean)       # SE, SW
    pixels = inside & (upper | lower)
    pixels.setflags(write=False)        # shared by every farm it is drawn for
    return pixels


def ground_shows(image: np.ndarray) -> np.ndarray:
    """(h, w) bool: where an outline may be drawn (see :data:`GROUND_SHOWS_ABOVE`)."""
    return (image[..., 0] > GROUND_SHOWS_ABOVE) & (image[..., 2] > GROUND_SHOWS_ABOVE)


@dataclass(frozen=True)
class FarmOutlines:
    """Frame operation: draw the outlines of the farms around a building.

    The canvas grows until all farms fit, by whole SLD blocks on the left and
    on top (see :meth:`Frame.with_room`). A damage mask grows along.

    farms      the middle of every farm, in tiles from the anchor: (se, sw)
    size       tiles along each side of a farm
    darkness   how dark the outline's shadow is, 0-255 (255 = black)
    width      thickness of the outline in pixels
    """
    farms: Sequence[Tuple[float, float]] = TOWN_CENTER
    size: float = FARM_SIZE
    darkness: int = 255
    width: float = OUTLINE_WIDTH

    def __post_init__(self) -> None:
        if not self.farms:
            raise ValueError("no farms to draw")
        if self.size <= 0:
            raise ValueError(f"a farm must be more than 0 tiles wide, not {self.size}")
        if self.width <= 0:
            raise ValueError(f"the outline must be more than 0 pixels wide, not {self.width}")
        shadow_colour(self.darkness)            # rejects a darkness out of range
        farm_reach(self.size)                   # rejects farms that do not end on whole pixels
        list(self.middles())                    # and farms that do not lie on them

    def middles(self) -> Iterator[Tuple[int, int]]:
        """The middle of every farm on screen, in pixels from the anchor."""
        for se, sw in self.farms:
            x, y = on_screen(se, sw)
            what = f"a farm at {se:g}, {sw:g}"
            yield _whole(x, what), _whole(y, what)

    def reach(self) -> Tuple[int, int, int, int]:
        """How far the farms reach from the anchor: left, up, right, down, in pixels."""
        reach_x, reach_y = farm_reach(self.size)
        xs, ys = zip(*self.middles())
        return reach_x - min(xs), reach_y - min(ys), reach_x + max(xs), reach_y + max(ys)

    def __call__(self, frame: Frame) -> Frame:
        frame = frame.with_room(*self.reach())
        farm = outline_pixels(self.size, self.width)
        reach_x, reach_y = farm_reach(self.size)
        outlines = np.zeros((frame.height, frame.width), bool)
        for x, y in self.middles():
            x, y = frame.anchor[0] + x, frame.anchor[1] + y
            outlines[y - reach_y:y + reach_y, x - reach_x:x + reach_x] |= farm
        outlines &= ground_shows(frame.image)
        image, mask = frame.image.copy(), frame.mask.copy()
        image[outlines] = shadow_colour(self.darkness)
        mask[outlines] = MASK_SHADOW
        return frame.drawn(image, mask)
