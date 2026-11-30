"""A sprite that another tool made lower by taking rows out of it, rebuilt from the game's SLD.

A mod like "[RoomOnFire] - Short Walls" takes a band of plain wall out of
every wall piece: in every column of a frame the pixels above the band move
down, those below stay where they are. Where a piece is broken or sloped the
column is squeezed instead, a few rows taken out here and there. Either way
every pixel of the lowered frame is a pixel of the game's frame, from the
same column and further up (or in the same place).

Such a mod is usually written back to SLD by a tool that packs every block
anew, from pictures that went through a palette or were moved by any number
of rows. An SLD keeps its pictures in blocks of 4 x 4 pixels, so a part moved
by 54 rows is regrouped into other blocks and every one of its colours
changes a little; the player colour loses its finer steps.

This module rebuilds such a frame from the game's own:

* :func:`shift_map` finds, column by column, which of the game's rows the
  lowered frame shows, by lining the two columns up (the order of the rows
  is kept, rows may be left out);
* :func:`on_block_grid` rounds how far each part moved to whole blocks
  (54 -> 56): a part moved by whole blocks is written with the game's own
  blocks, byte for byte. The wall comes out up to 2 pixels lower or higher
  than the mod drew it (or, without the rounding, at the mod's height with
  those parts packed anew - from the game's pixels);
* :func:`rebuild_frame` takes every pixel and its player colour from the
  game's frame through that map, the shadow from the lowered frame - which
  the mod cast anew for the lower wall - without what is under the wall
  (see :func:`ground_shadow`).

:func:`rebuild` does a whole SLD file.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from . import sld as sld_steps

BLOCK = 4                  # an SLD block is 4 x 4 pixels
NONE = np.iinfo(np.int32).min   # in a shift map: the lowered frame has nothing there

# A shift that this share of a frame's moved pixels have, or at least
# PLATEAU_MIN of them, is a part that moved as a whole; it is rounded to whole
# blocks, the shifts between such parts are stretched along.
PLATEAU_SHARE = 0.04
PLATEAU_MIN = 16

# The game's shadows on the ground are never darker than about 211. The Short
# Walls mod fills the whole ground under a wall with shadow 255 - hidden by an
# unbroken wall, but seen through the gaps of a damaged one and beside a wall
# under construction, as a dark rectangle - and blurs it by up to four pixels
# all round (about 228, 177, 80, 20).
FILLED = 250                # a shadow this dark is that filling
SMEAR = 4                   # how far its blur reaches, in pixels
SMOOTHING = 1.9             # over-relaxation of the smooth filling-in (1 = plain averaging)


# --------------------------------------------------------------------------
# lining the columns up
# --------------------------------------------------------------------------
def features(frame) -> np.ndarray:
    """(h, w, 4) int32 per pixel: its colour and its player colour strength."""
    rgb = frame.rgb.astype(np.int32)
    if frame.player is None:
        player = np.zeros(frame.alpha.shape + (1,), np.int32)
    else:
        player = frame.player.astype(np.int32)[..., None]
    return np.concatenate([rgb, player], axis=2)


def column_rows(game: np.ndarray, lowered: np.ndarray) -> Tuple[Optional[np.ndarray], float]:
    """Which of ``game``'s rows ``lowered`` shows: an increasing index into ``game``
    for every row of ``lowered`` (both (n, c) arrays of a column's drawn pixels,
    top first), chosen so that the summed difference is least. Also that
    difference per row. None when ``lowered`` has more rows than ``game``.
    """
    n, k = len(game), len(lowered)
    if k == 0:
        return np.zeros(0, np.int64), 0.0
    if k > n:
        return None, float("inf")
    cost = np.abs(lowered[:, None, :] - game[None, :, :]).sum(axis=2)       # (k, n)
    index = np.arange(n + 1)
    best = np.zeros(n + 1)              # rows 0..j of lowered within game rows 0..i-1
    picks = np.empty((k, n + 1), np.int32)
    take = np.empty(n + 1)
    for j in range(k):
        take[0] = np.inf
        take[1:] = best[:-1] + cost[j]
        best = np.minimum.accumulate(take)
        # where the best so far was reached; of equals, the lowest row
        picks[j] = np.maximum.accumulate(np.where(take == best, index, -1))
    rows = np.empty(k, np.int64)
    i = n
    for j in range(k - 1, -1, -1):
        rows[j] = picks[j, i] - 1
        i = rows[j]
    return rows, float(best[n]) / k


def non_increasing(values: np.ndarray) -> np.ndarray:
    """The closest sequence (least squares) that never grows: the shifts of a
    column, top first, as the parts of a lowered wall move - less further down."""
    blocks: List[List[float]] = []          # [sum, count], their means falling
    for value in values.astype(float):
        total, count = value, 1
        while blocks and blocks[-1][0] / blocks[-1][1] < total / count:
            previous_total, previous_count = blocks.pop()
            total += previous_total
            count += previous_count
        blocks.append([total, count])
    return np.concatenate([np.full(count, total / count) for total, count in blocks])


@dataclass
class ShiftMap:
    """How far down every pixel of a lowered frame lies from its place in the game's frame."""
    shift: np.ndarray               # (h, w) int32; NONE where the lowered frame has nothing
    cost: np.ndarray                # (w,) the columns' difference per pixel after lining up
    unmatched: List[int]            # columns the game's frame has too few pixels for

    def moved(self) -> np.ndarray:
        return self.shift[(self.shift != NONE) & (self.shift != 0)]


