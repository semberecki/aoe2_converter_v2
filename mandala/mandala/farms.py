"""Farm outlines: where the farms go around a building, drawn on the ground.

A farm covers 3 x 3 tiles, which the game's camera shows as a diamond::

              N
          NW  .  NE
           .     .
        W           E
           .     .
          SW  .  SE
              S

The outlines are lines along the edges of the farms. Every pixel is tested on
its own: it belongs to a line when its centre lies within half the line's width
of an edge of a farm. Every line is therefore equally thick, half of it inside
the farm and half outside, and two farms that lie against each other have one
line between them, as thick as any other.

The lines are a shadow - a darkened pixel in the picture, red in the data
mask. They are drawn on the ground only: where the data mask says there is
nothing, and through shadows. The building itself is never drawn over.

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

from .frame import MASK_EMPTY, MASK_SHADOW, Colour, Frame, shadow_colour
from .tiles import TILE_HEIGHT, TILE_WIDTH, on_screen

FARM_SIZE = 3           # tiles along each side of a farm
LINE_WIDTH = 6.0        # thickness of the lines, in pixels

# The middle of every farm around a town center, in tiles from the building's
# anchor (the middle of its 4 x 4 tiles): A and B, C and D, E and F, G and H.
TOWN_CENTER: Tuple[Tuple[float, float], ...] = (
    (3.5, -0.5), (3.5, 2.5),        # on the SE side
    (0.5, 3.5), (-2.5, 3.5),        # SW
    (-3.5, 0.5), (-3.5, -2.5),      # NW
    (-0.5, -3.5), (2.5, -3.5),      # NE
)

# Around a mill (2 x 2 tiles): one farm against each side, turning like a
# pinwheel, and one more beyond each of them. From the old tool, as are the
# farms around a folwark. Seen from above, M the mill::
#
#       . D D D . . . . . .
#       . D D D C C C B B B
#       . D D D C C C B B B
#       . E E E C C C B B B
#       . E E E M M A A A .
#       . E E E M M A A A .
#       F F F G G G A A A .
#       F F F G G G H H H .
#       F F F G G G H H H .
#       . . . . . . H H H .
MILL: Tuple[Tuple[float, float], ...] = (
    (2.5, 0.5), (3.5, -2.5),
    (0.5, -2.5), (-2.5, -3.5),
    (-2.5, -0.5), (-3.5, 2.5),
    (-0.5, 2.5), (2.5, 3.5),
)

# Around a folwark (3 x 3 tiles): eight farms of its own size in a square
# round it, one against each side and one at each corner.
FOLWARK: Tuple[Tuple[float, float], ...] = (
    (3, 0), (3, -3), (0, -3), (-3, -3), (-3, 0), (-3, 3), (0, 3), (3, 3),
)

LAYOUTS = {"town-center": TOWN_CENTER, "mill": MILL, "folwark": FOLWARK}


def _whole(pixels: float, what: str) -> int:
    if not float(pixels).is_integer():
        raise ValueError(f"{what} does not fall on whole pixels")
    return int(pixels)


def farm_reach(size: float = FARM_SIZE) -> Tuple[int, int]:
    """How far a farm reaches from its middle to the sides and up/down, in pixels."""
    return (_whole(size * TILE_WIDTH / 2, f"a farm of {size} tiles"),
            _whole(size * TILE_HEIGHT / 2, f"a farm of {size} tiles"))


def line_margin(width: float = LINE_WIDTH) -> int:
    """How many pixels the line around a farm reaches beyond the farm."""
    return math.ceil(width / 2)


@lru_cache(maxsize=8)
def outline_pixels(size: float = FARM_SIZE, width: float = LINE_WIDTH) -> np.ndarray:
    """The outline of one farm: booleans, a picture of the farm and the margin around it.

    That is ``2 * (reach_y + margin)`` rows of ``2 * (reach_x + margin)``, see
    :func:`farm_reach` and :func:`line_margin`. The middle of the farm is the
    corner where the four middle pixels meet, so the left half is the mirror
    image of the right half and the top half that of the bottom half.
    """
    reach_x, reach_y = farm_reach(size)
    margin = line_margin(width)
    # pixel centres, measured from the middle of the farm
    x = np.arange(-reach_x - margin, reach_x + margin) + 0.5
    y = (np.arange(-reach_y - margin, reach_y + margin) + 0.5)[:, np.newaxis]
    corners = [(-reach_x, 0), (0, -reach_y), (reach_x, 0), (0, reach_y)]       # W, N, E, S
    distance = np.full((y.size, x.size), np.inf)
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        # the point of this edge nearest to each pixel, as a share of the way along it
        along_x, along_y = x2 - x1, y2 - y1
        share = ((x - x1) * along_x + (y - y1) * along_y) / (along_x ** 2 + along_y ** 2)
        share = np.clip(share, 0.0, 1.0)
        distance = np.minimum(distance, np.hypot(x - (x1 + share * along_x),
                                                 y - (y1 + share * along_y)))
    pixels = distance <= width / 2
    pixels.setflags(write=False)        # shared by every farm it is drawn for
    return pixels


def _is(picture: np.ndarray, colour: Colour) -> np.ndarray:
    return (picture == colour).all(axis=2)


@dataclass(frozen=True)
class FarmOutlines:
    """Frame operation: draw the outlines of the farms around a building.

    The canvas grows until all farms and their lines fit, by whole SLD blocks
    on the left and on top (see :meth:`Frame.with_room`). A damage mask grows
    along.

    farms      the middle of every farm, in tiles from the anchor: (se, sw)
    size       tiles along each side of a farm
    darkness   how dark the lines' shadow is, 0-255 (255 = black)
    width      thickness of the lines in pixels
    """
    farms: Sequence[Tuple[float, float]] = TOWN_CENTER
    size: float = FARM_SIZE
    darkness: int = 255
    width: float = LINE_WIDTH

    def __post_init__(self) -> None:
        if not self.farms:
            raise ValueError("no farms to draw")
        if self.size <= 0:
            raise ValueError(f"a farm must be more than 0 tiles wide, not {self.size}")
        if self.width <= 0:
            raise ValueError(f"the lines must be more than 0 pixels wide, not {self.width}")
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
        """How far the lines reach from the anchor: left, up, right, down, in pixels."""
        reach_x, reach_y = farm_reach(self.size)
        margin = line_margin(self.width)
        xs, ys = zip(*self.middles())
        return (reach_x + margin - min(xs), reach_y + margin - min(ys),
                reach_x + margin + max(xs), reach_y + margin + max(ys))

    def lines(self, frame: Frame) -> np.ndarray:
        """(h, w) bool: the pixels of all lines on the canvas of a frame, whatever is there.

        The frame must reach as far as the lines do (see :meth:`reach`).
        """
        left, top, right, bottom = self.reach()
        x, y = frame.anchor
        if x < left or y < top or frame.width - x < right or frame.height - y < bottom:
            raise ValueError("the frame is too small for the farms")
        farm = outline_pixels(self.size, self.width)
        half_y, half_x = farm.shape[0] // 2, farm.shape[1] // 2
        lines = np.zeros((frame.height, frame.width), bool)
        for middle_x, middle_y in self.middles():
            middle_x, middle_y = x + middle_x, y + middle_y
            lines[middle_y - half_y:middle_y + half_y, middle_x - half_x:middle_x + half_x] |= farm
        return lines

    def __call__(self, frame: Frame) -> Frame:
        frame = frame.with_room(*self.reach())
        lines = self.lines(frame)
        colour = shadow_colour(self.darkness)
        image, mask = frame.image.copy(), frame.mask.copy()
        on_empty_ground = lines & _is(frame.mask, MASK_EMPTY)
        image[on_empty_ground] = colour
        mask[on_empty_ground] = MASK_SHADOW
        # through a shadow the line goes on; where the shadow is the darker one, it stays
        in_shadow = lines & _is(frame.mask, MASK_SHADOW)
        image[in_shadow] = np.minimum(image[in_shadow], colour)
        return frame.drawn(image, mask)
