"""Tile shadow: the tiles an object stands on, darkened on the ground.

A berry bush covers one tile, which the game's camera shows as a diamond::

                .
            .   #   .
        .     #####     .           # the bush
            .  ###  .               . the tile, in shadow
                .

The old tool's berries (``bushes.py``, the "[sempire] berries dark 50 210" mod,
after the bushes were scaled to half their size) lay a shadow over the whole
diamond, so a bush stands out against the grass and the tile it blocks can be
seen at a glance.

The diamond is centred on the anchor - on the corner where the four middle
pixels meet, as a farm in :mod:`mandala.farms` - and a pixel belongs to it when
its centre lies inside it or on its edge. One tile is then 96 rows: the top and
bottom row 2 pixels wide, the two middle rows 190.

The shadow is drawn on the ground only: where the data mask says there is
nothing, and through shadows, where the darker of the two stays. The object
itself is never drawn over.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Tuple

import numpy as np

from .frame import MASK_EMPTY, MASK_SHADOW, Colour, Frame, shadow_colour
from .tiles import TILE_HEIGHT, TILE_WIDTH

SIZE = 1                # tiles along each side: a berry bush
DARKNESS = 45           # the old mod's shadow: (210, 0, 210) in the picture


def tile_reach(size: float = SIZE) -> Tuple[int, int]:
    """How far the tiles reach from their middle to the sides and up/down, in pixels."""
    reach = size * TILE_WIDTH / 2, size * TILE_HEIGHT / 2
    if not all(float(pixels).is_integer() for pixels in reach):
        raise ValueError(f"{size:g} tiles do not end on whole pixels")
    return int(reach[0]), int(reach[1])


@lru_cache(maxsize=8)
def tile_pixels(size: float = SIZE) -> np.ndarray:
    """The diamond of the tiles: booleans, ``2 * reach_y`` rows of ``2 * reach_x``.

    See :func:`tile_reach`. The middle is the corner where the four middle
    pixels meet, so the diamond mirrors itself left to right and top to bottom.
    """
    reach_x, reach_y = tile_reach(size)
    # twice the pixel centres, measured from the middle: whole numbers, so the
    # pixels on the edge are counted exactly
    x = np.abs(2 * np.arange(-reach_x, reach_x) + 1)
    y = np.abs(2 * np.arange(-reach_y, reach_y) + 1)[:, np.newaxis]
    pixels = x * reach_y + y * reach_x <= 2 * reach_x * reach_y
    pixels.setflags(write=False)        # shared by every frame it is drawn on
    return pixels


def _is(picture: np.ndarray, colour: Colour) -> np.ndarray:
    return (picture == colour).all(axis=2)


@dataclass(frozen=True)
class TileShadow:
    """Frame operation: lay a shadow over the tiles around the anchor, on the
    ground, growing the canvas to hold them.

    The canvas grows by whole SLD blocks on the left and on top (see
    :meth:`Frame.with_room`), so the object itself is not changed by being
    written back to an SLD.

    size       tiles along each side
    darkness   how dark the shadow is, 0-255 (255 = black)
    """
    size: float = SIZE
    darkness: int = DARKNESS

    def __post_init__(self) -> None:
        if self.size <= 0:
            raise ValueError(f"the tiles must be more than 0 wide, not {self.size}")
        shadow_colour(self.darkness)            # rejects a darkness out of range
        tile_reach(self.size)                   # rejects tiles that do not end on whole pixels

    def __call__(self, frame: Frame) -> Frame:
        reach_x, reach_y = tile_reach(self.size)
        frame = frame.with_room(left=reach_x, top=reach_y, right=reach_x, bottom=reach_y)
        x, y = frame.anchor
        around_anchor = (slice(y - reach_y, y + reach_y), slice(x - reach_x, x + reach_x))
        tiles = np.zeros((frame.height, frame.width), bool)
        tiles[around_anchor] = tile_pixels(self.size)
        colour = shadow_colour(self.darkness)
        image, mask = frame.image.copy(), frame.mask.copy()
        on_empty_ground = tiles & _is(frame.mask, MASK_EMPTY)
        image[on_empty_ground] = colour
        mask[on_empty_ground] = MASK_SHADOW
        # through a shadow: where the object's own shadow is the darker one, it stays
        in_shadow = tiles & _is(frame.mask, MASK_SHADOW)
        image[in_shadow] = np.minimum(image[in_shadow], colour)
        return frame.drawn(image, mask)
