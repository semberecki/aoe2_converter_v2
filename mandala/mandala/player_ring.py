"""Player ring: a small ring on the ground around a unit, in the colour of whoever owns it.

A herded chicken looks the same for every player. A ring at its feet in the
owner's colour tells at a glance whose it is - and, since a herdable changes
hands, it changes colour with it::

             chicken
           .---###---.
          (    ###    )        the ring runs behind the chicken
           '---------'

The ring is a circle on the ground around the anchor, with a radius of
``tiles`` tiles to the middle of its stroke: the pixels of
``RangeRing(tiles, width=width, footprint=0)`` (see :mod:`mandala.range_ring`).
What differs is how it is drawn:

* **in the player's colour**: green in the data mask, pure blue (0, 0, 255) in
  the picture - the player's colour at full strength;
* **behind the unit**: only where the frame shows nothing or a shadow. The
  unit's own pixels, its player colour among them, are left as they are; the
  shadow at its feet gives way to the ring, which lies on the ground.
"""
from __future__ import annotations

from dataclasses import dataclass

from .frame import MASK_EMPTY, MASK_PLAYER, MASK_SHADOW, Colour, Frame
from .range_ring import STROKE_WIDTH, ring_pixels, ring_reach

PLAYER_BLUE: Colour = (0, 0, 255)       # in the picture: the player's colour at full strength

TILES = 0.15            # the old tool's chicken ring: just around the chicken's feet


@dataclass(frozen=True)
class PlayerRing:
    """Frame operation: draw a ring in the player's colour behind the unit,
    growing the canvas to hold it.

    The canvas grows by whole SLD blocks on the left and on top (see
    :meth:`Frame.with_room`), so the unit itself is not changed by being
    written back to an SLD.

    tiles   radius of the ring on the ground, to the middle of its stroke
    width   thickness of the ring in pixels
    """
    tiles: float = TILES
    width: float = STROKE_WIDTH

    def __post_init__(self) -> None:
        if self.tiles <= 0:
            raise ValueError(f"the ring's radius must be more than 0 tiles, not {self.tiles}")
        if self.width <= 0:
            raise ValueError(f"the ring must be more than 0 pixels wide, not {self.width}")

    def __call__(self, frame: Frame) -> Frame:
        reach_x, reach_y = ring_reach(self.tiles, self.width, 0)
        frame = frame.with_room(left=reach_x, top=reach_y, right=reach_x, bottom=reach_y)
        x, y = frame.anchor
        around_anchor = (slice(y - reach_y, y + reach_y), slice(x - reach_x, x + reach_x))
        image, mask = frame.image.copy(), frame.mask.copy()
        under = mask[around_anchor]
        ground = (under == MASK_EMPTY).all(axis=2) | (under == MASK_SHADOW).all(axis=2)
        ring = ring_pixels(self.tiles, self.width, 0) & ground
        image[around_anchor][ring] = PLAYER_BLUE
        mask[around_anchor][ring] = MASK_PLAYER
        return frame.drawn(image, mask)
