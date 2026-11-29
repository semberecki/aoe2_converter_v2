"""The player ring: a ring of the player's colour on the ground, behind the unit."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from helpers import is_colour
from mandala import PlayerRing, run, sld
from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW, Frame
from mandala.player_ring import PLAYER_BLUE
from mandala.range_ring import ring_pixels, ring_reach

try:
    smxconv = sld._smxconv()
except sld.ConverterNotFound:
    smxconv = None


def chicken():
    """A frame of 40 x 24 with the anchor at 20,16: a unit above the anchor that
    the ring's far side runs behind, a patch of player colour in it, and a
    shadow to the left that the ring crosses."""
    image = np.full((24, 40, 3), MAGENTA, np.uint8)
    mask = np.full((24, 40, 3), MASK_EMPTY, np.uint8)
    rows, columns = np.mgrid[0:24, 0:40]
    image[0:13, 14:27] = np.stack([rows * 7 + 1, columns * 3 + 1, rows + columns + 1],
                                  axis=2)[0:13, 14:27]
    mask[0:13, 14:27] = MASK_NORMAL
    mask[4:9, 18:23] = MASK_PLAYER
    image[14:24, 0:20] = (60, 0, 60)
    mask[14:24, 0:20] = MASK_SHADOW
    return Frame(image, mask, (20, 16))


class PlayerRingTests(unittest.TestCase):
    def test_the_ring_is_the_old_tools_chicken_ring(self):
        # 0.15 tiles, 3 pixels wide: 22 pixels to the left of the anchor and
        # 21 to the right of it, 12 above it and 11 below - the old ring's left
        # half to the pixel (the old one lay a pixel further to the right and
        # 2 lower at the top, where the chicken hides most of it)
        ring = ring_pixels(0.15, 3.0, 0)
        reach_x, reach_y = ring_reach(0.15, 3.0, 0)
        rows, columns = np.nonzero(ring)
        self.assertEqual((columns.min() - reach_x, columns.max() - reach_x), (-22, 21))
        self.assertEqual((rows.min() - reach_y, rows.max() - reach_y), (-12, 11))

    def test_ring_lies_on_the_ground_around_the_anchor_behind_the_unit(self):
        before = chicken()
        after = PlayerRing()(before)
        # 24 pixels to either side of the anchor and 14 above and below it: 4
        # more on the left and on the right, 6 at the bottom
        self.assertEqual((after.width, after.height, after.anchor), (48, 30, (24, 16)))
        reach_x, reach_y = ring_reach(0.15, 3.0, 0)
        ring = np.zeros((30, 48), bool)
        ring[16 - reach_y:16 + reach_y, 24 - reach_x:24 + reach_x] = ring_pixels(0.15, 3.0, 0)
        was = before.padded(left=4, right=4, bottom=6)
        unit = is_colour(was.mask, MASK_NORMAL) | is_colour(was.mask, MASK_PLAYER)
        shadow = is_colour(was.mask, MASK_SHADOW)
        # the test means something: the ring runs behind the unit and over the shadow
        self.assertTrue((ring & unit).any() and (ring & shadow).any() and (ring & ~unit).any())
        drawn = ring & ~unit
        np.testing.assert_array_equal(is_colour(after.image, PLAYER_BLUE), drawn)
        np.testing.assert_array_equal(is_colour(after.mask, MASK_PLAYER),
                                      drawn | is_colour(was.mask, MASK_PLAYER))
        # everything else is as it was: the unit, the rest of the shadow, the ground
        np.testing.assert_array_equal(after.image[~drawn], was.image[~drawn])
        np.testing.assert_array_equal(after.mask[~drawn], was.mask[~drawn])

    def test_on_empty_ground_the_whole_ring_is_drawn(self):
        empty = Frame(np.full((8, 8, 3), MAGENTA, np.uint8),
                      np.full((8, 8, 3), MASK_EMPTY, np.uint8), (4, 4))
        after = PlayerRing(tiles=1, width=2)(empty)
        reach_x, reach_y = ring_reach(1, 2, 0)
        x, y = after.anchor
        around = (slice(y - reach_y, y + reach_y), slice(x - reach_x, x + reach_x))
        ring = np.zeros((after.height, after.width), bool)
        ring[around] = ring_pixels(1, 2, 0)
        np.testing.assert_array_equal(is_colour(after.image, PLAYER_BLUE), ring)
        np.testing.assert_array_equal(is_colour(after.mask, MASK_PLAYER), ring)
        self.assertTrue(is_colour(after.mask, MASK_EMPTY)[~ring].all())

    def test_nonsense_is_refused(self):
        for tiles, width in ((0, 3), (-1, 3), (0.15, 0)):
            with self.assertRaises(ValueError):
                PlayerRing(tiles, width)


@unittest.skipUnless(smxconv is not None, "the smx-converter was not found")
class PlayerRingSldTests(unittest.TestCase):
    """SLD -> pictures -> ring -> SLD: the unit comes back exactly, the ring is
    the player's colour at full strength."""

    def test_from_sld_to_sld(self):
        from test_sld_steps import write_unit

        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "unit.sld"
            write_unit(source)
            lines = []
            result = run(source, Path(temp) / "out", [PlayerRing()], to_sld=True,
                         log=lines.append)
            was, now = smxconv.read_sprite(source), smxconv.read_sprite(result.sld)
        self.assertTrue(any("taken unchanged" in line for line in lines), lines)
        self.assertEqual(len(now.frames), len(was.frames))
        reach_x, reach_y = ring_reach(0.15, 3.0, 0)
        ring = np.zeros((CANVAS, CANVAS), bool)
        ring[MIDDLE - reach_y:MIDDLE + reach_y,
             MIDDLE - reach_x:MIDDLE + reach_x] = ring_pixels(0.15, 3.0, 0)
        for old, new in zip(was.frames, now.frames):
            unit = on_canvas(old.alpha, old)
            drawn = ring & ~unit
            self.assertTrue((ring & unit).any() and drawn.any())
            # the unit, in every layer: exact, but for the SLD blocks it shares
            # with the ring, which are packed anew (an SLD keeps 5 or 6 bits of
            # each colour there)
            np.testing.assert_array_equal(on_canvas(new.alpha, new) & unit, unit)
            shared = unit & blocks_of(drawn, new)
            self.assertTrue(shared.any())
            for layer, near in (("rgb", 8), ("player", 8)):
                now_layer = on_canvas(getattr(new, layer), new).astype(int)
                was_layer = on_canvas(getattr(old, layer), old).astype(int)
                np.testing.assert_array_equal(now_layer[unit & ~shared],
                                              was_layer[unit & ~shared])
                self.assertLessEqual(np.abs(now_layer - was_layer)[shared].max(), near)
            # the ring: where the unit is not, the player's colour at full strength
            np.testing.assert_array_equal(on_canvas(new.alpha, new) & ~unit, drawn)
            self.assertTrue((on_canvas(new.player, new)[drawn] == 255).all())
            # the shadow stays where the ring is not: exact, but for the blocks
            # the ring shares - there it is a level off at most on the ground,
            # and gone under the unit, where nobody sees it
            now_shadow = on_canvas(new.shadow, new).astype(int)
            was_shadow = on_canvas(old.shadow, old).astype(int)
            near_ring = blocks_of(drawn, new)
            np.testing.assert_array_equal(now_shadow[~near_ring], was_shadow[~near_ring])
            ground = near_ring & ~unit & ~drawn
            self.assertLessEqual(np.abs(now_shadow - was_shadow)[ground].max(), 1)


CANVAS, MIDDLE = 128, 64


def on_canvas(layer, frame):
    """A layer of an SLD frame on a canvas of CANVAS x CANVAS, its anchor in the middle."""
    canvas = np.zeros((CANVAS, CANVAS) + layer.shape[2:], layer.dtype)
    top, left = MIDDLE - frame.anchor_y, MIDDLE - frame.anchor_x
    canvas[top:top + layer.shape[0], left:left + layer.shape[1]] = layer
    return canvas


def blocks_of(pixels, frame):
    """The SLD blocks (4 x 4, counted from the frame's top left corner) that
    hold any of these pixels of the canvas."""
    top, left = MIDDLE - frame.anchor_y, MIDDLE - frame.anchor_x
    rows, columns = np.mgrid[0:CANVAS, 0:CANVAS]
    block = (rows - top) // 4 * CANVAS + (columns - left) // 4
    return np.isin(block, block[pixels])


if __name__ == "__main__":
    unittest.main()
