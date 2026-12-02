"""Scale: a unit drawn larger or smaller, around its anchor.

Everything of the frame is scaled together - the picture, its player colour
and its shadow - and the anchor stays on the same point of the unit, so the
unit stands where it stood, only larger. Used to make small animals (a hare,
a chicken) easier to see.

* The picture is resampled with its edge taken into account: what was half
  unit and half nothing comes out as unit if it is at least half covered,
  and in the colours of the unit, never mixed with the background.
* Player colour pixels stay player colour pixels; which ones they are is
  scaled the same way.
* The shadow is scaled with its darkness. Where it ran under the unit the
  picture does not show it, so it is carried in under the unit's edge first;
  otherwise the scaled shadow would get a light rim next to the unit.

The result has to be packed anew when it is written to an SLD: none of the
frame's blocks are the same as before. Buildings (frames with a damage mask)
are not scaled.

:class:`Moved` draws a frame elsewhere around its anchor, as it is.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from PIL import Image

from .frame import (MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_OUTLINE, MASK_PLAYER, MASK_SHADOW,
                    Frame)

HALF = 128              # from this coverage (0-255) a pixel belongs to the unit, or its shadow
MARGIN = 2              # empty pixels around the frame before it is scaled
SPREAD = 4              # how far the shadow is carried in under the unit's edge


def _is(picture: np.ndarray, colour) -> np.ndarray:
    return (picture == colour).all(axis=2)


def _carried_in(values: np.ndarray, into: np.ndarray, steps: int) -> np.ndarray:
    """``values`` carried from their neighbours into the empty pixels of ``into``, ``steps`` deep."""
    out = values.copy()
    for _ in range(steps):
        empty = into & (out == 0)
        if not empty.any():
            break
        padded = np.pad(out, 1)
        nearby = np.maximum.reduce([padded[:-2, 1:-1], padded[2:, 1:-1],
                                    padded[1:-1, :-2], padded[1:-1, 2:]])
        out[empty] = nearby[empty]
    return out


@dataclass(frozen=True)
class Scale:
    """Frame operation: the unit ``factor`` times as large (1.5: half again), around its anchor."""
    factor: float

    def __post_init__(self) -> None:
        if not self.factor > 0:
            raise ValueError(f"a unit can only be scaled by more than 0, not {self.factor}")

    def __call__(self, frame: Frame) -> Frame:
        if frame.damage is not None or frame.sld_damage is not None:
            raise ValueError("only units are scaled: this frame has a damage mask")
        frame = frame.padded(MARGIN, MARGIN, MARGIN, MARGIN)
        factor = self.factor
        x, y = frame.anchor
        # The anchor of the new frame, and how far the new frame reaches from
        # it, so that what it shows lies within the old frame (Pillow takes
        # the region to be scaled only from within the picture).
        new_x, new_y = math.floor(x * factor), math.floor(y * factor)
        width = math.floor(new_x + (frame.width - x) * factor)
        height = math.floor(new_y + (frame.height - y) * factor)
        region = (x - new_x / factor, y - new_y / factor,
                  x + (width - new_x) / factor, y + (height - new_y) / factor)

        def scaled(picture: np.ndarray, how=Image.BICUBIC) -> np.ndarray:
            return np.asarray(Image.fromarray(picture).resize((width, height), how, box=region))

        player = _is(frame.mask, MASK_PLAYER)
        unit = _is(frame.mask, MASK_NORMAL) | player | _is(frame.mask, MASK_OUTLINE)
        shadow = _is(frame.mask, MASK_SHADOW)
        # the unit: colours weighed by coverage (Pillow does that for RGBA)
        rgba = np.dstack([frame.image, np.where(unit, 255, 0).astype(np.uint8)])
        rgba = scaled(rgba)
        new_unit = rgba[..., 3] >= HALF
        new_player = new_unit & (scaled(np.where(player, 255, 0).astype(np.uint8)) >= HALF)
        # the shadow: its darkness, carried in under the unit's edge
        darkness = np.where(shadow, 255 - frame.image.max(axis=2).astype(np.int32), 0)
        darkness = _carried_in(darkness, unit, SPREAD).astype(np.uint8)
        covered = np.where(shadow | unit, 255, 0).astype(np.uint8)
        new_darkness = scaled(darkness, Image.BILINEAR)
        new_shadow = ((scaled(covered, Image.BILINEAR) >= HALF) & ~new_unit
                      & (new_darkness > 0))

        image = np.full((height, width, 3), MAGENTA, np.uint8)
        mask = np.full((height, width, 3), MASK_EMPTY, np.uint8)
        image[new_unit] = rgba[..., :3][new_unit]
        level = 255 - new_darkness[new_shadow]
        image[new_shadow] = np.stack([level, np.zeros_like(level), level], axis=1)
        mask[new_unit] = MASK_NORMAL
        mask[new_player] = MASK_PLAYER
        mask[new_shadow] = MASK_SHADOW
        return Frame(image, mask, (new_x, new_y))


@dataclass(frozen=True)
class Moved:
    """Frame operation: the frame drawn ``right`` and ``down`` pixels further from its
    anchor (negative: left, up). Only the anchor moves; the picture stays as it is."""
    right: int = 0
    down: int = 0

    def __call__(self, frame: Frame) -> Frame:
        return replace(frame, anchor=(frame.anchor[0] - self.right, frame.anchor[1] - self.down))
