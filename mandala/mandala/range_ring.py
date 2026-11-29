"""Range indicator: a ring on the ground around a unit showing how far it shoots.

Range counts from the edge of the tile the unit stands on, so the ring is the
outline of everything within ``tiles`` tiles of that tile: a square with
rounded corners on the ground, which the game's camera shows as a diamond with
elliptical corners. It is drawn from four arcs, one around each corner of the
unit's tile, joined by four straight edges::

                  north arc
          NW edge     .     NE edge
                   .  N  .
      west arc  .  W     E  .  east arc
                   .  S  .
          SW edge     .     SE edge
                  south arc

The ring is drawn as a shadow: a darkened pixel in the picture, red in the
data mask.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw

from .frame import MASK_SHADOW, Colour, Frame, shadow_colour

# Size of one terrain tile on screen, for the game's "x2" (UHD) graphics.
TILE_WIDTH = 192
TILE_HEIGHT = 96

ARC_WIDTH = 3           # stroke of the corner arcs, in pixels
EDGE_WIDTH = 4          # stroke of the straight edges
STROKE_MARGIN = 4       # room the canvas keeps beyond the ring for the stroke

# Pixel corrections carried over unchanged from the old tool, which moved these
# pieces of the ring by hand. They are needed for output identical to the old
# tool's; nothing else in this module depends on them.
_ARC_SHIFT: Dict[str, Tuple[int, int]] = {"east": (1, 1), "south": (1, 1)}
_EDGE_SHIFT: Dict[str, Tuple[int, int]] = {"south_west": (-2, -2)}

Point = Tuple[int, int]
Box = Tuple[int, int, int, int]


@dataclass(frozen=True)
class Arc:
    box: Box            # bounding box of the full ellipse
    start: int          # degrees, clockwise from 3 o'clock
    end: int


@dataclass(frozen=True)
class RingOutline:
    arcs: Tuple[Arc, ...]
    edges: Tuple[Tuple[Point, Point], ...]


def _round(value: float) -> int:
    """Round to the nearest whole number, halves up."""
    return math.floor(value + 0.5)


def ground_radii(tiles: float) -> Tuple[float, float]:
    """Screen radii (x, y) of a circle on the ground with a radius of ``tiles`` tiles.

    A tile is 1 x 1 on the ground; its diagonal, sqrt(2) long, spans the full
    tile width on screen.
    """
    return TILE_WIDTH * tiles / math.sqrt(2), TILE_HEIGHT * tiles / math.sqrt(2)


def ring_reach(tiles: float) -> Tuple[int, int]:
    """How far the ring reaches from the anchor to the sides and up/down, stroke included."""
    radius_x, radius_y = ground_radii(tiles)
    return (_round(radius_x) + TILE_WIDTH // 2 + STROKE_MARGIN,
            _round(radius_y) + TILE_HEIGHT // 2 + STROKE_MARGIN)


def ring_outline(anchor: Point, tiles: float) -> RingOutline:
    """The ring around a unit standing at ``anchor``, in pixels of its frame."""
    x, y = anchor
    half_w, half_h = TILE_WIDTH // 2, TILE_HEIGHT // 2
    # the corners of the tile the unit stands on, and where the arc around each begins
    corners = {"east": ((x + half_w, y), -45), "south": ((x, y + half_h), 45),
               "west": ((x - half_w, y), 135), "north": ((x, y - half_h), 225)}
    radius_x, radius_y = ground_radii(tiles)
    arcs = []
    for name, ((cx, cy), start) in corners.items():
        dx, dy = _ARC_SHIFT.get(name, (0, 0))
        cx, cy = cx + dx, cy + dy
        # whole pixels: outwards on the left and top, inwards on the right and bottom
        box = (cx - math.ceil(radius_x), cy - math.ceil(radius_y),
               cx + math.floor(radius_x), cy + math.floor(radius_y))
        arcs.append(Arc(box, start, start + 90))

    # An arc ends `tiles` tiles away from its corner along a screen diagonal;
    # an edge joins the ends of two neighbouring arcs.
    run, rise = _round(tiles * half_w), _round(tiles * half_h)

    def arc_end(corner: str, side_x: int, side_y: int) -> Point:
        (cx, cy), _start = corners[corner]
        return cx + side_x * run, cy + side_y * rise

    edges = {"south_east": (arc_end("south", 1, 1), arc_end("east", 1, 1)),
             "south_west": (arc_end("west", -1, 1), arc_end("south", -1, 1)),
             "north_west": (arc_end("north", -1, -1), arc_end("west", -1, -1)),
             "north_east": (arc_end("north", 1, -1), arc_end("east", 1, -1))}
    shifted = []
    for name, (a, b) in edges.items():
        dx, dy = _EDGE_SHIFT.get(name, (0, 0))
        shifted.append(((a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)))
    return RingOutline(tuple(arcs), tuple(shifted))


def draw_ring(picture: np.ndarray, outline: RingOutline, colour: Colour) -> np.ndarray:
    """A copy of ``picture`` with the ring drawn over it."""
    canvas = Image.fromarray(picture)
    draw = ImageDraw.Draw(canvas)
    for arc in outline.arcs:
        draw.arc(arc.box, start=arc.start, end=arc.end, fill=colour, width=ARC_WIDTH)
    for edge in outline.edges:
        draw.line(edge, fill=colour, width=EDGE_WIDTH)
    return np.asarray(canvas)


@dataclass(frozen=True)
class RangeRing:
    """Frame operation: draw the range ring, growing the canvas to hold it.

    tiles      the unit's range in tiles
    darkness   how dark the ring's shadow is, 0-255 (255 = black)
    """
    tiles: float
    darkness: int = 255

    def __post_init__(self) -> None:
        if self.tiles <= 0:
            raise ValueError(f"the range must be more than 0 tiles, not {self.tiles}")
        shadow_colour(self.darkness)            # rejects a darkness out of range

    def __call__(self, frame: Frame) -> Frame:
        reach_x, reach_y = ring_reach(self.tiles)
        frame = frame.with_room(left=reach_x, top=reach_y, right=reach_x, bottom=reach_y)
        outline = ring_outline(frame.anchor, self.tiles)
        return Frame(draw_ring(frame.image, outline, shadow_colour(self.darkness)),
                     draw_ring(frame.mask, outline, MASK_SHADOW), frame.anchor)
