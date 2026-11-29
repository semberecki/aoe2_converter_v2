"""Compare two SLX projects frame by frame, e.g. a new result against an old one.

Frames are laid over each other at their anchors, so two frames showing the
same thing on canvases of different sizes still compare pixel by pixel.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Optional, Tuple

import numpy as np

from . import slx
from .frame import Frame
from .slx import PathLike

Box = Tuple[int, int, int, int]


@dataclass(frozen=True)
class FrameDifference:
    index: int                      # frame number, from 1
    same_layout: bool               # same size and anchor
    image_pixels: int               # differing pixels, the frames laid over each other
    mask_pixels: int                # at their anchors
    box: Optional[Box]              # left, top, right, bottom of all differing pixels,
                                    # measured from the anchor (right and bottom included)

    @property
    def same_pixels(self) -> bool:
        return not self.image_pixels and not self.mask_pixels

    @property
    def identical(self) -> bool:
        return self.same_layout and self.same_pixels


def differing(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """(h, w) bool: where two pictures of the same size differ."""
    return (a != b).any(axis=2)


def on_common_canvas(a: Frame, b: Frame) -> Tuple[Frame, Frame]:
    """Both frames on canvases of one size, with one anchor (empty where a frame had nothing)."""
    left, top = max(a.anchor[0], b.anchor[0]), max(a.anchor[1], b.anchor[1])
    right = max(a.width - a.anchor[0], b.width - b.anchor[0])
    bottom = max(a.height - a.anchor[1], b.height - b.anchor[1])
    return (a.with_room(left, top, right, bottom, grid=1),
            b.with_room(left, top, right, bottom, grid=1))


def compare_frames(index: int, a: Frame, b: Frame) -> FrameDifference:
    same_layout = a.image.shape == b.image.shape and a.anchor == b.anchor
    if not same_layout:
        a, b = on_common_canvas(a, b)
    image, mask = differing(a.image, b.image), differing(a.mask, b.mask)
    rows, columns = np.nonzero(image | mask)
    box = None
    if rows.size:
        x, y = a.anchor
        box = (int(columns.min()) - x, int(rows.min()) - y,
               int(columns.max()) - x, int(rows.max()) - y)
    return FrameDifference(index, same_layout, int(image.sum()), int(mask.sum()), box)


def compare_projects(a: PathLike, b: PathLike) -> Iterator[FrameDifference]:
    first, second = slx.read_project(a), slx.read_project(b)
    if len(first.entries) != len(second.entries):
        raise slx.SlxError(f"{first.path} has {len(first.entries)} frames, "
                           f"{second.path} has {len(second.entries)}")
    for index, (one, other) in enumerate(zip(first.entries, second.entries), start=1):
        yield compare_frames(index, first.load(one), second.load(other))
