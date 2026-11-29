import math
import unittest

import numpy as np

from helpers import grown, is_colour
from mandala.farms import (FOLWARK, LAYOUTS, MILL, TOWN_CENTER, FarmOutlines, farm_reach,
                           line_margin, outline_pixels)
from mandala.frame import (MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_OUTLINE, MASK_PLAYER,
                           MASK_SHADOW, Frame)

FARM_PIXELS = 8048              # size of one farm's outline, 6 pixels wide
TOWN_CENTER_PIXELS = 50656      # size of the eight outlines around a town center


def edge_points(reach_x, reach_y, step=0.05):
    """Points along the four edges of a farm, at most ``step`` pixels apart, seen from its middle."""
    corners = [(-reach_x, 0), (0, -reach_y), (reach_x, 0), (0, reach_y)]       # W, N, E, S
    edges = []
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        share = np.linspace(0, 1, int(math.hypot(x2 - x1, y2 - y1) / step) + 2)
        edges.append(np.stack([x1 + share * (x2 - x1), y1 + share * (y2 - y1)], axis=1))
    return np.concatenate(edges)


def empty_frame(width, height, anchor):
    return Frame(np.full((height, width, 3), MAGENTA, np.uint8),
                 np.full((height, width, 3), MASK_EMPTY, np.uint8), anchor)


def one_farm(**options):
    """A single farm of one tile, with its middle on the anchor."""
    return FarmOutlines(farms=((0, 0),), size=1, **options)


def tile_frame():
    """An empty frame just large enough for :func:`one_farm`."""
    return empty_frame(198, 102, (99, 51))


class OutlinePixelsTests(unittest.TestCase):
    def test_every_pixel_near_an_edge_and_no_other_is_in_the_outline(self):
        # One thickness all the way round: measured against the true distance
        # of every pixel from the farm's edges.
        slack = 0.02
        for size, width in ((1, 6.0), (2, 3.0), (3, 6.0)):
            with self.subTest(size=size, width=width):
                outline = outline_pixels(size, width)
                reach_x, reach_y = farm_reach(size)
                margin = line_margin(width)
                self.assertEqual(outline.shape, (2 * (reach_y + margin), 2 * (reach_x + margin)))
                edges = edge_points(reach_x, reach_y)
                edges = edges[np.argsort(edges[:, 0])]
                furthest_inside, nearest_outside = 0.0, math.inf
                for row, column in zip(*np.nonzero(grown(outline, 2))):
                    x, y = column + 0.5 - reach_x - margin, row + 0.5 - reach_y - margin
                    first, last = np.searchsorted(edges[:, 0], (x - 6, x + 6))
                    distance = math.sqrt(((edges[first:last] - (x, y)) ** 2).sum(axis=1).min())
                    if outline[row, column]:
                        furthest_inside = max(furthest_inside, distance)
                    else:
                        nearest_outside = min(nearest_outside, distance)
                self.assertLessEqual(furthest_inside, width / 2 + slack)
                self.assertGreaterEqual(nearest_outside, width / 2 - slack)

    def test_a_farm_is_three_tiles_wide_and_its_line_lies_on_its_edges(self):
        self.assertEqual(farm_reach(), (288, 144))
        self.assertEqual(line_margin(), 3)
        outline = outline_pixels()
        self.assertEqual(int(outline.sum()), FARM_PIXELS)
        # the line reaches 3 pixels beyond the farm's four corners
        rows, columns = np.nonzero(outline)
        self.assertEqual((columns.min(), columns.max(), rows.min(), rows.max()), (0, 581, 0, 293))
        self.assertFalse(outline[147 - 80:147 + 80, 291 - 100:291 + 100].any())       # hollow

    def test_outline_is_its_own_mirror_image(self):
        for size, width in ((3, 6.0), (1, 6.0), (2, 3.0)):
            outline = outline_pixels(size, width)
            np.testing.assert_array_equal(outline, outline[:, ::-1], err_msg="left-right")
            np.testing.assert_array_equal(outline, outline[::-1], err_msg="top-bottom")

    def test_edges_are_seven_pixels_in_every_column(self):
        # 6 pixels straight across an edge are 6.7 pixels up and down
        outline = outline_pixels()
        columns = slice(291 + 20, 291 + 268)        # the NE edge, away from its ends
        np.testing.assert_array_equal(outline[:147, columns].sum(axis=0), 7)
        np.testing.assert_array_equal(outline[147:, columns].sum(axis=0), 7)

    def test_a_wider_line_covers_the_narrower_one(self):
        narrow, wide = outline_pixels(3, 6.0), outline_pixels(3, 12.0)
        # the wider line needs 3 pixels more room on every side
        self.assertEqual(wide.shape, (narrow.shape[0] + 6, narrow.shape[1] + 6))
        self.assertTrue(wide[3:-3, 3:-3][narrow].all())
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

    def test_the_lines_reach_four_and_a_half_tiles_and_half_a_line_from_the_anchor(self):
        self.assertEqual(FarmOutlines().reach(), (864 + 3, 432 + 3, 864 + 3, 432 + 3))
        self.assertEqual(FarmOutlines(width=12).reach(), (870, 438, 870, 438))


