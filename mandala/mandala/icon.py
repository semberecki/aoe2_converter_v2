"""Icon: a small picture above a unit on every frame, so it is told apart at a glance.

Folded hands above a monk, a sun above a monk who carries a relic, a pig's
head above a boar. The icon comes from a PNG file with see-through
surroundings. It is scaled to the width asked for and laid over the frame:
its middle above the anchor, its top edge a set number of pixels above it::

        +--------+   -
        |  icon  |   |
        +--------+   |  top
                     |
          unit       |
            x        -      x = the anchor

The canvas grows to hold it.

A sprite has no half see-through pixels, and it knows two kinds of solid
ones. So of the icon's pixels:

* one that is at least half solid is drawn, in its own colour; the others are
  left out;
* **pure blue** (0, 0, 255) stands for the player's colour: a pixel that is
  mostly that blue becomes a player colour pixel (green in the data mask) and
  is shown in the colour of whoever owns the unit. "Mostly" is: its blue has
  at least 128 over its red and its green. So the soft edge of a blue shape,
  where the blue runs into black or into the colour next to it - (0, 0, 220),
  (44, 36, 216) - is the player's colour too, a shade darker or weaker, while
  navy and sky blue stay as they are;
* every other pixel drawn is a normal pixel (white in the data mask).

The icon is drawn over whatever is there.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional, Tuple, Union

import numpy as np
from PIL import Image

from .frame import MASK_NORMAL, MASK_PLAYER, Colour, Frame

PLAYER_BLUE: Colour = (0, 0, 255)       # in the icon's file: the player's colour
MOSTLY_BLUE = 128                       # blue has this much over red and green: the player's colour
HALF_SOLID = 128                        # opacity (0-255) from which a pixel is drawn

TOP = 182               # the old tool's place for an icon: its top edge this far above the anchor


@dataclass(frozen=True)
class IconPixels:
    """An icon at the size it is drawn."""
    colour: np.ndarray              # (h, w, 3) uint8
    solid: np.ndarray               # (h, w) bool - the pixels that are drawn
    player: np.ndarray              # (h, w) bool - those of them in the player's colour

    @property
    def width(self) -> int:
        return self.solid.shape[1]

    @property
    def height(self) -> int:
        return self.solid.shape[0]


def scaled_size(size: Tuple[int, int], width: int) -> Tuple[int, int]:
    """(width, height) of a picture scaled to ``width``; the height follows, halves up."""
    return width, max(1, math.floor(size[1] * width / size[0] + 0.5))


@lru_cache(maxsize=16)
def icon_pixels(picture: str, width: Optional[int] = None) -> IconPixels:
    """The icon in a picture file, scaled to ``width`` pixels (None: as large as it is).

    Scaling weighs every colour by how solid it is, so the see-through
    surroundings, whatever colour they have in the file, do not darken the
    icon's edge.
    """
    if not os.path.isfile(picture):
        raise ValueError(f"{picture}: no such icon")
    with Image.open(picture) as opened:
        icon = opened.convert("RGBA")
    if width is not None and width < 1:
        raise ValueError(f"an icon must be at least 1 pixel wide, not {width}")
    size = icon.size if width is None else scaled_size(icon.size, width)
    if size != icon.size:
        icon = icon.resize(size, Image.BICUBIC)         # Pillow weighs colours by opacity
    scaled = np.asarray(icon).astype(np.int32)
    solid = scaled[..., 3] >= HALF_SOLID
    # how much of a pixel's colour is pure blue: what its blue has over its red and its green
    blue = scaled[..., 2] - scaled[..., :2].max(axis=2)
    player = solid & (blue >= MOSTLY_BLUE)
    colour = np.where(solid[..., np.newaxis], scaled[..., :3], 0).astype(np.uint8)
    for pixels in (colour, solid, player):
        pixels.setflags(write=False)                    # shared by every frame it is drawn on
    return IconPixels(colour, solid, player)


@dataclass(frozen=True)
class Icon:
    """Frame operation: draw an icon above the unit, growing the canvas to hold it.

    The canvas grows by whole SLD blocks on the left and on top (see
    :meth:`Frame.with_room`), so the unit itself is not changed by being
    written back to an SLD.

    picture    the icon's file: a PNG, see-through where the icon is not
    width      the icon is scaled to this many pixels across, its height
               following; None draws it as large as it is in the file
    top        how many pixels above the anchor the icon's top edge is
    shift      how many pixels right of its middle place above the anchor it is
               drawn; negative: to the left
    """
    picture: Union[str, "os.PathLike[str]"]
    width: Optional[int] = None
    top: int = TOP
    shift: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, "picture", os.fspath(self.picture))
        if self.width is not None and self.width < 1:
            raise ValueError(f"an icon must be at least 1 pixel wide, not {self.width}")

    def pixels(self) -> IconPixels:
        return icon_pixels(self.picture, self.width)

    def __call__(self, frame: Frame) -> Frame:
        icon = self.pixels()
        left = icon.width // 2 - self.shift             # of the anchor; the rest lies right of it
        frame = frame.with_room(left=max(0, left), top=self.top,
                                right=max(0, icon.width - left), bottom=icon.height - self.top)
        x, y = frame.anchor
        above_anchor = (slice(y - self.top, y - self.top + icon.height),
                        slice(x - left, x - left + icon.width))
        image, mask = frame.image.copy(), frame.mask.copy()
        image[above_anchor][icon.solid] = icon.colour[icon.solid]
        mask[above_anchor][icon.solid] = MASK_NORMAL
        mask[above_anchor][icon.player] = MASK_PLAYER
        return frame.drawn(image, mask)
