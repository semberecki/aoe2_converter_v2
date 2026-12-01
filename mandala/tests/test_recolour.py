"""Colours of an old sprite brought to the game's, and frames of several sources in one SLD.

The tests with SLD files are skipped when the smx-converter is not found.
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from mandala import sld
from mandala.recolour import ColourMatch, pixel_pairs
from test_sld_steps import smxconv, write_unit


def darker(rgb):
    """What a palette might have made of the game's colours: darker, and less blue."""
    x = rgb.astype(float)
    out = x * 0.85 - 6
    out[..., 2] -= 0.05 * x[..., 2] * x[..., 2] / 255
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


class _Frame:
    """Just what pixel_pairs and ColourMatch.frame look at."""
    def __init__(self, anchor, rgb, alpha, player=None):
        self.anchor_x, self.anchor_y = anchor
        self.rgb, self.alpha, self.player = rgb, alpha, player


class ColourMatchTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(3)
        self.game = rng.integers(40, 230, size=(5000, 3)).astype(np.uint8)
        self.old = darker(self.game)

    def test_a_smooth_change_is_undone(self):
        match = ColourMatch.learn(self.old, self.game)
        back = match.colours(self.old).astype(int)
        self.assertLess(np.abs(back - self.game).mean(), 1.0)
        self.assertLessEqual(np.abs(back - self.game).max(), 3)        # the old colours were rounded
        self.assertGreater(np.abs(self.old.astype(int) - self.game).mean(), 15)

    def test_colours_keep_their_shape_and_range(self):
        match = ColourMatch.learn(self.old, self.game)
        picture = self.old[:12].reshape(3, 4, 3)
        out = match.colours(picture)
        self.assertEqual(out.shape, (3, 4, 3))
        self.assertEqual(out.dtype, np.uint8)
        white = match.colours(np.full((1, 3), 255, np.uint8))          # beyond what it learned
        self.assertTrue(((white >= 0) & (white <= 255)).all())

    def test_learning_needs_pairs(self):
        with self.assertRaises(ValueError):
            ColourMatch.learn(self.old[:10], self.game[:11])
        with self.assertRaises(ValueError):
            ColourMatch.learn(np.zeros((0, 3)), np.zeros((0, 3)))


class PixelPairsTests(unittest.TestCase):
    def test_the_same_pixels_by_their_anchors(self):
        yy, xx = np.mgrid[0:20, 0:30]
        rgb = np.stack([xx * 8, yy * 12, xx + yy], axis=2).astype(np.uint8)
        alpha = (xx > 3) & (xx < 26) & (yy > 2) & (yy < 17)
        game = _Frame((10, 15), rgb, alpha)
        # the old frame: the same picture on a canvas 4 pixels wider on the left and
        # 2 shorter at the top, darker, with player colour in a corner
        old_rgb = np.zeros((18, 34, 3), np.uint8)
        old_rgb[:, 4:] = darker(rgb[2:])
        old_alpha = np.zeros((18, 34), bool)
        old_alpha[:, 4:] = alpha[2:]
        player = np.zeros((18, 34), np.uint8)
        player[:6, :12] = 200
        old = _Frame((14, 13), old_rgb, old_alpha, player)
        old_colours, game_colours = pixel_pairs([game], [old], [(0, 0)])
        np.testing.assert_array_equal(old_colours, darker(game_colours))  # pixel for pixel
        # inside the picture by one pixel, and a pixel away from the player colour
        usable = alpha.copy()
        usable[2:8, 0:8] = False
        inner = usable.copy()
        inner[1:] &= usable[:-1]
        inner[:-1] &= usable[1:]
        inner[:, 1:] &= usable[:, :-1]
        inner[:, :-1] &= usable[:, 1:]
        self.assertEqual(len(game_colours), inner.sum())
        self.assertEqual(len(pixel_pairs([game], [old], [(0, 0)], every=4)[0]),
                         len(range(0, inner.sum(), 4)))


@unittest.skipUnless(smxconv is not None, "the smx-converter was not found")
class FramesOfSeveralSourcesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.source = self.temp / "unit.sld"
        write_unit(self.source, shifts=(0, 5, 2))

    def test_stored_frames_come_over_and_changed_ones_are_packed(self):
        stored = sld.read_stored(self.source)
        self.assertTrue(all(f.raw is not None for f in stored))
        game = stored[0].rgb[stored[0].alpha]
        match = ColourMatch.learn(darker(game), game)
        changed = match.frame(stored[2])
        self.assertIsNone(changed.raw)
        plain = stored[2].alpha & (stored[2].player == 0)
        self.assertFalse(np.array_equal(changed.rgb[plain], stored[2].rgb[plain]))
        players = stored[2].alpha & (stored[2].player > 0)
        np.testing.assert_array_equal(changed.rgb[players], stored[2].rgb[players])
        np.testing.assert_array_equal(changed.shadow, stored[2].shadow)

        first = sld.write_frames(self.temp / "first.sld", [stored[0]])
        second = sld.write_frames(self.temp / "second.sld", [stored[1]])
        self.assertEqual(first.packed_anew + second.packed_anew, 0)
        written = sld.write_frames(self.temp / "out" / "mixed.sld", [stored[1], changed, stored[0]])
        self.assertEqual(written.frames, 3)
        # packed: the changed frame's blocks, and nothing else
        self.assertGreater(written.packed_anew, 0)
        self.assertEqual(written.packed_anew, written.blocks - first.blocks - second.blocks)
        back = smxconv.read_sprite(written.path).frames
        was = smxconv.read_sprite(self.source).frames
        for new, old in ((back[0], was[1]), (back[2], was[0])):
            old = old.cropped(align=4).padded(4)
            for layer in ("alpha", "rgb", "player", "shadow"):
                np.testing.assert_array_equal(getattr(new, layer), getattr(old, layer), layer)
        self.assertEqual((back[1].anchor_x, back[1].anchor_y),
                         (stored[2].anchor_x, stored[2].anchor_y))

    def test_nothing_existing_is_replaced_unasked(self):
        stored = sld.read_stored(self.source)
        target = self.temp / "unit2.sld"
        sld.write_frames(target, stored[:1])
        with self.assertRaises(FileExistsError):
            sld.write_frames(target, stored)
        self.assertEqual(sld.frame_count(target), 1)
        sld.write_frames(target, stored, overwrite=True)
        self.assertEqual(sld.frame_count(target), 3)
        with self.assertRaises(ValueError):
            sld.write_frames(self.temp / "none.sld", [])
        with self.assertRaises(ValueError):
            sld.write_frames(self.temp / "unit.slx", stored)
        with self.assertRaises(sld.SldError):
            sld.read_stored(self.temp / "missing.sld")


if __name__ == "__main__":
    unittest.main()
