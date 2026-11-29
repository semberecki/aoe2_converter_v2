import unittest

import numpy as np

from mandala.compare import compare_frames
from mandala.frame import MAGENTA, MASK_NORMAL, Frame


def frame(width=6, height=4, anchor=(2, 1)):
    image = np.arange(height * width * 3, dtype=np.uint8).reshape(height, width, 3)
    mask = np.full((height, width, 3), MASK_NORMAL, np.uint8)
    return Frame(image, mask, anchor)


class CompareFramesTests(unittest.TestCase):
    def test_same_frames_are_identical(self):
        diff = compare_frames(1, frame(), frame())
        self.assertTrue(diff.identical)
        self.assertIsNone(diff.box)

    def test_differing_pixels_are_counted_and_located_from_the_anchor(self):
        other = frame()
        other.image[3, 5] = (1, 2, 3)
        other.mask[0, 0] = (0, 255, 0)
        diff = compare_frames(1, frame(), other)
        self.assertTrue(diff.same_layout)
        self.assertEqual((diff.image_pixels, diff.mask_pixels), (1, 1))
        self.assertEqual(diff.box, (-2, -1, 3, 2))

    def test_a_larger_canvas_with_the_same_picture_differs_in_layout_only(self):
        diff = compare_frames(1, frame(), frame().padded(left=3, top=2, right=1))
        self.assertFalse(diff.same_layout)
        self.assertTrue(diff.same_pixels)
        self.assertFalse(diff.identical)

    def with_damage(self, damage, sld_damage=None):
        plain = frame()
        return Frame(plain.image, plain.mask, plain.anchor, damage, sld_damage)

    def test_damage_masks_are_compared_too(self):
        damage = np.full((4, 6, 3), (0, 255, 255), np.uint8)
        other = damage.copy()
        other[1, 2] = other[3, 5] = (255, 255, 255)
        self.assertTrue(compare_frames(1, self.with_damage(damage), self.with_damage(damage))
                        .identical)
        diff = compare_frames(1, self.with_damage(damage), self.with_damage(other))
        self.assertFalse(diff.same_pixels)
        self.assertEqual((diff.image_pixels, diff.mask_pixels, diff.damage_pixels), (0, 0, 2))
        self.assertEqual(diff.box, (0, 0, 3, 2))
        # the SLD's damage colours count as well
        diff = compare_frames(1, self.with_damage(damage, damage), self.with_damage(other, other))
        self.assertEqual(diff.damage_pixels, 2)
        diff = compare_frames(1, self.with_damage(damage, damage), self.with_damage(damage, other))
        self.assertEqual(diff.damage_pixels, 2)

    def test_a_missing_damage_mask_is_an_empty_one(self):
        damage = np.full((4, 6, 3), MAGENTA, np.uint8)
        self.assertTrue(compare_frames(1, frame(), self.with_damage(damage)).identical)
        damage[0, :3] = (0, 255, 255)
        self.assertEqual(compare_frames(1, frame(), self.with_damage(damage)).damage_pixels, 3)
        # the SLD's damage colours stand on black
        dark = np.zeros((4, 6, 3), np.uint8)
        self.assertTrue(compare_frames(1, frame(), self.with_damage(None, dark)).identical)

    def test_damage_masks_are_laid_over_each_other_at_the_anchor(self):
        damage = np.full((4, 6, 3), (0, 255, 255), np.uint8)
        diff = compare_frames(1, self.with_damage(damage),
                              self.with_damage(damage).padded(left=3, top=2, right=1))
        self.assertFalse(diff.same_layout)
        self.assertTrue(diff.same_pixels)

    def test_frames_are_laid_over_each_other_at_the_anchor(self):
        other = frame().padded(left=3, top=2)
        other.image[2, 3] = (9, 9, 9)           # the top left pixel of the picture
        diff = compare_frames(1, frame(), other)
        self.assertFalse(diff.same_layout)
        self.assertEqual((diff.image_pixels, diff.mask_pixels), (1, 0))
        self.assertEqual(diff.box, (-2, -1, -2, -1))


if __name__ == "__main__":
    unittest.main()
