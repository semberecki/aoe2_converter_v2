"""Colours of an old sprite brought to those of the game's current one.

An old mod's SMX holds its pictures in a palette of 256 colours. Where it shows
frames the game also has (an animal's own death, before the mod's last frame),
the same pixels can be compared: the 2022 Villager Event mods' animals are 11
to 19 colour levels darker than the game's SLD files show them today, and have
about 560 colours where the game has tens of thousands.

:class:`ColourMatch` is learned from such pairs of pixels and applied to what
only the mod has (the pot, the platter), so that it is coloured like the
game's sprites around it. It is a smooth function of the colour - a second
degree polynomial in red, green and blue - so it corrects how light and how
warm the palette's colours are; the detail the palette lost does not come
back. Tried on the mods' twelve animals, each left out of the learning in
turn, it brings the mean difference to the game's pixels from 11.5 to 7.8.

Only plain pixels are learned from and changed: player colour pixels and the
shadow stay as they are (the shadows of the mods' animals are as dark as the
game's).
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Iterable, List, Optional, Sequence, Tuple

import numpy as np


def _terms(rgb: np.ndarray) -> np.ndarray:
    """(n, 3) colours -> (n, 10): r, g, b, r², g², b², rg, rb, gb, 1 (colours as 0..1)."""
    x = rgb.astype(float) / 255
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    return np.stack([r, g, b, r * r, g * g, b * b, r * g, r * b, g * b, np.ones(len(x))], axis=1)


@dataclass(frozen=True)
class ColourMatch:
    """old colour -> the game's colour, as learned by :meth:`learn`."""
    weights: np.ndarray                     # (10, 3)

    @classmethod
    def learn(cls, old: np.ndarray, game: np.ndarray) -> "ColourMatch":
        """From (n, 3) colours of the same pixels: the old sprite's and the game's."""
        old, game = np.asarray(old), np.asarray(game)
        if old.shape != game.shape or old.ndim != 2 or old.shape[1] != 3 or not len(old):
            raise ValueError("learning needs the same number of old and game colours, (n, 3) each")
        weights, *_ = np.linalg.lstsq(_terms(old), game.astype(float), rcond=None)
        return cls(weights)

    def colours(self, rgb: np.ndarray) -> np.ndarray:
        """(..., 3) uint8 colours as the game would have them."""
        rgb = np.asarray(rgb)
        flat = rgb.reshape(-1, 3)
        out = np.clip(_terms(flat) @ self.weights + 0.5, 0, 255).astype(np.uint8)
        return out.reshape(rgb.shape)

    def frame(self, frame):
        """A copy of a converter frame with its plain pixels recoloured.

        Player colour pixels, shadow and outline are left as they are. The copy
        carries no stored blocks (``raw``), so it is packed anew when written.
        """
        plain = frame.alpha.copy()
        if frame.player is not None:
            plain &= frame.player == 0
        rgb = frame.rgb.copy()
        rgb[plain] = self.colours(frame.rgb[plain])
        return replace(frame, rgb=rgb, raw=None)


def pixel_pairs(game_frames: Sequence, old_frames: Sequence,
                pairs: Iterable[Tuple[int, int]], every: int = 1) -> Tuple[np.ndarray, np.ndarray]:
    """The colours of the same pixels in frames that show the same picture.

    ``pairs`` lists (game frame, old frame) numbers. The frames are laid on
    each other by their anchors; a pixel counts when it belongs to the picture
    in both, is not player coloured in either, and so are its four neighbours
    (the edges of a picture are mixed with what lies behind it). ``every``
    keeps every n-th pixel. Returns (old colours, game colours), (n, 3) each.
    """
    old_out: List[np.ndarray] = []
    game_out: List[np.ndarray] = []
    for g, o in pairs:
        game, old = game_frames[g], old_frames[o]
        layers = _laid_together(game, old)
        if layers is None:
            continue
        g_alpha, g_rgb, g_player, o_alpha, o_rgb, o_player = layers
        both = g_alpha & o_alpha & (g_player == 0) & (o_player == 0)
        inner = both.copy()
        inner[1:] &= both[:-1]
        inner[:-1] &= both[1:]
        inner[:, 1:] &= both[:, :-1]
        inner[:, :-1] &= both[:, 1:]
        old_out.append(o_rgb[inner][::every])
        game_out.append(g_rgb[inner][::every])
    if not old_out:
        return np.zeros((0, 3), np.uint8), np.zeros((0, 3), np.uint8)
    return np.concatenate(old_out), np.concatenate(game_out)


def _laid_together(a, b) -> Optional[tuple]:
    """Both frames' picture, colour and player layers on one canvas, by their anchors."""
    left = min(-a.anchor_x, -b.anchor_x)
    top = min(-a.anchor_y, -b.anchor_y)
    right = max(a.alpha.shape[1] - a.anchor_x, b.alpha.shape[1] - b.anchor_x)
    bottom = max(a.alpha.shape[0] - a.anchor_y, b.alpha.shape[0] - b.anchor_y)
    if right <= left or bottom <= top:
        return None
    out = []
    for frame in (a, b):
        h, w = frame.alpha.shape
        x, y = -left - frame.anchor_x, -top - frame.anchor_y
        place = (slice(y, y + h), slice(x, x + w))
        alpha = np.zeros((bottom - top, right - left), bool)
        rgb = np.zeros((bottom - top, right - left, 3), np.uint8)
        player = np.zeros((bottom - top, right - left), np.uint8)
        alpha[place] = frame.alpha
        rgb[place] = frame.rgb
        if frame.player is not None:
            player[place] = frame.player
        out += [alpha, rgb, player]
    return tuple(out)
