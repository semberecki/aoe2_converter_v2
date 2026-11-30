import unittest

import numpy as np

from helpers import grown, is_colour
from mandala.frame import (MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW, Frame,
                           shadow_colour)
from mandala.scale import Scale

PLAYER_BLUE = (45, 45, 245)


def unit(width=60, height=48, anchor=(30, 40)):
    """A small unit: a disc with a patch of player colour, and a shadow to its lower right."""
    rows, columns = np.mgrid[0:height, 0:width]
    disc = (columns - 30) ** 2 + (rows - 22) ** 2 < 14 ** 2
    patch = disc & (columns < 24)
    shade = ~disc & ((columns - 38) ** 2 / 18 ** 2 + (rows - 34) ** 2 / 8 ** 2 < 1)
    image = np.full((height, width, 3), MAGENTA, np.uint8)
    image[disc] = (180, 120, 60)
    image[patch] = PLAYER_BLUE
    image[shade] = shadow_colour(200)
    mask = np.full((height, width, 3), MASK_EMPTY, np.uint8)
    mask[disc] = MASK_NORMAL
    mask[patch] = MASK_PLAYER
    mask[shade] = MASK_SHADOW
    return Frame(image, mask, anchor)


def centre(pixels, frame):
    """The middle of some pixels, measured from the frame's anchor."""
    rows, columns = np.nonzero(pixels)
    return columns.mean() + 0.5 - frame.anchor[0], rows.mean() + 0.5 - frame.anchor[1]


class ScaleTests(unittest.TestCase):
    def test_at_its_own_size_nothing_changes(self):
        before = unit()
        after = Scale(1)(before)
        x, y = after.anchor[0] - before.anchor[0], after.anchor[1] - before.anchor[1]
        self.assertEqual((x, y), (2, 2))                    # only an empty margin added
        np.testing.assert_array_equal(after.image[y:y + 48, x:x + 60], before.image)
        np.testing.assert_array_equal(after.mask[y:y + 48, x:x + 60], before.mask)
        self.assertTrue(is_colour(after.mask[:y], MASK_EMPTY).all())

    def test_half_again_as_large_around_the_anchor(self):
        before = unit()
        after = Scale(1.5)(before)
        for kind in (MASK_NORMAL, MASK_PLAYER, MASK_SHADOW):
            with self.subTest(kind=kind):
                was, now = is_colour(before.mask, kind), is_colour(after.mask, kind)
                # 1.5 x 1.5 the area, give or take its edge
                self.assertAlmostEqual(now.sum() / was.sum(), 2.25, delta=0.12)
                # and 1.5 times as far from the anchor
                (wx, wy), (nx, ny) = centre(was, before), centre(now, after)
                self.assertAlmostEqual(nx, wx * 1.5, delta=0.6)
                self.assertAlmostEqual(ny, wy * 1.5, delta=0.6)

    def test_colours_stay_those_of_the_unit(self):
        after = Scale(1.5)(unit())
        normal = is_colour(after.mask, MASK_NORMAL)
        player = is_colour(after.mask, MASK_PLAYER)
        shadow = is_colour(after.mask, MASK_SHADOW)
        # the unit's own colour inside, never the background's magenta at its edge
        inside = normal & ~grown(~normal, 3)
        self.assertTrue(is_colour(after.image, (180, 120, 60))[inside].all())
        self.assertFalse(is_colour(after.image, MAGENTA)[normal | player].any())
        self.assertTrue((after.image[player][:, 2] > 200).all())
        # the shadow keeps its darkness, also where it meets the unit
        darkness = 255 - after.image[shadow].max(axis=1).astype(int)
        touching = shadow & (np.roll(normal, 1, 0) | np.roll(normal, 1, 1)
                             | np.roll(normal, -1, 0) | np.roll(normal, -1, 1))
        self.assertGreater(touching.sum(), 0)
        # (but where the shadow's own outer edge comes up to the unit)
        next_to_unit = 255 - after.image[touching].max(axis=1).astype(int)
        self.assertGreaterEqual((next_to_unit >= 190).mean(), 0.9)
        self.assertGreaterEqual(np.median(darkness), 195)
        # nothing outside the unit and its shadow
        rest = ~(normal | player | shadow)
        self.assertTrue(is_colour(after.image, MAGENTA)[rest].all())
        self.assertTrue(is_colour(after.mask, MASK_EMPTY)[rest].all())

    def test_buildings_and_nonsense_are_refused(self):
        before = unit()
        house = Frame(before.image, before.mask, before.anchor, damage=before.image.copy())
        with self.assertRaisesRegex(ValueError, "damage mask"):
            Scale(1.5)(house)
        with self.assertRaisesRegex(ValueError, "more than 0"):
            Scale(0)


if __name__ == "__main__":
    unittest.main()
