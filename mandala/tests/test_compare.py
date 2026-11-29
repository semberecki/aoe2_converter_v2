import unittest

import numpy as np

from mandala.compare import compare_frames
from mandala.frame import MASK_NORMAL, Frame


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

    def test_frames_are_laid_over_each_other_at_the_anchor(self):
        other = frame().padded(left=3, top=2)
        other.image[2, 3] = (9, 9, 9)           # the top left pixel of the picture
        diff = compare_frames(1, frame(), other)
        self.assertFalse(diff.same_layout)
        self.assertEqual((diff.image_pixels, diff.mask_pixels), (1, 0))
        self.assertEqual(diff.box, (-2, -1, -2, -1))


if __name__ == "__main__":
    unittest.main()
