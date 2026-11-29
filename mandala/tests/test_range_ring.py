import hashlib
import unittest

import numpy as np

from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_SHADOW, Frame
from mandala.range_ring import RangeRing, ring_outline, ring_reach

# The 7 tile ring as the old tool drew it (checked against its mangonel output):
# number of pixels, and a fingerprint of which pixels they are.
RING_7_PIXELS = 14761
RING_7_SHA256 = "1f967ad9fa273da7f17bf0a3ebd9208fd5cb1d8a770ce0115d8bcf37106d5384"


def sprite(width=208, height=144, anchor=(128, 108)):
    """A frame the size of a mangonel frame, filled with a recognisable pattern (no black)."""
    rows, columns = np.mgrid[0:height, 0:width]
    image = np.stack([rows % 250 + 1, columns % 240 + 1, (rows + columns) % 238 + 1],
                     axis=2).astype(np.uint8)
    mask = np.full((height, width, 3), MASK_NORMAL, np.uint8)
    return Frame(image, mask, anchor)


def is_colour(picture, colour):
    return (picture == colour).all(axis=2)


class RangeRingTests(unittest.TestCase):
    def test_canvas_is_centred_on_the_anchor(self):
        result = RangeRing(7)(sprite())
        self.assertEqual(ring_reach(7), (1050, 527))
        self.assertEqual((result.width, result.height), (2100, 1054))
        self.assertEqual(result.anchor, (1050, 527))

    def test_sprite_is_kept_unchanged(self):
        frame = sprite()
        result = RangeRing(7)(frame)
        left, top = result.anchor[0] - frame.anchor[0], result.anchor[1] - frame.anchor[1]
        rows, columns = slice(top, top + frame.height), slice(left, left + frame.width)
        np.testing.assert_array_equal(result.image[rows, columns], frame.image)
        np.testing.assert_array_equal(result.mask[rows, columns], frame.mask)

    def test_ring_is_a_black_shadow_and_the_rest_is_empty(self):
        frame = sprite()
        result = RangeRing(7)(frame)
        ring = is_colour(result.mask, MASK_SHADOW)
        np.testing.assert_array_equal(is_colour(result.image, (0, 0, 0)), ring)
        left, top = result.anchor[0] - frame.anchor[0], result.anchor[1] - frame.anchor[1]
        rest = ~ring
        rest[top:top + frame.height, left:left + frame.width] = False
        self.assertTrue((result.image[rest] == MAGENTA).all())
        self.assertTrue((result.mask[rest] == MASK_EMPTY).all())

    def test_ring_pixels_are_those_of_the_old_tool(self):
        ring = is_colour(RangeRing(7)(sprite()).mask, MASK_SHADOW)
        self.assertEqual(int(ring.sum()), RING_7_PIXELS)
        self.assertEqual(hashlib.sha256(np.packbits(ring).tobytes()).hexdigest(), RING_7_SHA256)

    def test_ring_does_not_depend_on_the_sprite(self):
        one = RangeRing(7)(sprite())
        other = RangeRing(7)(sprite(width=164, height=140, anchor=(92, 100)))
        np.testing.assert_array_equal(is_colour(one.mask, MASK_SHADOW),
                                      is_colour(other.mask, MASK_SHADOW))

    def test_ring_stays_inside_the_canvas_with_a_margin(self):
        for tiles in (1, 3, 7, 9):
            result = RangeRing(tiles)(sprite())
            rows, columns = np.nonzero(is_colour(result.mask, MASK_SHADOW))
            self.assertGreater(rows.min(), 0, tiles)
            self.assertGreater(columns.min(), 0, tiles)
            self.assertLess(rows.max(), result.height - 1, tiles)
            self.assertLess(columns.max(), result.width - 1, tiles)

    def test_a_canvas_that_is_already_large_enough_is_not_changed(self):
        frame = sprite(width=3000, height=2000, anchor=(1400, 900))
        result = RangeRing(7)(frame)
        self.assertEqual((result.width, result.height), (3000, 2000))
        self.assertEqual(result.anchor, (1400, 900))
        # same ring, at the anchor's place
        small = is_colour(RangeRing(7)(sprite()).mask, MASK_SHADOW)
        ring = is_colour(result.mask, MASK_SHADOW)
        np.testing.assert_array_equal(ring[900 - 527:900 + 527, 1400 - 1050:1400 + 1050], small)
        self.assertEqual(int(ring.sum()), RING_7_PIXELS)

    def test_darkness_sets_the_shadow_colour(self):
        result = RangeRing(7, darkness=51)(sprite())
        ring = is_colour(result.mask, MASK_SHADOW)
        self.assertTrue((result.image[ring] == (204, 0, 204)).all())

    def test_arcs_meet_the_edges_at_a_whole_number_of_tiles(self):
        outline = ring_outline((1050, 527), 7)
        self.assertEqual(len(outline.arcs), 4)
        self.assertEqual(len(outline.edges), 4)
        # north-east edge: from 7 tiles past the top corner to 7 tiles past the right corner
        self.assertEqual(outline.edges[3], ((1050 + 672, 527 - 48 - 336), (1050 + 96 + 672, 527 - 336)))

    def test_bad_arguments_are_rejected(self):
        with self.assertRaises(ValueError):
            RangeRing(0)
        with self.assertRaises(ValueError):
            RangeRing(7, darkness=300)


if __name__ == "__main__":
    unittest.main()
