"""The tile shadow: the tiles around the anchor darkened on the ground, not over the object."""
import unittest

import numpy as np

from helpers import is_colour
from mandala import EachFrame, Moved, ShadowStrength, TileShadow
from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW, Frame
from mandala.tile_shadow import tile_pixels, tile_reach


def bush():
    """A frame of 40 x 30 with the anchor at 20,20: an object above the anchor
    with a patch of player colour, a dark shadow to its left and a light one to
    its right."""
    image = np.full((30, 40, 3), MAGENTA, np.uint8)
    mask = np.full((30, 40, 3), MASK_EMPTY, np.uint8)
    image[4:20, 12:28] = (30, 90, 20)
    mask[4:20, 12:28] = MASK_NORMAL
    mask[8:12, 18:22] = MASK_PLAYER
    image[16:26, 0:12] = (100, 0, 100)          # darkness 155
    mask[16:26, 0:12] = MASK_SHADOW
    image[16:26, 28:40] = (240, 0, 240)         # darkness 15
    mask[16:26, 28:40] = MASK_SHADOW
    return Frame(image, mask, (20, 20))


class TilePixelsTests(unittest.TestCase):
    def test_one_tile_is_the_old_tools_diamond(self):
        # 96 rows around the anchor: 2 pixels wide at the top and the bottom,
        # 190 in the two middle rows, 4 more with every row towards the middle
        pixels = tile_pixels(1)
        self.assertEqual(pixels.shape, (96, 192))
        widths = pixels.sum(axis=1)
        self.assertEqual(list(widths[:3]), [2, 6, 10])
        self.assertEqual(list(widths[46:50]), [186, 190, 190, 186])
        self.assertEqual(pixels.sum(), 192 * 96 // 2)
        np.testing.assert_array_equal(pixels, pixels[::-1])
        np.testing.assert_array_equal(pixels, pixels[:, ::-1])
        # the anchor's row runs from 95 pixels left of the anchor to 94 right of it
        columns = np.nonzero(pixels[48])[0]
        self.assertEqual((columns.min() - 96, columns.max() - 96), (-95, 94))

    def test_larger_and_smaller_tiles(self):
        self.assertEqual(tile_reach(2), (192, 96))
        self.assertEqual(tile_pixels(2).sum(), 384 * 192 // 2)
        self.assertEqual(tile_reach(0.5), (48, 24))


class TileShadowTests(unittest.TestCase):
    def test_shadow_on_the_ground_around_the_object(self):
        before = bush()
        after = TileShadow()(before)
        # 96 pixels to either side of the anchor and 48 above and below it; on
        # the left and on top by whole blocks of 4
        self.assertEqual(after.anchor, (96, 48))
        self.assertEqual((after.width, after.height), (192, 96))
        was = before.padded(left=76, top=28, right=76, bottom=38)
        self.assertEqual(was.anchor, after.anchor)
        tile = tile_pixels(1)
        empty = is_colour(was.mask, MASK_EMPTY)
        shadow = is_colour(was.mask, MASK_SHADOW)
        # empty ground in the tile: the shadow, darkness 45
        drawn = tile & empty
        self.assertTrue(is_colour(after.image, (210, 0, 210))[drawn].all())
        self.assertTrue(is_colour(after.mask, MASK_SHADOW)[drawn].all())
        # through a shadow: the darker one stays
        dark = tile & shadow & (was.image[..., 0] == 100)
        light = tile & shadow & (was.image[..., 0] == 240)
        self.assertTrue(dark.any() and light.any())
        self.assertTrue(is_colour(after.image, (100, 0, 100))[dark].all())
        self.assertTrue(is_colour(after.image, (210, 0, 210))[light].all())
        # everything else as it was: the object, its player colour, the ground outside
        changed = drawn | light
        np.testing.assert_array_equal(after.image[~changed], was.image[~changed])
        np.testing.assert_array_equal(after.mask[~drawn], was.mask[~drawn])

    def test_darkness(self):
        empty = Frame(np.full((8, 8, 3), MAGENTA, np.uint8),
                      np.full((8, 8, 3), MASK_EMPTY, np.uint8), (4, 4))
        after = TileShadow(darkness=255)(empty)
        np.testing.assert_array_equal(is_colour(after.image, (0, 0, 0)), tile_pixels(1))

    def test_nonsense_is_refused(self):
        for size, darkness in ((0, 45), (-1, 45), (1, 256), (1, -1), (0.1, 45)):
            with self.assertRaises(ValueError):
                TileShadow(size, darkness)

    def test_over_the_objects_own_shadow(self):
        before = bush()
        after = TileShadow(darkness=60, over=True)(before)
        dx, dy = after.anchor[0] - 20, after.anchor[1] - 20
        # the dark shadow: 155 and 60 over each other, 255 - 100 * 195 / 255 = 179
        self.assertTrue(is_colour(after.image[dy + 16:dy + 26, dx + 4:dx + 12], (76, 0, 76)).all())
        # the light one: 15 and 60, darker than either
        self.assertTrue(is_colour(after.image[dy + 20:dy + 26, dx + 28:dx + 34], (184, 0, 184)).all())
        # the ground: as without
        self.assertTrue(is_colour(after.image[dy + 20:dy + 21, dx - 10:dx], (195, 0, 195)).all())


class ShadowStrengthTests(unittest.TestCase):
    def test_lighter_and_darker(self):
        before = bush()
        third = ShadowStrength(1 / 3)(before)
        self.assertTrue(is_colour(third.image[16:26, 0:12], (203, 0, 203)).all())     # 155 / 3
        self.assertTrue(is_colour(third.image[16:26, 28:40], (250, 0, 250)).all())    # 15 / 3
        np.testing.assert_array_equal(third.mask, before.mask)
        np.testing.assert_array_equal(third.image[4:20, 12:28], before.image[4:20, 12:28])
        twice = ShadowStrength(2)(before)
        self.assertTrue(is_colour(twice.image[16:26, 0:12], (0, 0, 0)).all())         # at most black
        with self.assertRaises(ValueError):
            ShadowStrength(-1)


class MovedAndEachFrameTests(unittest.TestCase):
    def test_moved_around_the_anchor(self):
        before = bush()
        after = Moved(right=5, down=-3)(before)
        self.assertEqual(after.anchor, (15, 23))
        np.testing.assert_array_equal(after.image, before.image)

    def test_every_frame_its_own(self):
        each = EachFrame(((Moved(1, 0),), (), (Moved(0, 2), ShadowStrength(0))))
        frames = [each(bush(), index) for index in range(3)]
        self.assertEqual([f.anchor for f in frames], [(19, 20), (20, 20), (20, 18)])
        self.assertTrue(is_colour(frames[2].image[16:26, 0:12], (255, 0, 255)).all())
        with self.assertRaises(ValueError):
            each(bush(), 3)


if __name__ == "__main__":
    unittest.main()