def shift_map(game, lowered) -> ShiftMap:
    """Line every column of ``lowered`` up with the same column of ``game``
    (frames of one canvas size, as the SLD reader gives them) and smooth the
    result so that, in every column, the shift never grows downwards."""
    if game.alpha.shape != lowered.alpha.shape:
        raise ValueError(f"the frames differ in size: {game.alpha.shape} and {lowered.alpha.shape}")
    height, width = lowered.alpha.shape
    shift = np.full((height, width), NONE, np.int32)
    cost = np.zeros(width)
    unmatched = []
    game_features, lowered_features = features(game), features(lowered)
    for x in np.flatnonzero(lowered.alpha.any(axis=0)):
        game_rows = np.flatnonzero(game.alpha[:, x])
        rows = np.flatnonzero(lowered.alpha[:, x])
        picked, cost[x] = column_rows(game_features[game_rows, x], lowered_features[rows, x])
        if picked is None:
            unmatched.append(int(x))
            continue
        smooth = non_increasing(rows - game_rows[picked])
        shift[rows, x] = np.floor(smooth + 0.5).astype(np.int32)
    return ShiftMap(shift, cost, unmatched)


# --------------------------------------------------------------------------
# whole blocks
# --------------------------------------------------------------------------
def on_block_grid(shift: int, large: bool) -> int:
    """``shift`` rounded to a whole number of blocks (a multiple of 4).

    Halfway (2 rows from either) a small (x1) sprite goes to the smaller
    shift - a taller wall, nothing more of it taken out than the mod did - and
    a large (x2) one to twice its x1 counterpart: 54 rows at x2 are 27 at x1,
    which become 28, so 56 at x2.
    """
    sign, value = (-1, -shift) if shift < 0 else (1, shift)
    rest = value % BLOCK
    if rest == 2:
        rounded = 2 * on_block_grid(value // 2, large=False) if large else value - 2
    elif rest == 3:
        rounded = value + 1
    else:
        rounded = value - rest
    return sign * rounded


def plateaus(shifts: np.ndarray) -> List[int]:
    """The shifts that whole parts of a frame moved by (see PLATEAU_SHARE)."""
    moved = shifts[shifts != 0]
    if moved.size == 0:
        return []
    values, counts = np.unique(moved, return_counts=True)
    enough = max(PLATEAU_MIN, PLATEAU_SHARE * moved.size)
    return [int(value) for value, count in zip(values, counts) if count >= enough]


def rounded(shift: np.ndarray, large: bool) -> Tuple[np.ndarray, Dict[int, int]]:
    """The shift map with every plateau on whole blocks and the shifts between
    two plateaus (or a plateau and no shift) stretched along. Returns it and
    how the plateaus were rounded."""
    drawn = shift != NONE
    knots = {0: 0}
    for value in plateaus(shift[drawn]):
        knots[value] = on_block_grid(value, large)
    xs = np.array(sorted(knots), dtype=float)
    ys = np.array([knots[int(v)] for v in xs], dtype=float)
    values = shift[drawn].astype(float)
    mapped = np.interp(values, xs, ys)
    mapped = np.where(values > xs[-1], values + (ys[-1] - xs[-1]), mapped)
    mapped = np.where(values < xs[0], values + (ys[0] - xs[0]), mapped)
    out = shift.copy()
    out[drawn] = np.floor(mapped + 0.5).astype(np.int32)
    return out, {value: target for value, target in knots.items() if value}


# --------------------------------------------------------------------------
# the frame rebuilt
# --------------------------------------------------------------------------
def grown(pixels: np.ndarray, by: int) -> np.ndarray:
    """A bool picture with every set pixel spread ``by`` pixels in all directions."""
    if by <= 0:
        return pixels.copy()
    height, width = pixels.shape
    padded = np.pad(pixels, by)
    out = np.zeros_like(pixels)
    for down in range(2 * by + 1):
        for right in range(2 * by + 1):
            out |= padded[down:down + height, right:right + width]
    return out


def filled_in(values: np.ndarray, missing: np.ndarray, known: np.ndarray) -> np.ndarray:
    """``values`` with the ``missing`` pixels worked out from the ``known`` ones
    around them, from the outside in: each takes the mean of its known (or
    already worked out) neighbours. A missing part with no known pixel next to
    it stays as it is."""
    values = values.astype(float).copy()
    have = known & ~missing
    todo = missing.copy()
    height, width = values.shape
    steps = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
    while todo.any():
        total = np.zeros((height, width))
        count = np.zeros((height, width))
        padded_values = np.pad(values * have, 1)
        padded_have = np.pad(have, 1)
        for down, right in steps:
            total += padded_values[1 + down:1 + down + height, 1 + right:1 + right + width]
            count += padded_have[1 + down:1 + down + height, 1 + right:1 + right + width]
        now = todo & (count > 0)
        if not now.any():
            break
        values[now] = total[now] / count[now]
        have |= now
        todo &= ~now
    return values


def smoothly_filled_in(values: np.ndarray, missing: np.ndarray, known: np.ndarray) -> np.ndarray:
    """``values`` with the ``missing`` pixels as smooth as can be between the
    ``known`` ones around them (every one the mean of its four neighbours;
    pixels neither missing nor known do not count): a shadow carried over a
    gap fades from one side of it to the other without a crease."""
    values = filled_in(values, missing, known)
    region = grown(missing, 1)
    ys, xs = np.nonzero(region)
    if ys.size == 0:
        return values
    top, bottom, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    part = np.pad(values[top:bottom, left:right], 1)
    todo = np.pad(missing[top:bottom, left:right], 1)
    counts = np.pad((known | missing)[top:bottom, left:right], 1).astype(float)
    neighbours = (counts[:-2, 1:-1] + counts[2:, 1:-1] + counts[1:-1, :-2] + counts[1:-1, 2:])
    inner = todo[1:-1, 1:-1] & (neighbours > 0)
    rows, cols = np.mgrid[0:bottom - top, 0:right - left]
    halves = [inner & ((rows + cols) % 2 == parity) for parity in (0, 1)]
    for _ in range(min(4 * max(bottom - top, right - left), 1000)):
        for half in halves:
            weighted = part * counts
            mean = (weighted[:-2, 1:-1] + weighted[2:, 1:-1] + weighted[1:-1, :-2]
                    + weighted[1:-1, 2:]) / np.maximum(neighbours, 1)
            inside = part[1:-1, 1:-1]
            inside[half] += SMOOTHING * (mean[half] - inside[half])
    values[top:bottom, left:right] = part[1:-1, 1:-1]
    return values


def ground_shadow(shadow: np.ndarray, *covered: np.ndarray) -> Tuple[np.ndarray, int]:
    """The shadow on the ground only: none under the sprite (``covered``: where
    it is drawn, in one form or another), and where the filling under a wall
    (FILLED) can be seen, it and its blur next to it replaced by the shadow of
    the ground around, carried over smoothly. Its blur in front of an unbroken
    wall stays: there it is the darker line where the wall meets the ground.
    A part that no ground reaches (the inside of a tower under construction,
    closed all round) gets no shadow.
    Also how many pixels of the filling were seen."""
    under = np.zeros(shadow.shape, bool)
    for pixels in covered:
        under |= pixels
    filled = shadow >= FILLED
    seen = filled & ~under
    lost = grown(seen, SMEAR) & grown(filled, SMEAR) & ~under
    ground = np.where(under | lost, 0, shadow).astype(float)
    if lost.any():
        ground = smoothly_filled_in(ground, lost, ~under)
    return np.clip(np.floor(ground + 0.5), 0, 255).astype(np.uint8), int(seen.sum())


@dataclass
class FrameReport:
    plateaus: Dict[int, int] = field(default_factory=dict)     # shift -> on whole blocks
    unmatched: int = 0              # columns taken over from the lowered frame as they are
    worst: float = 0.0              # largest difference per pixel of a column after lining up
    filling_seen: int = 0           # pixels of the filled shadow that showed (now none)
    moved_rows: int = 0             # largest shift in the frame, after rounding
    changed_pixels: int = 0         # pixels drawn where the lowered frame has none, or not
    # how far the pixels are from the game's pixels they show: mean difference
    # per colour channel, and of the player colour strength (0-255)
    lowered_off: float = 0.0
    lowered_player_off: float = 0.0
    rebuilt_off: float = 0.0        # filled in by rebuild(), from the file written
    rebuilt_player_off: float = 0.0


def off(frame, game, source: np.ndarray) -> Tuple[float, float]:
    """How far ``frame``'s pixels are from the game's pixels they show (``source``:
    the game's row for every pixel, -1 for none): mean difference per colour
    channel and of the player colour strength."""
    height, width = source.shape
    shown = frame.alpha & (source >= 0)
    if not shown.any():
        return 0.0, 0.0
    ys, xs = np.nonzero(shown)
    rows = source[ys, xs]
    colour = np.abs(frame.rgb[ys, xs].astype(int) - game.rgb[rows, xs].astype(int)).mean()
    mine = frame.player[ys, xs].astype(int) if frame.player is not None else 0
    theirs = game.player[rows, xs].astype(int) if game.player is not None else 0
    return float(colour), float(np.abs(mine - theirs).mean())


def rebuild_frame(game, lowered, large: bool, whole_blocks: bool = True):
    """The lowered frame made of the game's pixels. Returns (frame, raw, source,
    report): ``raw`` the blocks the SLD writer may take over, per layer (the
    game's blocks where a part moved by whole blocks, the lowered frame's
    shadow); ``source`` the game's row of every pixel (-1: none).

    With ``whole_blocks=False`` nothing is rounded: every part lies where the
    lowered frame has it, and what did not move by whole blocks is packed anew.
    """
    sld_steps._smxconv()
    from smxconv.model import Frame as SpriteFrame
    height, width = lowered.alpha.shape
    found = shift_map(game, lowered)
    if whole_blocks:
        shift, knots = rounded(found.shift, large)
    else:
        shift = found.shift
        knots = {value: value for value in plateaus(found.shift[found.shift != NONE])}

    alpha = np.zeros((height, width), bool)
    rgb = np.zeros((height, width, 3), np.uint8)
    player = np.zeros((height, width), np.uint8)
    full = np.full((height, width), NONE, np.int32)        # the shift of every output pixel
    source_rows = np.full((height, width), -1, np.int32)
    game_player = game.player if game.player is not None else np.zeros((height, width), np.uint8)
    every_row = np.arange(height)
    for x in np.flatnonzero(lowered.alpha.any(axis=0)):
        if x in found.unmatched:
            alpha[:, x] = lowered.alpha[:, x]
            rgb[:, x] = lowered.rgb[:, x]
            if lowered.player is not None:
                player[:, x] = lowered.player[:, x]
            continue
        rows = np.flatnonzero(lowered.alpha[:, x])
        moved = shift[rows, x]
        # the game's rows the lowered column runs from and to
        first, last = rows[0] - found.shift[rows[0], x], rows[-1] - found.shift[rows[-1], x]
        # every row takes the shift of the nearest drawn row at or above it
        nearest = np.clip(np.searchsorted(rows, every_row, side="right") - 1, 0, None)
        column = moved[nearest]
        source = every_row - column
        ok = (source >= max(first, 0)) & (source <= min(last, height - 1))
        ok[ok] = game.alpha[source[ok], x]
        # and only where the lowered frame draws that row of the game: where it
        # has a hole (a wall it cut away), there is one here too. Rounded, the
        # row lies a little apart from where the lowered frame has it.
        there = every_row - (column - found.shift[rows, x][nearest])
        ok &= (there >= 0) & (there < height)
        ok[ok] = lowered.alpha[there[ok], x]
        alpha[ok, x] = True
        rgb[ok, x] = game.rgb[source[ok], x]
        player[ok, x] = game_player[source[ok], x]
        full[:, x] = column
        source_rows[ok, x] = source[ok]

    drawn = found.shift != NONE
    lowered_source = np.where(drawn, np.arange(height)[:, None] - found.shift, -1)
    lowered_source = np.where((lowered_source >= 0) & (lowered_source < height), lowered_source, -1)
    report = FrameReport(plateaus=knots, unmatched=len(found.unmatched),
                         worst=float(found.cost.max()) if found.cost.size else 0.0,
                         moved_rows=int(np.abs(shift[drawn]).max()) if drawn.any() else 0,
                         changed_pixels=int((alpha != lowered.alpha).sum()))
    report.lowered_off, report.lowered_player_off = off(lowered, game, lowered_source)

    shadow = None
    if lowered.shadow is not None:
        shadow, report.filling_seen = ground_shadow(lowered.shadow, alpha, lowered.alpha)

    frame = SpriteFrame(lowered.anchor_x, lowered.anchor_y, rgb=rgb, alpha=alpha,
                        player=player if (game.player is not None or lowered.player is not None) else None,
                        shadow=shadow, flags=game.flags)
    raw = {name: shifted_blocks(game.raw[name], full, alpha)
           for name in ("main", "player") if game.raw and name in game.raw}
    if lowered.raw and "shadow" in lowered.raw:
        raw["shadow"] = lowered.raw["shadow"]
    return frame, raw, source_rows, report


def shifted_blocks(raw, full: np.ndarray, alpha: np.ndarray):
    """The game's blocks of one layer, each moved to where its part of the
    picture now lies - for the cells whose drawn pixels all moved by the same
    whole number of blocks (others: whichever; the writer takes a block over
    only where it decodes to exactly the pixels to be written)."""
    height, width = alpha.shape
    rows, cols = raw.known.shape
    drawn = np.where(alpha & (full != NONE), full, NONE).astype(np.int64)
    cells = drawn.reshape(rows, BLOCK, cols, BLOCK).max(axis=(1, 3))
    cells = np.where(cells == NONE, 0, cells)
    whole = cells % BLOCK == 0
    source = np.arange(rows)[:, None] - cells // BLOCK
    usable = whole & (source >= 0) & (source < rows)
    source = np.where(usable, source, 0)
    out = type(raw)(height, width)
    columns = np.broadcast_to(np.arange(cols)[None, :], (rows, cols))
    out.blocks[:] = raw.blocks[source, columns]
    out.known[:] = raw.known[source, columns] & usable
    return out


# --------------------------------------------------------------------------
# a whole file
# --------------------------------------------------------------------------
@dataclass
class Rebuilt:
    path: Path
    frames: List[FrameReport]
    blocks: Dict[str, Tuple[int, int]]      # per layer: (taken over, written)


def rebuild(game_sld, lowered_sld, target, large: Optional[bool] = None,
            overwrite: bool = False, whole_blocks: bool = True) -> Rebuilt:
    """Write ``target`` (an SLD): ``lowered_sld`` - the same sprite as
    ``game_sld``, lowered by another tool, frame for frame - made of
    ``game_sld``'s pixels and blocks (see the module's description).

    ``large`` says whether the sprite is the large (x2) one; by default the
    name of ``game_sld`` says it (``..._x2.sld``). ``whole_blocks=False``
    keeps every part at the height the lowered sprite has (see
    :func:`rebuild_frame`).
    """
    sld_steps._smxconv()
    from smxconv import sld as files
    from smxconv.model import Sprite
    game_sld, lowered_sld, target = Path(game_sld), Path(lowered_sld), Path(target)
    if target.exists() and not overwrite:
        raise FileExistsError(f"{target} already exists - it was not replaced.")
    if large is None:
        large = game_sld.stem.lower().endswith("_x2")
    game = files.read_sld(os.fspath(game_sld), keep_raw=True)
    lowered = files.read_sld(os.fspath(lowered_sld), keep_raw=True)
    if len(game.frames) != len(lowered.frames):
        raise ValueError(f"{game_sld.name} has {len(game.frames)} frames, "
                         f"{lowered_sld.name} {len(lowered.frames)}")
    frames, raws, sources, reports = [], [], [], []
    for old, new in zip(game.frames, lowered.frames):
        frame, raw, source, report = rebuild_frame(old, new, large, whole_blocks)
        frames.append(frame)
        raws.append(raw)
        sources.append(source)
        reports.append(report)
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    try:
        tally = files.write_sld(os.fspath(part), Sprite(frames, lowered.opacity),
                                originals=lambda index, frame: (frame, files.Original(raws[index])))
        os.replace(part, target)
    finally:
        if part.exists():
            part.unlink()
    # what the game will see: the file read back, against the game's pixels
    written = files.read_sld(os.fspath(target))
    for frame, old, source, report in zip(written.frames, game.frames, sources, reports):
        report.rebuilt_off, report.rebuilt_player_off = off(frame, old, source)
    return Rebuilt(target, reports, {name: (kept, total) for name, (kept, total) in tally.items()})
