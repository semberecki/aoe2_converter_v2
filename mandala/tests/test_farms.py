import math
import unittest

import numpy as np

from helpers import is_colour
from mandala.farms import (TOWN_CENTER, FarmOutlines, farm_reach, ground_shows,
                           outline_pixels)
from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_SHADOW, Frame

FARM_PIXELS = 7594          # size of one farm's outline, 6 pixels wide


def depth_in_farm(reach_x, reach_y):
    """How far the centre of every pixel lies inside a farm, in pixels; negative outside.

    Worked out from the farm's four corners: the distance to the nearest edge.
    """
    x = np.arange(-reach_x, reach_x) + 0.5
    y = (np.arange(-reach_y, reach_y) + 0.5)[:, np.newaxis]
    corners = [(-reach_x, 0), (0, -reach_y), (reach_x, 0), (0, reach_y)]       # W, N, E, S
    depth = np.full((2 * reach_y, 2 * reach_x), math.inf)
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        along = math.hypot(x2 - x1, y2 - y1)
        depth = np.minimum(depth, ((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) / along)
    return depth


def empty_frame(width, height, anchor):
    return Frame(np.full((height, width, 3), MAGENTA, np.uint8),
                 np.full((height, width, 3), MASK_EMPTY, np.uint8), anchor)


def one_farm(**options):
    """A single farm of one tile, with its middle on the anchor."""
    return FarmOutlines(farms=((0, 0),), size=1, **options)


class OutlinePixelsTests(unittest.TestCase):
    def test_outline_is_a_band_along_the_edges_inside_the_farm(self):
        # Measured against the true distance of every pixel from the farm's
        # edge. The slack is the quarter pixel the old tool's edges are off by.
        slack = 0.25
        for size, width in ((3, 6.0), (1, 6.0), (2, 3.0)):
            with self.subTest(size=size, width=width):
                outline = outline_pixels(size, width)
                reach_x, reach_y = farm_reach(size)
                self.assertEqual(outline.shape, (2 * reach_y, 2 * reach_x))
                depth = depth_in_farm(reach_x, reach_y)
                self.assertTrue((depth[outline] > 0).all())
                self.assertLessEqual(depth[outline].max(), width + slack)
                self.assertTrue(outline[(depth > 0) & (depth < width - slack)].all())

    def test_a_farm_is_three_tiles_wide(self):
        self.assertEqual(farm_reach(), (288, 144))
        outline = outline_pixels()
        self.assertEqual(int(outline.sum()), FARM_PIXELS)
        rows, columns = np.nonzero(outline)
        # it reaches the top and the bottom of the picture at the farm's corners
        # there, and the sides but for the one pixel a corner is too pointed for
        self.assertEqual((columns.min(), columns.max(), rows.min(), rows.max()), (1, 574, 0, 287))
        self.assertFalse(outline[144 - 80:144 + 80, 288 - 100:288 + 100].any())       # hollow

    def test_left_half_mirrors_the_right_and_the_lower_edges_are_a_step_thicker(self):
        outline = outline_pixels()
        np.testing.assert_array_equal(outline, outline[:, ::-1])
        # as in the old tool: what the outline has and its picture turned upside
        # down has not is one step along each of the two lower edges
        more = outline & ~outline[::-1]
        self.assertEqual(int(more.sum()), 274)
        self.assertGreaterEqual(np.nonzero(more)[0].min(), 144)

    def test_a_wider_outline_covers_the_narrower_one(self):
        narrow, wide = outline_pixels(3, 6.0), outline_pixels(3, 12.0)
        self.assertTrue(wide[narrow].all())
        self.assertGreater(wide.sum(), 1.8 * narrow.sum())


class TownCenterTests(unittest.TestCase):
    def tiles(self, farm):
        """The nine tiles of a farm, each named by its corner nearest the top of the screen."""
        se, sw = farm
        return {(se - 1.5 + i, sw - 1.5 + j) for i in range(3) for j in range(3)}

    def test_eight_farms_lie_around_the_building_without_overlap(self):
        building = {(se, sw) for se in range(-2, 2) for sw in range(-2, 2)}
        covered = set(building)
        for farm in TOWN_CENTER:
            tiles = self.tiles(farm)
            self.assertFalse(tiles & covered, farm)
            covered |= tiles
            # one side of the farm lies against the building
            self.assertEqual(max(abs(farm[0]), abs(farm[1])), 3.5, farm)
        self.assertEqual(len(covered), 16 + 8 * 9)

    def test_the_farms_turn_like_a_pinwheel(self):
        quarter_turn = {(-sw, se) for se, sw in TOWN_CENTER}
        self.assertEqual(quarter_turn, set(TOWN_CENTER))
        self.assertNotEqual({(sw, se) for se, sw in TOWN_CENTER}, set(TOWN_CENTER))    # no mirror

    def test_the_farms_reach_four_and_a_half_tiles_from_the_anchor(self):
        self.assertEqual(FarmOutlines().reach(), (864, 432, 864, 432))


class FarmOutlinesTests(unittest.TestCase):
    def test_canvas_grows_to_hold_the_farms_by_whole_sld_blocks(self):
        frame = empty_frame(8, 8, (5, 6))
        farms = FarmOutlines(farms=((1, 0), (-1, 0)), size=1)
        # the middles are 96, 48 and -96, -48 from the anchor; a farm reaches 96 and 48
        self.assertEqual(farms.reach(), (192, 96, 192, 96))
        result = farms(frame)
        # 187 columns and 90 rows are needed on the left and on top; 188 and 92 are added
        self.assertEqual(result.anchor, (5 + 188, 6 + 92))
        self.assertEqual((result.width - result.anchor[0], result.height - result.anchor[1]),
                         (192, 96))
        expected = np.zeros((result.height, result.width), bool)
        x, y = result.anchor
        expected[y:y + 96, x:x + 192] |= outline_pixels(1)
        expected[y - 96:y, x - 192:x] |= outline_pixels(1)
        np.testing.assert_array_equal(is_colour(result.mask, MASK_SHADOW), expected)
        np.testing.assert_array_equal(is_colour(result.image, (0, 0, 0)), expected)
        self.assertTrue((result.image[~expected] == MAGENTA).all())
        self.assertTrue((result.mask[~expected] == MASK_EMPTY).all())

    def test_town_center_farms_are_drawn_around_the_anchor(self):
        result = FarmOutlines()(empty_frame(40, 40, (20, 20)))
        self.assertEqual(result.anchor, (864, 432))
        self.assertEqual((result.width, result.height), (1728, 864))
        outlines = is_colour(result.mask, MASK_SHADOW)
        # farm A: its middle is 3.5 tiles to the SE and half a tile to the NE
        np.testing.assert_array_equal(
            outlines[432 + 144 - 144:432 + 144 + 144, 864 + 384 - 288:864 + 384 + 288]
            & outline_pixels(), outline_pixels())
        # the building's own ground stays empty
        self.assertFalse(outlines[432 - 80:432 + 80, 864 - 160:864 + 160].any())
        # eight outlines, and no pixel belongs to two of them
        self.assertEqual(int(outlines.sum()), 8 * FARM_PIXELS)

    def test_outline_is_drawn_only_where_the_ground_shows(self):
        frame = empty_frame(192, 96, (96, 48))
        building, faint, dark = (120, 90, 60), (230, 0, 230), (150, 0, 150)
        frame.image[:, 0:40], frame.mask[:, 0:40] = building, MASK_NORMAL
        frame.image[:, 80:120], frame.mask[:, 80:120] = faint, MASK_SHADOW
        frame.image[:, 150:192], frame.mask[:, 150:192] = dark, MASK_SHADOW
        result = one_farm()(frame)
        self.assertEqual(result.anchor, frame.anchor)
        drawn = (result.image != frame.image).any(axis=2)
        free = np.ones((96, 192), bool)
        free[:, 0:40] = free[:, 150:192] = False
        np.testing.assert_array_equal(drawn, outline_pixels(1) & free)
        self.assertTrue((result.image[drawn] == (0, 0, 0)).all())
        self.assertTrue((result.mask[drawn] == MASK_SHADOW).all())
        np.testing.assert_array_equal(result.mask[~drawn], frame.mask[~drawn])

    def test_the_picture_alone_tells_where_the_ground_shows(self):
        picture = np.array([[MAGENTA, (221, 0, 221), (220, 0, 220), (10, 20, 30),
                             # as in the old tool, a pixel of the building this bright passes
                             (250, 240, 250)]], np.uint8)
        np.testing.assert_array_equal(ground_shows(picture), [[True, True, False, False, True]])

    def test_darkness_sets_the_shadow_colour(self):
        result = one_farm(darkness=100)(empty_frame(192, 96, (96, 48)))
        outline = is_colour(result.mask, MASK_SHADOW)
        np.testing.assert_array_equal(outline, outline_pixels(1))
        self.assertTrue((result.image[outline] == (155, 0, 155)).all())

    def test_damage_masks_grow_along_and_stay_as_they_are(self):
        frame = empty_frame(8, 8, (4, 4))
        damage = np.full((8, 8, 3), (0, 255, 255), np.uint8)
        sld_damage = np.full((8, 8, 3), (90, 80, 70), np.uint8)
        result = one_farm()(Frame(frame.image, frame.mask, frame.anchor, damage, sld_damage))
        self.assertEqual(result.anchor, (96, 48))
        for grown, was, empty in ((result.damage, damage, MAGENTA),
                                  (result.sld_damage, sld_damage, (0, 0, 0))):
            self.assertEqual(grown.shape, result.image.shape)
            np.testing.assert_array_equal(grown[44:52, 92:100], was)
            outside = np.ones(grown.shape[:2], bool)
            outside[44:52, 92:100] = False
            self.assertTrue((grown[outside] == empty).all())

    def test_the_frame_given_is_left_alone(self):
        frame = empty_frame(192, 96, (96, 48))
        image, mask = frame.image.copy(), frame.mask.copy()
        one_farm()(frame)
        np.testing.assert_array_equal(frame.image, image)
        np.testing.assert_array_equal(frame.mask, mask)

    def test_bad_arguments_are_rejected(self):
        for bad in (dict(farms=()), dict(size=0), dict(width=0), dict(darkness=300),
                    dict(size=1.001),                   # ends between two pixels
                    dict(farms=((0.3, 0),))):           # lies between two pixels
            with self.subTest(**bad), self.assertRaises(ValueError):
                FarmOutlines(**bad)


if __name__ == "__main__":
    unittest.main()