class OtherBuildingsTests(unittest.TestCase):
    """The farms around a mill (2 x 2 tiles) and a folwark (3 x 3), as the old tool placed them."""

    def tiles(self, farm):
        se, sw = farm
        return {(se - 1.5 + i, sw - 1.5 + j) for i in range(3) for j in range(3)}

    def building(self, size):
        return {(-size / 2 + i, -size / 2 + j) for i in range(size) for j in range(size)}

    def test_eight_farms_without_overlap_and_alike_from_all_four_sides(self):
        for name, layout, size in (("mill", MILL, 2), ("folwark", FOLWARK, 3)):
            with self.subTest(building=name):
                self.assertEqual(len(layout), 8)
                covered = self.building(size)
                for farm in layout:
                    tiles = self.tiles(farm)
                    self.assertFalse(tiles & covered, farm)
                    covered |= tiles
                self.assertEqual(len(covered), size * size + 8 * 9)
                self.assertEqual({(-sw, se) for se, sw in layout}, set(layout))     # a quarter turn

    def test_four_farms_lie_against_the_mill_and_four_beyond_them(self):
        against = [farm for farm in MILL if max(abs(farm[0]), abs(farm[1])) == 2.5]
        self.assertEqual(len(against), 4)
        self.assertEqual(sorted(MILL)[0], (-3.5, 2.5))

    def test_the_folwark_is_the_middle_of_a_square_of_nine(self):
        self.assertEqual(set(FOLWARK), {(se, sw) for se in (-3, 0, 3) for sw in (-3, 0, 3)}
                         - {(0, 0)})

    def test_all_layouts_need_the_same_room(self):
        for name, layout in LAYOUTS.items():
            self.assertEqual(FarmOutlines(farms=layout).reach(), (867, 435, 867, 435), name)
        self.assertEqual(set(LAYOUTS), {"town-center", "mill", "folwark"})
        self.assertIs(LAYOUTS["town-center"], TOWN_CENTER)

    def test_the_old_tool_s_offsets(self):
        # in pixels from the anchor, as mandala2_farms_mill.py and _folwark.py have them
        self.assertEqual(sorted(FarmOutlines(farms=MILL).middles()),
                         sorted([(192, 144), (576, 48), (288, -96), (96, -288), (-192, -144),
                                 (-576, -48), (-288, 96), (-96, 288)]))
        self.assertEqual(sorted(FarmOutlines(farms=FOLWARK).middles()),
                         sorted([(288, 144), (576, 0), (288, -144), (0, -288), (-288, -144),
                                 (-576, 0), (-288, 144), (0, 288)]))


