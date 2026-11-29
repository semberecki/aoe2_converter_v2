"""The ground as the game's camera shows it.

A tile is a square on the ground and a diamond on screen, twice as wide as it
is high. Places on the ground are given in tiles as ``(se, sw)``: ``se`` counts
towards the lower right of the screen, ``sw`` towards the lower left.
"""
from __future__ import annotations

from typing import Tuple

# Size of one terrain tile on screen, for the game's "x2" (UHD) graphics.
TILE_WIDTH = 192
TILE_HEIGHT = 96


def on_screen(se: float, sw: float) -> Tuple[float, float]:
    """Where a place on the ground is on screen: (x, y) in pixels from where (0, 0) is."""
    return (se - sw) * TILE_WIDTH / 2, (se + sw) * TILE_HEIGHT / 2
