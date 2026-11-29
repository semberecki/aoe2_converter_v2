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
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Tuple

import numpy as np

from .frame import MASK_SHADOW, Frame, shadow_colour

# Size of one terrain tile on screen, for the game's "x2" (UHD) graphics.
TILE_WIDTH = 192
TILE_HEIGHT = 96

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


def ring_reach(tiles: float, width: float = STROKE_WIDTH) -> Tuple[int, int]:
    """How far the ring reaches from the anchor to the sides and up/down, stroke included."""
    radius_x, radius_y = ground_radii(tiles)
    margin = max(STROKE_MARGIN, math.ceil(width / 2) + 2)
    return (_round(radius_x) + TILE_WIDTH // 2 + margin,
            _round(radius_y) + TILE_HEIGHT // 2 + margin)


@lru_cache(maxsize=16)
def ring_pixels(tiles: float, width: float = STROKE_WIDTH) -> np.ndarray:
    """The pixels of the ring: booleans, ``2 * reach_y`` rows of ``2 * reach_x``.

    The unit stands in the middle, on the corner where the four middle pixels
    meet, so the left half is the mirror image of the right half and the top
    half that of the bottom half.
    """
    reach_x, reach_y = ring_reach(tiles, width)
    # The lower right quarter. Pixel centres, measured from the unit's position ...
    x = np.arange(reach_x) + 0.5
    y = (np.arange(reach_y) + 0.5)[:, np.newaxis]
    # ... and the same points on the ground, in tiles along the two sides of the tile.
    u = x / TILE_WIDTH + y / TILE_HEIGHT
    v = y / TILE_HEIGHT - x / TILE_WIDTH
    # How far each point lies beyond the unit's tile, along each side and in all.
    beyond_u = np.maximum(np.abs(u) - 0.5, 0.0) * np.sign(u)
    beyond_v = np.maximum(np.abs(v) - 0.5, 0.0) * np.sign(v)
    distance = np.hypot(beyond_u, beyond_v)
    # The distance grows fastest straight away from the tile, by `steepness` tiles
    # per pixel; (distance - tiles) / steepness is then how many pixels a point is
    # away from the middle of the stroke.
    outside = distance > 0
    away_u = np.divide(beyond_u, distance, out=np.zeros_like(distance), where=outside)
    away_v = np.divide(beyond_v, distance, out=np.zeros_like(distance), where=outside)
    steepness = np.hypot((away_u - away_v) / TILE_WIDTH, (away_u + away_v) / TILE_HEIGHT)
    quarter = np.abs(distance - tiles) <= width / 2 * steepness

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
    """
    tiles: float
    darkness: int = 255
    width: float = STROKE_WIDTH

    def __post_init__(self) -> None:
        if self.tiles <= 0:
            raise ValueError(f"the range must be more than 0 tiles, not {self.tiles}")
        if self.width <= 0:
            raise ValueError(f"the ring must be more than 0 pixels wide, not {self.width}")
        shadow_colour(self.darkness)            # rejects a darkness out of range

    def __call__(self, frame: Frame) -> Frame:
        reach_x, reach_y = ring_reach(self.tiles, self.width)
        frame = frame.with_room(left=reach_x, top=reach_y, right=reach_x, bottom=reach_y)
        ring = ring_pixels(self.tiles, self.width)
        x, y = frame.anchor
        around_anchor = (slice(y - reach_y, y + reach_y), slice(x - reach_x, x + reach_x))
        image, mask = frame.image.copy(), frame.mask.copy()
        image[around_anchor][ring] = shadow_colour(self.darkness)
        mask[around_anchor][ring] = MASK_SHADOW
        return Frame(image, mask, frame.anchor)
