"""Compare two SLX projects frame by frame, e.g. a new result against an old one."""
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
    image_pixels: int               # differing pixels; 0 when the layout differs
    mask_pixels: int
    box: Optional[Box]              # left, top, right, bottom of all differing pixels,
                                    # measured from the anchor (right and bottom included)

    @property
    def identical(self) -> bool:
        return self.same_layout and not self.image_pixels and not self.mask_pixels


def differing(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """(h, w) bool: where two pictures of the same size differ."""
    return (a != b).any(axis=2)


def compare_frames(index: int, a: Frame, b: Frame) -> FrameDifference:
    if a.image.shape != b.image.shape or a.anchor != b.anchor:
        return FrameDifference(index, False, 0, 0, None)
    image, mask = differing(a.image, b.image), differing(a.mask, b.mask)
    rows, columns = np.nonzero(image | mask)
    box = None
    if rows.size:
        x, y = a.anchor
        box = (int(columns.min()) - x, int(rows.min()) - y,
               int(columns.max()) - x, int(rows.max()) - y)
    return FrameDifference(index, True, int(image.sum()), int(mask.sum()), box)


def compare_projects(a: PathLike, b: PathLike) -> Iterator[FrameDifference]:
    first, second = slx.read_project(a), slx.read_project(b)
    if len(first.entries) != len(second.entries):
        raise slx.SlxError(f"{first.path} has {len(first.entries)} frames, "
                           f"{second.path} has {len(second.entries)}")
    for index, (one, other) in enumerate(zip(first.entries, second.entries), start=1):
        yield compare_frames(index, first.load(one), second.load(other))
