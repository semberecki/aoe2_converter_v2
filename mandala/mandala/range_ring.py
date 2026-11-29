"""Range indicator: a ring on the ground around a unit showing how far it shoots.

Range counts from the edge of the tile the unit stands on, so the ring is the
line where the ground is exactly ``tiles`` tiles away from that tile: a square
with rounded corners, which the game's camera shows as a diamond with
elliptical corners::

                  north arc
          NW edge     .     NE edge
                   .  N  .
      west arc  .  W     E  .  east arc
                   .  S  .
          SW edge     .     SE edge
                  south arc

The ring is not put together from arcs and lines. Every pixel is tested on its
own: it belongs to the ring when it lies within half the stroke width of that
line. Arcs and edges therefore run into each other without a seam, and the
stroke is equally wide all the way round.

The ring is drawn as a shadow: a darkened pixel in the picture, red in the
data mask.

A building stands on more than one tile. Its ring counts from the edge of all
of them: ``footprint`` is the number of tiles along each side (4 for a town
center), and the anchor is their middle. With a footprint of 0 the ring counts
from the anchor itself and is a circle on the ground.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional, Tuple

import numpy as np

from .frame import MASK_SHADOW, Frame, shadow_colour
from .tiles import TILE_HEIGHT, TILE_WIDTH

STROKE_WIDTH = 3.0      # thickness of the ring, in pixels
STROKE_MARGIN = 4       # room the canvas keeps beyond the ring for the stroke


def _round(value: float) -> int:
    """Round to the nearest whole number, halves up."""
    return math.floor(value + 0.5)


def ground_radii(tiles: float) -> Tuple[float, float]:
    """Screen radii (x, y) of a circle on the ground with a radius of ``tiles`` tiles.

    A tile is 1 x 1 on the ground; its diagonal, sqrt(2) long, spans the full
    tile width on screen.
    """
    return TILE_WIDTH * tiles / math.sqrt(2), TILE_HEIGHT * tiles / math.sqrt(2)


def ring_reach(tiles: float, width: float = STROKE_WIDTH, footprint: float = 1) -> Tuple[int, int]:
    """How far the ring reaches from the anchor to the sides and up/down, stroke included."""
    radius_x, radius_y = ground_radii(tiles)
    margin = max(STROKE_MARGIN, math.ceil(width / 2) + 2)
    return (_round(radius_x) + _round(footprint * TILE_WIDTH / 2) + margin,
            _round(radius_y) + _round(footprint * TILE_HEIGHT / 2) + margin)


@lru_cache(maxsize=16)
def ring_pixels(tiles: float, width: float = STROKE_WIDTH, footprint: float = 1,
                dash: float = 0) -> np.ndarray:
    """The pixels of the ring: booleans, ``2 * reach_y`` rows of ``2 * reach_x``.

    The unit stands in the middle, on the corner where the four middle pixels
    meet, so the left half is the mirror image of the right half and the top
    half that of the bottom half.

    With ``dash`` the ring is a dashed line: dashes about that many tiles long
    on the ground, with gaps as long between them. Their number is made whole,
    so that the ring closes, and a dash lies across each of the four points
    where the ring is cut when it is shared out between sprites.
    """
    reach_x, reach_y = ring_reach(tiles, width, footprint)
    # The lower right quarter. Pixel centres, measured from the unit's position ...
    x = np.arange(reach_x) + 0.5
    y = (np.arange(reach_y) + 0.5)[:, np.newaxis]
    # ... and the same points on the ground, in tiles along the two sides of the tile.
    u = x / TILE_WIDTH + y / TILE_HEIGHT
    v = y / TILE_HEIGHT - x / TILE_WIDTH
    # How far each point lies beyond the tiles the unit stands on, along each
    # side and in all.
    half = footprint / 2
    beyond_u = np.maximum(np.abs(u) - half, 0.0) * np.sign(u)
    beyond_v = np.maximum(np.abs(v) - half, 0.0) * np.sign(v)
    distance = np.hypot(beyond_u, beyond_v)
    # The distance grows fastest straight away from the tile, by `steepness` tiles
    # per pixel; (distance - tiles) / steepness is then how many pixels a point is
    # away from the middle of the stroke.
    outside = distance > 0
    away_u = np.divide(beyond_u, distance, out=np.zeros_like(distance), where=outside)
    away_v = np.divide(beyond_v, distance, out=np.zeros_like(distance), where=outside)
    steepness = np.hypot((away_u - away_v) / TILE_WIDTH, (away_u + away_v) / TILE_HEIGHT)
    quarter = np.abs(distance - tiles) <= width / 2 * steepness
    if dash > 0:
        # How far round the quarter a point lies, seen from the anchor on the
        # ground: 0 at the right of the screen, 1 at the bottom.
        turn = (np.arctan2(v, u) + math.pi / 4) / (math.pi / 2)
        # dashes and gaps in a quarter of the ring; half a dash at either end,
        # where the next quarter's half dash joins it
        dashes = max(1, _round(math.pi / 2 * (tiles + half) / (2 * dash)))
        quarter &= (turn * dashes + 0.25) % 1.0 < 0.5

    lower_half = np.hstack([quarter[:, ::-1], quarter])
    pixels = np.vstack([lower_half[::-1], lower_half])
    pixels.setflags(write=False)        # shared by every frame it is drawn on
    return pixels


@dataclass(frozen=True)
class RangeRing:
    """Frame operation: draw the range ring, growing the canvas to hold it.

    The canvas grows by whole SLD blocks on the left and on top (see
    :meth:`Frame.with_room`), so the unit itself is not changed by being
    written back to an SLD.

    tiles      the unit's range in tiles
    darkness   how dark the ring's shadow is, 0-255 (255 = black)
    width      thickness of the ring in pixels
    footprint  tiles along each side of what stands in the middle: 1 for a
               unit, 4 for a town center; 0 counts the range from the anchor
    side       "left", "right", "upper" or "lower": only the half of the ring
               on that side of the anchor, and no room for the other; or a
               quarter, as "lower-right". The game draws no shadow
               of a frame wider than 4096 pixels, so a ring too wide for one
               sprite can be shared out between two that are drawn in the
               same place.
    dash       a dashed line: the length of a dash, and of a gap, in tiles
               on the ground; 0 for a solid line
    """
    tiles: float
    darkness: int = 255
    width: float = STROKE_WIDTH
    footprint: float = 1
    side: Optional[str] = None
    dash: float = 0

    def __post_init__(self) -> None:
        if self.tiles <= 0:
            raise ValueError(f"the range must be more than 0 tiles, not {self.tiles}")
        if self.width <= 0:
            raise ValueError(f"the ring must be more than 0 pixels wide, not {self.width}")
        if self.footprint < 0:
            raise ValueError(f"the footprint cannot be less than 0 tiles, not {self.footprint}")
        if self.dash < 0:
            raise ValueError(f"a dash cannot be less than 0 tiles long, not {self.dash}")
        words = self.side.split("-") if self.side else []
        if (not all(word in ("left", "right", "upper", "lower") for word in words)
                or len(words) != len(set(words)) or {"left", "right"} <= set(words)
                or {"upper", "lower"} <= set(words) or (self.side is not None and not words)):
            raise ValueError(f"the side of a ring is left, right, upper or lower, or a quarter "
                             f"such as 'lower-right', not '{self.side}'")
        shadow_colour(self.darkness)            # rejects a darkness out of range

    def __call__(self, frame: Frame) -> Frame:
        reach_x, reach_y = ring_reach(self.tiles, self.width, self.footprint)
        words = self.side.split("-") if self.side else []
        left = 0 if "right" in words else reach_x
        right = 0 if "left" in words else reach_x
        top = 0 if "lower" in words else reach_y
        bottom = 0 if "upper" in words else reach_y
        frame = frame.with_room(left=left, top=top, right=right, bottom=bottom)
        ring = ring_pixels(self.tiles, self.width, self.footprint, self.dash)
        ring = ring[reach_y - top:reach_y + bottom, reach_x - left:reach_x + right]
        x, y = frame.anchor
        around_anchor = (slice(y - top, y + bottom), slice(x - left, x + right))
        image, mask = frame.image.copy(), frame.mask.copy()
        image[around_anchor][ring] = shadow_colour(self.darkness)
        mask[around_anchor][ring] = MASK_SHADOW
        return frame.drawn(image, mask)
