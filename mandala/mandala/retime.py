"""Another number of frames for an animation.

The game is told elsewhere how many frames a unit's animation has. A sprite
that takes the place of another - a hero's, to be shown for an ordinary unit -
must therefore have as many frames as the one it replaces, however many its
own animation has. So some of its frames are shown several times in a row, or
some are left out.

An animation's file holds its frames direction by direction: 16 directions
with the same number of frames each, and after them, in the game's files, one
frame more (16 x 60 + 1 = 961 for most units).

What is to happen is written down for one direction, as the list of its frames
in the order they are shown, numbered from 1::

    each(1, 30, times=2)                     1 1 2 2 3 3 ... 30 30
    each(1, 20) + each(21, 30, times=4)      1 2 ... 20, then 21 21 21 21 22 ...
    evenly(45, 60)                           1 2 3 3 4 5 6 6 ... 45 45

Every direction gets the same list. The frames after the last direction stay
where they are, at the end.

The frames themselves are not touched: they are taken from the source's SLD
file as they are stored there (:func:`mandala.sld.pick_frames`).
"""
from __future__ import annotations

from typing import List, Optional, Sequence

from . import sld
from .slx import PathLike

DIRECTIONS = 16


def each(first: int, last: Optional[int] = None, times: int = 1, step: int = 1) -> List[int]:
    """The frames ``first`` to ``last`` of a direction, each ``times`` times in a row.

    ``each(3)`` is frame 3 alone, ``each(1, times=60)`` frame 1 sixty times: a
    unit that stands still. ``step=2`` takes every second frame from ``first``
    on: ``each(9, 15, step=2)`` is 9 11 13 15.
    """
    last = first if last is None else last
    if first < 1 or last < first:
        raise ValueError(f"frames are numbered from 1, the first before the last: "
                         f"not {first} to {last}")
    if times < 1:
        raise ValueError(f"a frame is shown at least once, not {times} times")
    if step < 1:
        raise ValueError(f"the step from one frame to the next is at least 1, not {step}")
    return [number for number in range(first, last + 1, step) for _ in range(times)]


def evenly(frames: int, count: int, keep: str = "last") -> List[int]:
    """``count`` frames spread evenly over the ``frames`` frames of a direction.

    More than there are shows some of them again: ``evenly(30, 60)`` is every
    frame twice, ``evenly(45, 60)`` every third one twice. Fewer leaves some
    out: ``evenly(60, 30)`` is every second frame. The last frame is always
    the direction's last.

    ``keep="first"`` counts from the other end: the first frame is always the
    direction's first. ``evenly(45, 30, keep="first")`` is 1 2 4 5 7 8 ... 43
    44, where ``evenly(45, 30)`` is 2 3 5 6 ... 44 45.
    """
    if frames < 1 or count < 1:
        raise ValueError(f"an animation has at least one frame, not {frames} or {count}")
    if keep == "last":
        return [-(-(index + 1) * frames // count) for index in range(count)]
    if keep == "first":
        return [index * frames // count + 1 for index in range(count)]
    raise ValueError(f'keep is "first" or "last", not {keep!r}')


def synced(frames: int, count: int, at: int, to: int) -> List[int]:
    """``count`` frames of an animation of ``frames``, its frame ``at`` shown at place ``to``.

    For a unit shown with another unit's animation whose blow (or shot) falls on
    another frame: the frames up to ``at`` are spread evenly over the places up
    to ``to``, the rest over the places after it. Place ``to`` shows frame
    ``at``, the first place frame 1 and the last place the last frame (or frame
    ``at``, when ``to`` is the last place; frame ``at`` held on, when ``at`` is
    the last frame). ``synced(45, 60, 26, 26)`` shows frames 1 to 26 one by one
    and spreads 27 to 45 over the 34 places after.

    Frame ``at`` is never shown before place ``to``: where spreading the frames
    out would hold it there already (``synced(30, 30, 5, 12)``), the frames
    before it share the places before it, each held as long as the next or a
    place longer.
    """
    if not 1 <= at <= frames:
        raise ValueError(f"the animation has the frames 1 to {frames}, not {at}")
    if not 1 <= to <= count:
        raise ValueError(f"there are the places 1 to {count}, not {to}")
    before = _spread(1, at, to)
    if at > 1 and to > 1 and before[-2] == at:
        before = _share(1, at - 1, to - 1) + [at]
    after = count - to
    if not after:
        return before
    if at == frames:
        return before + [frames] * after
    return before + _spread(at + 1, frames, after)


def _spread(first: int, last: int, count: int) -> List[int]:
    """``count`` frame numbers from ``first`` to ``last``, both ends shown, evenly between."""
    if count == 1:
        return [last]
    return [first + int((last - first) * index / (count - 1) + 0.5) for index in range(count)]


def _share(first: int, last: int, count: int) -> List[int]:
    """``count`` places (at least one a frame) for the frames ``first`` to ``last``, each held
    as long as the next or one place longer."""
    frames = last - first + 1
    return [first + index * frames // count for index in range(count)]


def frame_order(pattern: Sequence[int], frames: int, directions: int = DIRECTIONS) -> List[int]:
    """The frames of a whole file in their new order, counted from 0.

    ``pattern`` is the list for one direction (numbered from 1), ``frames``
    the number of frames the file has.
    """
    per_direction = frames // directions
    if per_direction < 1:
        raise ValueError(f"{frames} frames are not enough for {directions} directions")
    for number in pattern:
        if not 1 <= number <= per_direction:
            raise ValueError(f"a direction has the frames 1 to {per_direction}; "
                             f"there is no frame {number}")
    order = [direction * per_direction + number - 1
             for direction in range(directions) for number in pattern]
    return order + list(range(directions * per_direction, frames))     # what follows the last


def retime(source: PathLike, target: PathLike, pattern: Sequence[int],
           overwrite: bool = False, directions: int = DIRECTIONS) -> sld.Picked:
    """Write the SLD ``target``: the animation of the SLD ``source`` with every
    direction's frames as ``pattern`` lists them.

    The frames come over exactly as the source has them (see
    :func:`mandala.sld.pick_frames`).
    """
    order = frame_order(pattern, sld.frame_count(source), directions)
    return sld.pick_frames(source, target, order, overwrite)
