"""Label: what an old mod drew onto one of the game's sprites, laid onto the game's own sprite.

Anne HK's building foundations show a sign at their front corner: the
building's icon on the player's colour. She drew it onto the foundations of
2021, which reached the game as SMX files, with their 1024-colour palette. The
game's foundations are SLD files now, in true colour and with a newer damage
mask. :func:`find_label` takes the game's frame and the old mod's frame and
finds the sign in the old one; :class:`Label` lays it onto the game's frame,
which otherwise stays as it is.

How the sign is told from the rest: the two frames are laid over each other at
their anchors. Away from the sign they show the same foundation, apart from a
little colour noise (the palette: a median of 10 of 255 per channel, a few
pixels more than 60). So a pixel of the old frame stands out when

* it is solid and the game's frame has nothing (or only shadow) there,
* it is a player colour pixel where the game's is a plain one, or the other
  way round, or
* its colour is more than ``threshold`` away from the game's in some channel.

Such pixels lying close together (``reach``) belong together, and the largest
group of them is the sign; the scattered ones are the noise. The label is the
area inside the outline drawn tightly around that group (its convex hull),
and every solid pixel of the old frame there is taken - also the few that
happen to match the game's colour, so the sign keeps all its pixels.

Not every addition is one patch that a tight outline can hold. Anne's
palisade wall has a player colour panel along the two front sides of a square
fence, in two pieces either side of the corner post; the outline around them
would take the inside of the fence too. With ``hull=False`` the label is the
pixels that stand out themselves, in every group of at least ``group`` pixels
(the panel: two of about 1,550 pixels; the palette's noise there: at most 31).

A shadow the old frame adds goes along too: shadow pixels where the game's
frame has nothing at all, wherever they are, in groups of at least ``group``
pixels. The old mod's castle banner throws one into the courtyard, in pieces
of 50 to 1,300 pixels; the palette leaves specks of at most 33 pixels of
shadow here and there, which are not taken.

A Label draws over whatever is there, including the shadow, and nothing of
the game's frame outside it changes. On a building it also brings along its
own damage mask, in both forms the SLX project keeps (see :class:`Frame`).

An animation that got the same addition in every frame - Anne's ring around
the fish, over which the fish swim - is read with :func:`find_overlay`: a
pixel belongs to the addition when it stands out in most of the frames, which
leaves out the fish wherever they swim. The :class:`Overlay` it gives lies
under the game's own picture, as in her frames.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, replace
from typing import Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw

from .frame import (DAMAGE_EMPTY, MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW,
                    SLD_DAMAGE_EMPTY, Frame)

THRESHOLD = 60          # a channel this much off the game's colour: the pixel was drawn anew
REACH = 2               # pixels standing out this close to each other belong together
GROUP = 50              # groups of fewer pixels are the palette's noise (new shadow; hull=False)
SHARE = 0.5             # find_overlay: standing out in at least this share of the frames

NO_DAMAGE = (255, 255, 255)     # in SLX Studio's damage picture, on a solid pixel

# what a pixel is, by its data mask
_NOTHING, _NORMAL, _PLAYER, _SHADOW = 0, 1, 2, 3


def _kinds(mask: np.ndarray) -> np.ndarray:
    kinds = np.full(mask.shape[:2], _NOTHING, np.uint8)
    for kind, colour in ((_NORMAL, MASK_NORMAL), (_PLAYER, MASK_PLAYER), (_SHADOW, MASK_SHADOW)):
        kinds[(mask == colour).all(axis=2)] = kind
    return kinds


def _solid(kinds: np.ndarray) -> np.ndarray:
    return (kinds == _NORMAL) | (kinds == _PLAYER)


def _on_one_canvas(first: Frame, second: Frame) -> Tuple[Frame, Frame]:
    """Both frames on a canvas that holds either, their anchors on the same pixel."""
    left = max(first.anchor[0], second.anchor[0])
    top = max(first.anchor[1], second.anchor[1])
    right = max(f.width - f.anchor[0] for f in (first, second))
    bottom = max(f.height - f.anchor[1] for f in (first, second))
    return tuple(f.padded(left - f.anchor[0], top - f.anchor[1],
                          right - (f.width - f.anchor[0]), bottom - (f.height - f.anchor[1]))
                 for f in (first, second))


def _grown(pixels: np.ndarray, by: int) -> np.ndarray:
    """Every set pixel spread ``by`` pixels in all directions."""
    if by <= 0:
        return pixels.copy()
    height, width = pixels.shape
    padded = np.pad(pixels, by)
    out = np.zeros_like(pixels)
    for down in range(2 * by + 1):
        for right in range(2 * by + 1):
            out |= padded[down:down + height, right:right + width]
    return out


def _groups(pixels: np.ndarray) -> list:
    """The groups of set pixels that touch each other, corners included, each a
    list of (row, column)."""
    seen = np.zeros_like(pixels)
    height, width = pixels.shape
    groups = []
    for y0, x0 in zip(*np.nonzero(pixels)):
        if seen[y0, x0]:
            continue
        seen[y0, x0] = True
        group, waiting = [], deque([(y0, x0)])
        while waiting:
            y, x = waiting.popleft()
            group.append((y, x))
            for yy in (y - 1, y, y + 1):
                for xx in (x - 1, x, x + 1):
                    if 0 <= yy < height and 0 <= xx < width and pixels[yy, xx] \
                            and not seen[yy, xx]:
                        seen[yy, xx] = True
                        waiting.append((yy, xx))
        groups.append(group)
    return groups


def _picture_of(groups: list, shape: Tuple[int, int]) -> np.ndarray:
    out = np.zeros(shape, bool)
    for group in groups:
        rows, columns = zip(*group)
        out[list(rows), list(columns)] = True
    return out


def _largest_group(pixels: np.ndarray) -> np.ndarray:
    """The largest group of set pixels that touch each other, corners included."""
    groups = _groups(pixels)
    return _picture_of([max(groups, key=len)] if groups else [], pixels.shape)


def _large_groups(pixels: np.ndarray, at_least: int) -> np.ndarray:
    """The groups of set pixels that touch each other that have at least so many pixels."""
    return _picture_of([g for g in _groups(pixels) if len(g) >= at_least], pixels.shape)


def _hull(points: Sequence[Tuple[int, int]]) -> list:
    """The convex hull of points (x, y), counter-clockwise (Andrew's monotone chain)."""
    points = sorted(set(points))
    if len(points) < 3:
        return points

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list = []
    upper: list = []
    for p in points:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(points):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _inside_hull(pixels: np.ndarray) -> np.ndarray:
    """Every pixel inside the convex hull of the set pixels (whole pixels, edges included)."""
    rows, columns = np.nonzero(pixels)
    # the outline runs through the middles of pixels; only the outermost pixel of
    # every row and of every column can lie on it
    ends = set()
    for row in np.unique(rows):
        in_row = columns[rows == row]
        ends.update({(int(in_row.min()), int(row)), (int(in_row.max()), int(row))})
    for column in np.unique(columns):
        in_column = rows[columns == column]
        ends.update({(int(column), int(in_column.min())), (int(column), int(in_column.max()))})
    outline = _hull(list(ends))
    height, width = pixels.shape
    picture = Image.new("L", (width, height), 0)
    if len(outline) >= 3:
        # filled, with the pixels on its edges
        ImageDraw.Draw(picture).polygon(outline, fill=1, outline=1)
    inside = np.asarray(picture).astype(bool)
    return inside | pixels


@dataclass(frozen=True)
class Label:
    """Frame operation: lay pixels found by :func:`find_label` onto a frame.

    offset      where the label's top left pixel is, from the anchor (x, y)
    image       its picture, mask its data mask, cut to the label's box
    take        which pixels of the box belong to it
    damage, sld_damage   its damage mask in both forms, if it has one
    """
    offset: Tuple[int, int]
    image: np.ndarray
    mask: np.ndarray
    take: np.ndarray
    damage: Optional[np.ndarray] = None
    sld_damage: Optional[np.ndarray] = None

    @property
    def pixels(self) -> int:
        return int(np.count_nonzero(self.take))

    def __call__(self, frame: Frame) -> Frame:
        height, width = self.take.shape
        left, top = -self.offset[0], -self.offset[1]
        frame = frame.with_room(left=left, top=top, right=width - left, bottom=height - top)
        x, y = frame.anchor[0] + self.offset[0], frame.anchor[1] + self.offset[1]
        box = (slice(y, y + height), slice(x, x + width))
        take = self.take
        solid = _solid(_kinds(self.mask))
        # a damage mask of the label's own, or else: none on its solid pixels
        damage = self.damage
        if damage is None:
            damage = np.full(self.image.shape, DAMAGE_EMPTY, np.uint8)
            damage[solid] = NO_DAMAGE
        sld_damage = self.sld_damage
        if sld_damage is None:
            sld_damage = np.full(self.image.shape, SLD_DAMAGE_EMPTY, np.uint8)

        def laid(picture: Optional[np.ndarray], own: np.ndarray) -> Optional[np.ndarray]:
            if picture is None:             # a unit: it has no damage mask
                return None
            picture = picture.copy()
            picture[box][take] = own[take]
            return picture

        return replace(frame, image=laid(frame.image, self.image),
                       mask=laid(frame.mask, self.mask),
                       damage=laid(frame.damage, damage),
                       sld_damage=laid(frame.sld_damage, sld_damage))


def find_label(game: Frame, old: Frame, threshold: int = THRESHOLD, reach: int = REACH,
               group: int = GROUP, hull: bool = True) -> Label:
    """What the old frame shows that the game's frame does not, as a :class:`Label`.

    Both are frames of the same sprite, matched at their anchors. ``hull``:
    the largest group of pixels that stand out and all inside its outline (a
    sign), or else every group of at least ``group`` of them, as they are.
    Raises ValueError if nothing stands out.
    """
    game, old = _on_one_canvas(game, old)
    game_kinds, old_kinds = _kinds(game.mask), _kinds(old.mask)
    old_solid = _solid(old_kinds)
    off = np.abs(game.image.astype(np.int16) - old.image.astype(np.int16)).max(axis=2)
    standing_out = old_solid & (~_solid(game_kinds) | (game_kinds != old_kinds)
                                | (off > threshold))
    if not standing_out.any():
        raise ValueError("the old frame shows nothing that the game's frame does not")
    together = _grown(standing_out, reach) & old_solid
    if hull:
        take = _inside_hull(_largest_group(together) & standing_out) & old_solid
    else:
        take = _large_groups(together, group) & standing_out
        if not take.any():
            raise ValueError(f"the old frame shows nothing new in a group of {group} pixels "
                             f"or more")
    old_shadow = old_kinds == _SHADOW
    new_shadow = old_shadow & (game_kinds == _NOTHING)
    take |= _large_groups(_grown(new_shadow, reach) & old_shadow, group) & new_shadow
    rows, columns = np.nonzero(take)
    top, bottom, left, right = rows.min(), rows.max() + 1, columns.min(), columns.max() + 1
    box = (slice(top, bottom), slice(left, right))

    def cut(picture: Optional[np.ndarray]) -> Optional[np.ndarray]:
        return None if picture is None else picture[box].copy()

    return Label((int(left - game.anchor[0]), int(top - game.anchor[1])), cut(old.image),
                 cut(old.mask), take[box].copy(), cut(old.damage), cut(old.sld_damage))


def _window(frame: Frame, left: int, top: int, width: int, height: int):
    """(picture as int16, kinds) of the part of ``frame`` that lies ``left`` columns
    left of its anchor and ``top`` rows above it, ``width`` x ``height`` pixels."""
    image = np.zeros((height, width, 3), np.int16)
    kinds = np.full((height, width), _NOTHING, np.uint8)
    x0, y0 = left - frame.anchor[0], top - frame.anchor[1]      # the frame's corner, in the window
    rows = slice(max(0, y0), min(height, y0 + frame.height))
    columns = slice(max(0, x0), min(width, x0 + frame.width))
    if rows.start < rows.stop and columns.start < columns.stop:
        inside = (slice(rows.start - y0, rows.stop - y0), slice(columns.start - x0, columns.stop - x0))
        image[rows, columns] = frame.image[inside]
        kinds[rows, columns] = _kinds(frame.mask[inside])
    return image, kinds


@dataclass(frozen=True)
class Overlay:
    """Frame operation: a label laid under the frame's own picture.

    The label's pixels go only where the frame has no picture (they cover its
    shadow), so what moves across the label - fish across a ring - stays in
    front of it.
    """
    label: Label

    def __call__(self, frame: Frame) -> Frame:
        label = self.label
        height, width = label.take.shape
        left, top = -label.offset[0], -label.offset[1]
        frame = frame.with_room(left=left, top=top, right=width - left, bottom=height - top)
        x, y = frame.anchor[0] + label.offset[0], frame.anchor[1] + label.offset[1]
        take = label.take & ~_solid(_kinds(frame.mask[y:y + height, x:x + width]))
        return replace(label, take=take)(frame)


def find_overlay(games: Sequence[Frame], olds: Sequence[Frame], threshold: int = THRESHOLD,
                 share: float = SHARE) -> Overlay:
    """What an old mod drew onto every frame of an animation, as an :class:`Overlay`.

    ``games`` and ``olds`` are the frames of the same sprite, frame N with
    frame N, matched at their anchors. A pixel belongs to the addition when
    it stands out (as in :func:`find_label`) in at least ``share`` of the
    frames; its colour and kind are the old frames' (the median, over the
    frames in which the game's has no picture there). Shadow the old frames
    add where the game's have nothing, in as many frames, goes along. Raises
    ValueError if nothing stands out that often.
    """
    if len(games) != len(olds) or not games:
        raise ValueError(f"{len(games)} frames of the game's against {len(olds)} of the old mod's")
    left = max(f.anchor[0] for f in olds)
    top = max(f.anchor[1] for f in olds)
    width = left + max(f.width - f.anchor[0] for f in olds)
    height = top + max(f.height - f.anchor[1] for f in olds)
    pairs = [(_window(g, left, top, width, height), _window(o, left, top, width, height))
             for g, o in zip(games, olds)]
    standing = np.zeros((height, width), np.int32)
    shadowed = np.zeros((height, width), np.int32)
    for (game_image, game_kinds), (old_image, old_kinds) in pairs:
        off = np.abs(game_image - old_image).max(axis=2)
        standing += _solid(old_kinds) & (~_solid(game_kinds) | (game_kinds != old_kinds)
                                         | (off > threshold))
        shadowed += (old_kinds == _SHADOW) & (game_kinds == _NOTHING)
    enough = share * len(pairs)
    solid_take = standing >= enough
    shadow_take = (shadowed >= enough) & ~solid_take
    if not (solid_take.any() or shadow_take.any()):
        raise ValueError(f"nothing stands out in {share:.0%} of the frames")
    take = solid_take | shadow_take
    ys, xs = np.nonzero(take)
    old_colours = np.stack([old[0][ys, xs] for _game, old in pairs]).astype(np.float32)
    old_kinds = np.stack([old[1][ys, xs] for _game, old in pairs])
    game_solid = np.stack([_solid(game[1][ys, xs]) for game, _old in pairs])
    is_solid = solid_take[ys, xs]
    # the frames that show the addition's own colour at a pixel: where the game has no picture
    showing = np.where(is_solid, _solid(old_kinds) & ~game_solid, old_kinds == _SHADOW)
    always_under = is_solid & ~showing.any(axis=0)
    showing[:, always_under] = _solid(old_kinds[:, always_under])
    colours = np.nanmedian(np.where(showing[..., np.newaxis], old_colours, np.nan), axis=0)
    players = ((old_kinds == _PLAYER) & showing).sum(axis=0)
    image = np.zeros((height, width, 3), np.int16)
    kinds = np.full((height, width), _NOTHING, np.uint8)
    image[ys, xs] = np.rint(colours).astype(np.int16)
    kinds[ys, xs] = np.where(is_solid, np.where(players * 2 > showing.sum(axis=0), _PLAYER, _NORMAL),
                             _SHADOW)
    rows, columns = np.nonzero(take)
    box = (slice(rows.min(), rows.max() + 1), slice(columns.min(), columns.max() + 1))
    picture = np.full((height, width, 3), MAGENTA, np.uint8)
    mask = np.full((height, width, 3), MASK_EMPTY, np.uint8)
    picture[take] = image[take].clip(0, 255).astype(np.uint8)
    for kind, colour in ((_NORMAL, MASK_NORMAL), (_PLAYER, MASK_PLAYER), (_SHADOW, MASK_SHADOW)):
        mask[take & (kinds == kind)] = colour
    label = Label((int(columns.min() - left), int(rows.min() - top)), picture[box].copy(),
                  mask[box].copy(), take[box].copy())
    return Overlay(label)


@dataclass(frozen=True)
class Labels:
    """Frame operation: frame N of the sprite gets label N (None: that frame gets none).

    A sprite whose frames each have a label of their own - the three stages of
    a foundation. The pipeline hands it the frame's number (``numbered``).
    """
    labels: Tuple[Optional[Label], ...]
    numbered = True

    def __call__(self, frame: Frame, index: int) -> Frame:
        if index >= len(self.labels):
            raise ValueError(f"there is no label for frame {index + 1}: only "
                             f"{len(self.labels)} were found")
        label = self.labels[index]
        return frame if label is None else label(frame)