class FarmOutlinesTests(unittest.TestCase):
    def test_canvas_grows_to_hold_the_lines_by_whole_sld_blocks(self):
        frame = empty_frame(8, 8, (5, 6))
        farms = FarmOutlines(farms=((1, 0), (-1, 0)), size=1)
        # the middles are 96, 48 and -96, -48 from the anchor; a farm reaches 96
        # and 48 from its middle and its line 3 pixels further
        self.assertEqual(farms.reach(), (195, 99, 195, 99))
        result = farms(frame)
        # 190 columns and 93 rows are needed on the left and on top; 192 and 96 are added
        self.assertEqual(result.anchor, (5 + 192, 6 + 96))
        self.assertEqual((result.width - result.anchor[0], result.height - result.anchor[1]),
                         (195, 99))
        expected = np.zeros((result.height, result.width), bool)
        x, y = result.anchor
        expected[y + 48 - 51:y + 48 + 51, x + 96 - 99:x + 96 + 99] |= outline_pixels(1)
        expected[y - 48 - 51:y - 48 + 51, x - 96 - 99:x - 96 + 99] |= outline_pixels(1)
        np.testing.assert_array_equal(farms.lines(result), expected)
        np.testing.assert_array_equal(is_colour(result.mask, MASK_SHADOW), expected)
        np.testing.assert_array_equal(is_colour(result.image, (0, 0, 0)), expected)
        self.assertTrue((result.image[~expected] == MAGENTA).all())
        self.assertTrue((result.mask[~expected] == MASK_EMPTY).all())

    def test_town_center_farms_are_drawn_around_the_anchor(self):
        result = FarmOutlines()(empty_frame(40, 40, (20, 20)))
        self.assertEqual(result.anchor, (868, 436))
        self.assertEqual((result.width, result.height), (1735, 871))
        lines = is_colour(result.mask, MASK_SHADOW)
        # farm A: its middle is 3.5 tiles to the SE and half a tile to the NE
        around_a = (slice(436 + 144 - 147, 436 + 144 + 147), slice(868 + 384 - 291, 868 + 384 + 291))
        self.assertTrue(lines[around_a][outline_pixels()].all())
        # the building's own ground stays empty
        self.assertFalse(lines[436 - 80:436 + 80, 868 - 160:868 + 160].any())
        self.assertEqual(int(lines.sum()), TOWN_CENTER_PIXELS)

    def test_two_farms_have_one_line_between_them(self):
        result = FarmOutlines()(empty_frame(40, 40, (20, 20)))
        lines = is_colour(result.mask, MASK_SHADOW)
        x, y = result.anchor
        # A and B meet along the line from 96, 144 to 384, 288; the far edge of
        # B, with nothing beyond it, runs from 0, 336 to 288, 480
        for middle in ((240, 216), (144, 408)):
            column = lines[y + middle[1] - 30:y + middle[1] + 30, x + middle[0]]
            self.assertEqual(int(column.sum()), 7, middle)
        self.assertLess(TOWN_CENTER_PIXELS, 7 * FARM_PIXELS)

    def test_lines_are_drawn_on_the_ground_only(self):
        frame = tile_frame()
        building, player, bright = (120, 90, 60), (40, 60, 200), (250, 240, 250)
        frame.image[:, 0:30], frame.mask[:, 0:30] = building, MASK_NORMAL
        frame.image[:, 30:50], frame.mask[:, 30:50] = player, MASK_PLAYER
        frame.image[:, 50:60], frame.mask[:, 50:60] = bright, MASK_NORMAL
        frame.image[:, 60:70], frame.mask[:, 60:70] = (0, 0, 255), MASK_OUTLINE
        result = one_farm()(frame)
        self.assertEqual(result.anchor, frame.anchor)
        ground = np.ones((102, 198), bool)
        ground[:, 0:70] = False
        drawn = (result.image != frame.image).any(axis=2)
        np.testing.assert_array_equal(drawn, outline_pixels(1) & ground)
        self.assertTrue(outline_pixels(1)[:, 0:70].any())       # there was something to leave out
        self.assertTrue((result.image[drawn] == (0, 0, 0)).all())
        self.assertTrue((result.mask[drawn] == MASK_SHADOW).all())
        np.testing.assert_array_equal(result.mask[~drawn], frame.mask[~drawn])

    def test_lines_go_on_through_shadows(self):
        frame = tile_frame()
        faint, dark = (230, 0, 230), (90, 0, 90)
        frame.image[:, 0:60], frame.mask[:, 0:60] = faint, MASK_SHADOW
        frame.image[:, 140:198], frame.mask[:, 140:198] = dark, MASK_SHADOW
        outline = outline_pixels(1)
        result = one_farm()(frame)
        self.assertTrue((result.image[outline] == (0, 0, 0)).all())
        np.testing.assert_array_equal(result.image[~outline], frame.image[~outline])
        np.testing.assert_array_equal(is_colour(result.mask, MASK_SHADOW),
                                      outline | is_colour(frame.mask, MASK_SHADOW))
        # a line fainter than a shadow leaves that shadow as it is
        result = one_farm(darkness=100)(frame)
        self.assertTrue((result.image[:, 0:60][outline[:, 0:60]] == (155, 0, 155)).all())
        self.assertTrue((result.image[:, 60:140][outline[:, 60:140]] == (155, 0, 155)).all())
        np.testing.assert_array_equal(result.image[:, 140:198], frame.image[:, 140:198])

    def test_damage_masks_grow_along_and_stay_as_they_are(self):
        frame = empty_frame(8, 8, (4, 4))
        damage = np.full((8, 8, 3), (0, 255, 255), np.uint8)
        sld_damage = np.full((8, 8, 3), (90, 80, 70), np.uint8)
        result = one_farm()(Frame(frame.image, frame.mask, frame.anchor, damage, sld_damage))
        # 95 columns and 47 rows are needed on the left and on top; 96 and 48 are added
        self.assertEqual(result.anchor, (100, 52))
        for grown_mask, was, empty in ((result.damage, damage, MAGENTA),
                                       (result.sld_damage, sld_damage, (0, 0, 0))):
            self.assertEqual(grown_mask.shape, result.image.shape)
            np.testing.assert_array_equal(grown_mask[48:56, 96:104], was)
            outside = np.ones(grown_mask.shape[:2], bool)
            outside[48:56, 96:104] = False
            self.assertTrue((grown_mask[outside] == empty).all())

    def test_the_frame_given_is_left_alone(self):
        frame = tile_frame()
        image, mask = frame.image.copy(), frame.mask.copy()
        one_farm()(frame)
        np.testing.assert_array_equal(frame.image, image)
        np.testing.assert_array_equal(frame.mask, mask)

    def test_lines_need_a_frame_that_holds_them(self):
        np.testing.assert_array_equal(one_farm().lines(tile_frame()), outline_pixels(1))
        with self.assertRaises(ValueError):
            one_farm().lines(empty_frame(197, 102, (99, 51)))
        with self.assertRaises(ValueError):
            one_farm().lines(empty_frame(198, 102, (98, 51)))

    def test_bad_arguments_are_rejected(self):
        for bad in (dict(farms=()), dict(size=0), dict(width=0), dict(darkness=300),
                    dict(size=1.001),                   # ends between two pixels
                    dict(farms=((0.3, 0),))):           # lies between two pixels
            with self.subTest(**bad), self.assertRaises(ValueError):
                FarmOutlines(**bad)


if __name__ == "__main__":
    unittest.main()
