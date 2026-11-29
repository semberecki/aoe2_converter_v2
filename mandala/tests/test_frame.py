import unittest

import numpy as np

from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, Frame, shadow_colour


def small_frame(width=6, height=4, anchor=(2, 1)):
    image = np.arange(height * width * 3, dtype=np.uint8).reshape(height, width, 3)
    mask = np.full((height, width, 3), MASK_NORMAL, np.uint8)
    return Frame(image, mask, anchor)


class FrameTests(unittest.TestCase):
    def test_padding_keeps_the_picture_and_moves_the_anchor(self):
        frame = small_frame()
        padded = frame.padded(left=3, top=2, right=1, bottom=5)
        self.assertEqual((padded.width, padded.height), (10, 11))
        self.assertEqual(padded.anchor, (5, 3))
        np.testing.assert_array_equal(padded.image[2:6, 3:9], frame.image)
        np.testing.assert_array_equal(padded.mask[2:6, 3:9], frame.mask)
        outside = np.ones((11, 10), bool)
        outside[2:6, 3:9] = False
        self.assertTrue((padded.image[outside] == MAGENTA).all())
        self.assertTrue((padded.mask[outside] == MASK_EMPTY).all())

    def test_padding_takes_the_damage_masks_along(self):
        frame = small_frame()
        damage = np.full((4, 6, 3), (0, 255, 255), np.uint8)
        sld_damage = np.full((4, 6, 3), (90, 80, 70), np.uint8)
        padded = Frame(frame.image, frame.mask, frame.anchor, damage, sld_damage).padded(
            left=3, top=2, right=1, bottom=5)
        outside = np.ones((11, 10), bool)
        outside[2:6, 3:9] = False
        np.testing.assert_array_equal(padded.damage[2:6, 3:9], damage)
        self.assertTrue((padded.damage[outside] == MAGENTA).all())
        np.testing.assert_array_equal(padded.sld_damage[2:6, 3:9], sld_damage)
        self.assertTrue((padded.sld_damage[outside] == (0, 0, 0)).all())
        # a frame without them stays without them
        self.assertIsNone(frame.padded(left=3).damage)
        self.assertIsNone(frame.padded(left=3).sld_damage)

    def test_drawing_keeps_everything_but_picture_and_mask(self):
        frame = small_frame()
        damage = np.zeros((4, 6, 3), np.uint8)
        drawn = Frame(frame.image, frame.mask, frame.anchor, damage).drawn(frame.mask, frame.image)
        self.assertIs(drawn.image, frame.mask)
        self.assertIs(drawn.mask, frame.image)
        self.assertIs(drawn.damage, damage)
        self.assertEqual(drawn.anchor, frame.anchor)

    def test_no_padding_returns_the_frame_itself(self):
        frame = small_frame()
        self.assertIs(frame.padded(), frame)

    def test_with_room_grows_only_where_needed(self):
        frame = small_frame(width=6, height=4, anchor=(2, 1))
        grown = frame.with_room(left=5, top=1, right=3, bottom=10, grid=1)
        # left: 5 - 2 = 3 more; top: enough; right: 2 + 3 - 6 < 0; bottom: 1 + 10 - 4 = 7 more
        self.assertEqual((grown.width, grown.height), (9, 11))
        self.assertEqual(grown.anchor, (5, 1))
        np.testing.assert_array_equal(grown.image[0:4, 3:9], frame.image)

    def test_with_room_moves_the_picture_by_whole_sld_blocks(self):
        frame = small_frame(width=6, height=4, anchor=(2, 1))
        grown = frame.with_room(left=5, top=10, right=3, bottom=10)
        # left: 3 more are needed, 4 are added; top: 9 are needed, 12 are added;
        # right and bottom grow by exactly what is missing
        self.assertEqual(grown.anchor, (2 + 4, 1 + 12))
        self.assertEqual((grown.width, grown.height), (4 + 6, 12 + 4 + 7))
        np.testing.assert_array_equal(grown.image[12:16, 4:10], frame.image)
        # nothing is added where there is room already
        self.assertIs(frame.with_room(left=2, top=1, right=4, bottom=3), frame)

    def test_image_and_mask_must_have_the_same_size(self):
        with self.assertRaises(ValueError):
            Frame(np.zeros((4, 6, 3), np.uint8), np.zeros((4, 5, 3), np.uint8), (0, 0))

    def test_damage_masks_must_have_the_size_of_the_image(self):
        picture, other = np.zeros((4, 6, 3), np.uint8), np.zeros((4, 5, 3), np.uint8)
        with self.assertRaises(ValueError):
            Frame(picture, picture, (0, 0), other)
        with self.assertRaises(ValueError):
            Frame(picture, picture, (0, 0), picture, other)

    def test_shadow_colour(self):
        self.assertEqual(shadow_colour(255), (0, 0, 0))
        self.assertEqual(shadow_colour(0), MAGENTA)
        self.assertEqual(shadow_colour(51), (204, 0, 204))
        with self.assertRaises(ValueError):
            shadow_colour(256)


if __name__ == "__main__":
    unittest.main()
