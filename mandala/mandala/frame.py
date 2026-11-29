"""One sprite frame the way an SLX project stores it: picture, data mask, anchor.

A building's frame also has a damage mask, which says where the building shows
that it is damaged (see :class:`Frame`).
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Optional, Tuple

import numpy as np

Colour = Tuple[int, int, int]

MAGENTA: Colour = (255, 0, 255)         # "nothing here", in the picture and in the mask

# what the colours of the data mask mean
MASK_EMPTY: Colour = MAGENTA
MASK_NORMAL: Colour = (255, 255, 255)
MASK_PLAYER: Colour = (0, 255, 0)
MASK_SHADOW: Colour = (255, 0, 0)
MASK_OUTLINE: Colour = (0, 0, 255)

# "nothing here" in the two damage pictures
DAMAGE_EMPTY: Colour = MAGENTA
SLD_DAMAGE_EMPTY: Colour = (0, 0, 0)

# An SLD stores its pictures in blocks of 4 x 4 pixels, counted from the top
# left corner of the frame, each with only a few colours of its own. A picture
# that is moved by a whole number of blocks is written back as it was; moved by
# anything else, its pixels are grouped into different blocks and every one of
# them changes colour a little. (Measured on the mangonel: moved by whole
# blocks, 4.5% of the unit's pixels change, by 0.09 of 255 on average - what
# SLD -> SLX -> SLD does on its own; moved otherwise, 92% change, by 6.7.)
SLD_BLOCK = 4


def shadow_colour(darkness: int) -> Colour:
    """Picture colour of a shadow pixel: magenta, darker the stronger the shadow.

    ``darkness`` runs from 0 (no shadow) to 255 (black).
    """
    if not 0 <= darkness <= 255:
        raise ValueError(f"shadow darkness must be 0-255, not {darkness}")
    level = 255 - darkness
    return (level, 0, level)


@dataclass(frozen=True)
class Frame:
    image: np.ndarray               # (h, w, 3) uint8 - the picture on magenta
    mask: np.ndarray                # (h, w, 3) uint8 - what every pixel is
    anchor: Tuple[int, int]         # (x, y) of the pixel that sits on the unit's position
    # Buildings only, otherwise None. `damage` is SLX Studio's damage mask
    # (white = no damage, cyan = damage, on magenta). `sld_damage` holds the
    # damage colours of an SLD as they are, on black; the smx-converter writes
    # it so that an SLD's damage mask comes back unchanged.
    damage: Optional[np.ndarray] = None
    sld_damage: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        for name, picture in (("image", self.image), ("mask", self.mask),
                              ("damage mask", self.damage),
                              ("SLD damage mask", self.sld_damage)):
            if picture is None:
                continue
            if picture.ndim != 3 or picture.shape[2] != 3 or picture.dtype != np.uint8:
                raise ValueError(f"{name} must be a (height, width, 3) uint8 array")
            if picture.shape != self.image.shape:
                raise ValueError(f"image is {self.width}x{self.height} but the {name} is "
                                 f"{picture.shape[1]}x{picture.shape[0]}")

    @property
    def width(self) -> int:
        return self.image.shape[1]

    @property
    def height(self) -> int:
        return self.image.shape[0]

    def padded(self, left: int = 0, top: int = 0, right: int = 0, bottom: int = 0) -> "Frame":
        """Add empty columns and rows. The anchor stays on the same pixel of the picture."""
        if min(left, top, right, bottom) < 0:
            raise ValueError("padding cannot be negative")
        if not (left or top or right or bottom):
            return self
        size = (top + self.height + bottom, left + self.width + right, 3)
        rows, columns = slice(top, top + self.height), slice(left, left + self.width)

        def on_larger_canvas(picture: Optional[np.ndarray], empty: Colour) -> Optional[np.ndarray]:
            if picture is None:
                return None
            larger = np.full(size, empty, np.uint8)
            larger[rows, columns] = picture
            return larger

        return Frame(on_larger_canvas(self.image, MAGENTA),
                     on_larger_canvas(self.mask, MASK_EMPTY),
                     (self.anchor[0] + left, self.anchor[1] + top),
                     on_larger_canvas(self.damage, DAMAGE_EMPTY),
                     on_larger_canvas(self.sld_damage, SLD_DAMAGE_EMPTY))

    def drawn(self, image: np.ndarray, mask: np.ndarray) -> "Frame":
        """This frame with another picture and data mask; everything else stays."""
        return replace(self, image=image, mask=mask)

    def with_room(self, left: int, top: int, right: int, bottom: int,
                  grid: int = SLD_BLOCK) -> "Frame":
        """Grow the canvas until it reaches at least this many pixels from the anchor.

        Afterwards the columns ``anchor x - left`` up to (not including)
        ``anchor x + right`` exist, and the same for the rows. Nothing is cut off.

        On the left and on top the canvas grows ``grid`` pixels at a time, so
        it may get up to ``grid - 1`` pixels more than asked for. That keeps
        the picture on the SLD's grid of blocks (see :data:`SLD_BLOCK`).
        """
        x, y = self.anchor

        def whole_blocks(pixels: int) -> int:
            return -(-max(0, pixels) // grid) * grid

        return self.padded(left=whole_blocks(left - x), top=whole_blocks(top - y),
                           right=max(0, x + right - self.width),
                           bottom=max(0, y + bottom - self.height))
