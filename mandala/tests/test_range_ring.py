import math
import unittest

import numpy as np

from helpers import grown, is_colour
from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_SHADOW, Frame
from mandala.range_ring import (TILE_HEIGHT, TILE_WIDTH, RangeRing, ring_pixels,
                                ring_reach)

RING_7_PIXELS = 14904       # size of the 7 tile ring, 3 pixels wide


def sprite(width=208, height=144, anchor=(128, 108)):
    """A frame the size of a mangonel frame, filled with a recognisable pattern (no black)."""
    rows, columns = np.mgrid[0:height, 0:width]
    image = np.stack([rows % 250 + 1, columns % 240 + 1, (rows + columns) % 238 + 1],
                     axis=2).astype(np.uint8)
    mask = np.full((height, width, 3), MASK_NORMAL, np.uint8)
    return Frame(image, mask, anchor)


def centre_line(tiles, step=0.05, footprint=1):
    """Points along the middle of the ring, at most ``step`` pixels apart, seen from the unit.

    Worked out on the ground - a quarter circle around each corner of the tiles
    the unit stands on and a straight edge along each side - and only then put
    on screen.
    """
    half = footprint / 2
    turn = np.linspace(0, math.pi / 2, int(math.pi / 2 * tiles * TILE_WIDTH / step) + 2)
    side = np.linspace(-half, half, int(footprint * TILE_WIDTH / step) + 2)
    far = np.full_like(side, half + tiles)
    ground = [(east * (half + tiles * np.cos(turn)), south * (half + tiles * np.sin(turn)))
              for east in (1, -1) for south in (1, -1)]
    ground += [(far, side), (-far, side), (side, far), (side, -far)]
    return np.concatenate([np.stack([(u - v) * TILE_WIDTH / 2, (u + v) * TILE_HEIGHT / 2], axis=1)
                           for u, v in ground])


def empty(width, height, anchor):
    return Frame(np.full((height, width, 3), MAGENTA, np.uint8),
                 np.full((height, width, 3), MASK_EMPTY, np.uint8), anchor)


class RingPixelsTests(unittest.TestCase):
    def test_every_pixel_near_the_line_and_no_other_is_in_the_ring(self):
        # One thickness all the way round and no gaps: measured against the true
        # distance of each pixel from the line, arcs and edges alike. Around a
        # unit's tile, around the 4 x 4 tiles of a building, and around a point.
        width, slack = 3.0, 0.02
        for tiles, footprint in ((1, 1), (3, 1), (2, 4), (3, 0)):
            with self.subTest(tiles=tiles, footprint=footprint):
                ring = ring_pixels(tiles, width, footprint)
                reach_x, reach_y = ring_reach(tiles, width, footprint)
                line = centre_line(tiles, footprint=footprint)
                line = line[np.argsort(line[:, 0])]
                furthest_inside, nearest_outside = 0.0, math.inf
                for row, column in zip(*np.nonzero(grown(ring, 3))):
                    x, y = column + 0.5 - reach_x, row + 0.5 - reach_y
                    first, last = np.searchsorted(line[:, 0], (x - 5, x + 5))
                    distance = math.sqrt(((line[first:last] - (x, y)) ** 2).sum(axis=1).min())
                    if ring[row, column]:
                        furthest_inside = max(furthest_inside, distance)
                    else:
                        nearest_outside = min(nearest_outside, distance)
                self.assertLessEqual(furthest_inside, width / 2 + slack)
                self.assertGreaterEqual(nearest_outside, width / 2 - slack)

    def test_ring_is_its_own_mirror_image(self):
        for tiles in (1, 3, 7, 9):
            ring = ring_pixels(tiles)
            np.testing.assert_array_equal(ring, ring[:, ::-1], err_msg=f"{tiles} tiles, left-right")
            np.testing.assert_array_equal(ring, ring[::-1], err_msg=f"{tiles} tiles, top-bottom")

    def test_ring_lies_seven_tiles_beyond_the_tile(self):
        # Sideways the tile ends 96 px from the unit and 7 tiles on the ground are
        # 950.35 px; the 3 px stroke covers the pixels up to 1047.85 px out. Up
        # and down it is half of that: 48 + 475.18 + 1.5 = 524.68 px.
        rows, columns = np.nonzero(ring_pixels(7))
        self.assertEqual((columns.min(), columns.max()), (1050 - 1048, 1050 + 1047))
        self.assertEqual((rows.min(), rows.max()), (527 - 525, 527 + 524))

    def test_a_town_center_ring_lies_beyond_its_four_by_four_tiles(self):
        # Sideways the building ends 2 tiles, 384 px, from its middle and 18 tiles
        # on the ground are 2443.76 px; the 3 px stroke covers the pixels up to
        # 2829.26 px out. Up and down it is half of that: 1414.63 px.
        self.assertEqual(ring_reach(18, 3.0, 4), (2832, 1418))
        ring = ring_pixels(18, 3.0, 4)
        rows, columns = np.nonzero(ring)
        self.assertEqual((columns.min(), columns.max()), (2832 - 2829, 2832 + 2828))
        self.assertEqual((rows.min(), rows.max()), (1418 - 1415, 1418 + 1414))
        np.testing.assert_array_equal(ring, ring[:, ::-1])
        np.testing.assert_array_equal(ring, ring[::-1])
        # its straight edges are as long as the building: 4 tiles, 384 px sideways
        columns = slice(2832 + 1728 + 4, 2832 + 1728 + 384 - 4)
        np.testing.assert_array_equal(ring[:1418, columns].sum(axis=0), 3)

    def test_without_a_footprint_the_ring_is_a_circle_on_the_ground(self):
        # 3 tiles on the ground are 407.29 px sideways and 203.65 px up and down
        ring = ring_pixels(3, 3.0, 0)
        reach_x, reach_y = ring_reach(3, 3.0, 0)
        rows, columns = np.nonzero(ring)
        self.assertEqual((columns.min(), columns.max()), (reach_x - 409, reach_x + 408))
        self.assertEqual((rows.min(), rows.max()), (reach_y - 205, reach_y + 204))

    def test_a_dashed_ring_is_the_ring_with_even_gaps(self):
        solid, dashed = ring_pixels(6, 3.0, 0), ring_pixels(6, 3.0, 0, 0.5)
        self.assertEqual(dashed.shape, solid.shape)
        self.assertFalse((dashed & ~solid).any())               # nothing beside the ring
        self.assertAlmostEqual(dashed.sum() / solid.sum(), 0.5, delta=0.02)
        np.testing.assert_array_equal(dashed, dashed[:, ::-1])
        np.testing.assert_array_equal(dashed, dashed[::-1])
        # round the ring on the ground: 2 pi 6 tiles hold 36 dashes of about half
        # a tile and as many gaps
        reach_x, reach_y = ring_reach(6, 3.0, 0)
        rows, columns = np.nonzero(solid)
        x, y = (columns + 0.5 - reach_x) / 192, (rows + 0.5 - reach_y) / 96
        turn = np.arctan2(y - x, x + y)
        order = np.argsort(turn)
        drawn = dashed[rows[order], columns[order]]
        runs = int((drawn[1:] != drawn[:-1]).sum())
        # the pixels across the stroke do not change in one step, so count dashes
        # by the angle they cover instead: every 10 degrees holds one dash, one gap
        parts = np.floor((turn[order] + math.pi) / (2 * math.pi) * 36).astype(int) % 36
        for part in range(36):
            share = drawn[parts == part].mean()
            self.assertAlmostEqual(share, 0.5, delta=0.08, msg=f"part {part}")
        self.assertGreater(runs, 2 * 36 - 1)
        # a dash, not a gap, where the ring is cut in two: straight above and below
        self.assertTrue(dashed[:reach_y, reach_x].any() and dashed[reach_y:, reach_x].any())
        with self.assertRaises(ValueError):
            RangeRing(6, dash=-1)

    def test_straight_edges_are_three_pixels_in_every_column(self):
        ring = ring_pixels(7)
        # the north-east edge runs from 7 tiles past the tile's top corner
        # to 7 tiles past its right corner
        columns = slice(1050 + 672 + 4, 1050 + 96 + 672 - 4)
        np.testing.assert_array_equal(ring[:527, columns].sum(axis=0), 3)

    def test_a_wider_stroke_covers_the_narrower_one(self):
        narrow, wide = ring_pixels(3, 3.0), ring_pixels(3, 5.0)
        # the wider ring needs a pixel more room on every side
        self.assertEqual(wide.shape, (narrow.shape[0] + 2, narrow.shape[1] + 2))
        self.assertTrue(wide[1:-1, 1:-1][narrow].all())
        self.assertGreater(wide.sum(), 1.5 * narrow.sum())


def ring_around_anchor(frame, tiles=7):
    """The shadow pixels of a result, cut out around its anchor like :func:`ring_pixels`."""
    reach_x, reach_y = ring_reach(tiles)
    x, y = frame.anchor
    return is_colour(frame.mask, MASK_SHADOW)[y - reach_y:y + reach_y, x - reach_x:x + reach_x]


class RangeRingTests(unittest.TestCase):
    def test_canvas_reaches_as_far_as_the_ring_on_all_sides(self):
        result = RangeRing(7)(sprite())
        self.assertEqual(ring_reach(7), (1050, 527))
        x, y = result.anchor
        self.assertGreaterEqual(x, 1050)
        self.assertGreaterEqual(y, 527)
        self.assertEqual((result.width - x, result.height - y), (1050, 527))

    def test_sprite_moves_by_whole_sld_blocks(self):
        # 1050 - 128 = 922 columns and 527 - 108 = 419 rows are needed on the
        # left and on top; the next multiples of 4 are added
        result = RangeRing(7)(sprite(anchor=(128, 108)))
        self.assertEqual(result.anchor, (128 + 924, 108 + 420))
        self.assertEqual((result.width, result.height), (2102, 1055))
        for anchor in ((92, 100), (95, 101), (97, 103)):
            moved = RangeRing(7)(sprite(anchor=anchor)).anchor
            self.assertEqual(((moved[0] - anchor[0]) % 4, (moved[1] - anchor[1]) % 4), (0, 0))

    def test_sprite_is_kept_unchanged(self):
        frame = sprite()
        result = RangeRing(7)(frame)
        left, top = result.anchor[0] - frame.anchor[0], result.anchor[1] - frame.anchor[1]
        rows, columns = slice(top, top + frame.height), slice(left, left + frame.width)
        np.testing.assert_array_equal(result.image[rows, columns], frame.image)
        np.testing.assert_array_equal(result.mask[rows, columns], frame.mask)

    def test_a_damage_mask_grows_with_the_canvas(self):
        frame = sprite()
        damage = np.full(frame.image.shape, (0, 255, 255), np.uint8)
        result = RangeRing(7)(Frame(frame.image, frame.mask, frame.anchor, damage))
        self.assertEqual(result.damage.shape, result.image.shape)
        left, top = result.anchor[0] - frame.anchor[0], result.anchor[1] - frame.anchor[1]
        own = np.zeros(result.damage.shape[:2], bool)
        own[top:top + frame.height, left:left + frame.width] = True
        self.assertTrue((result.damage[own] == (0, 255, 255)).all())
        self.assertTrue((result.damage[~own] == MAGENTA).all())

    def test_a_building_ring_is_drawn_around_the_anchor(self):
        result = RangeRing(3, footprint=4)(sprite())
        reach_x, reach_y = ring_reach(3, 3.0, 4)
        self.assertEqual((reach_x, reach_y), (407 + 384 + 4, 204 + 192 + 4))
        x, y = result.anchor
        self.assertEqual((result.width - x, result.height - y), (reach_x, reach_y))
        ring = is_colour(result.mask, MASK_SHADOW)[y - reach_y:y + reach_y, x - reach_x:x + reach_x]
        np.testing.assert_array_equal(ring, ring_pixels(3, 3.0, 4))
        self.assertFalse(np.array_equal(ring_pixels(3, 3.0, 4)[4:-4, 4:-4][192:-192, 384:-384],
                                        ring_pixels(3)[4:-4, 4:-4][48:-48, 96:-96]))

    def test_the_two_halves_of_a_ring_make_the_whole(self):
        whole = RangeRing(3)(sprite())
        reach_x, reach_y = ring_reach(3)
        halves = {}
        for side in ("left", "right"):
            result = RangeRing(3, side=side)(sprite())
            x, y = result.anchor
            ring = is_colour(result.mask, MASK_SHADOW)
            # no room is made on the other side: the sprite's own 80 columns stay
            self.assertEqual(result.width - x if side == "left" else x, 80 if side == "left" else 128 + 0)
            halves[side] = ring[y - reach_y:y + reach_y,
                                x - reach_x:x] if side == "left" else ring[y - reach_y:y + reach_y,
                                                                           x:x + reach_x]
        both = np.hstack([halves["left"], halves["right"]])
        np.testing.assert_array_equal(both, ring_pixels(3))
        np.testing.assert_array_equal(both, ring_around_anchor(whole, 3))
        for bad in ("top", "left-right", "upper-lower", "left-left", ""):
            with self.subTest(side=bad), self.assertRaises(ValueError):
                RangeRing(3, side=bad)

    def test_a_half_and_two_quarters_make_the_whole(self):
        reach_x, reach_y = ring_reach(3)
        whole = np.zeros((2 * reach_y, 2 * reach_x), bool)
        for side in ("left", "lower-right", "upper-right", "upper", "lower"):
            result = RangeRing(3, side=side)(empty(8, 8, (4, 4)))
            x, y = result.anchor
            ring = is_colour(result.mask, MASK_SHADOW)
            rows, columns = np.nonzero(ring)
            part = np.zeros_like(whole)
            part[rows - y + reach_y, columns - x + reach_x] = True
            # the part lies on its side of the anchor, and the frame has no room on the other
            if "left" in side:
                self.assertTrue((columns < x).all() and result.width - x == 4)
            if "right" in side:
                self.assertTrue((columns >= x).all() and x == 4)
            if "upper" in side:
                self.assertTrue((rows < y).all() and result.height - y == 4)
            if "lower" in side:
                self.assertTrue((rows >= y).all() and y == 4)
            if side in ("left", "lower-right", "upper-right"):
                self.assertFalse((whole & part).any())
                whole |= part
            else:
                self.assertFalse((part & ~ring_pixels(3)).any())
        np.testing.assert_array_equal(whole, ring_pixels(3))

    def test_a_quarter_cut_at_a_column_is_shared_out_without_loss(self):
        reach_x, reach_y = ring_reach(7)
        for dash in (0, 0.5):
            quarter = np.zeros((2 * reach_y, 2 * reach_x), bool)
            quarter[:reach_y, :reach_x] = ring_pixels(7, dash=dash)[:reach_y, :reach_x]
            pieces = []
            for columns in ((None, -600), (-600, None)):
                with self.subTest(dash=dash, columns=columns):
                    result = RangeRing(7, side="upper-left", dash=dash,
                                       columns=columns)(empty(8, 8, (4, 4)))
                    x, y = result.anchor
                    rows, cols = np.nonzero(is_colour(result.mask, MASK_SHADOW))
                    piece = np.zeros_like(quarter)
                    piece[rows - y + reach_y, cols - x + reach_x] = True
                    pieces.append(piece)
                    self.assertEqual(result.width - x, 4)        # no room on the right
                    if columns[0] is None:
                        self.assertTrue((cols - x < -600).all())
                        self.assertEqual(x, 4 + 1048)           # 1046 more, in whole blocks
                    else:
                        self.assertTrue((cols - x >= -600).all())
                        self.assertEqual(x, 600)                # room up to the cut, no more
            self.assertFalse((pieces[0] & pieces[1]).any())
            np.testing.assert_array_equal(pieces[0] | pieces[1], quarter)

    def test_a_dashed_ring_is_cut_in_a_gap(self):
        reach_x, reach_y = ring_reach(7)
        upper = ring_pixels(7, dash=0.5)[:reach_y]
        column = RangeRing(7, side="upper-left", dash=0.5).free_column(-700, 0)
        self.assertTrue(-700 <= column < 0)
        self.assertFalse(upper[:, reach_x + column].any())
        self.assertTrue(all(upper[:, reach_x + c].any() for c in range(-700, column)))
        # searching the other way round, towards the left
        back = RangeRing(7, side="upper-left", dash=0.5).free_column(-300, -1000)
        self.assertTrue(-1000 < back <= -300 and not upper[:, reach_x + back].any())
        # a solid ring has no gap where it runs; beyond the part every column is free
        solid = RangeRing(7, side="upper-left")
        self.assertIsNone(solid.free_column(-1000, 0))
        self.assertEqual(solid.free_column(-1060, 0), -1060)
        self.assertEqual(solid.free_column(5, 10), 5)
        self.assertEqual(RangeRing(7, side="upper-left", columns=(-500, None))
                         .free_column(-700, 0), -700)

    def test_a_quarter_of_a_turn_is_a_quarter_of_the_ring(self):
        arcs = {"upper-right": (0, 90), "upper-left": (90, 180), "lower-left": (180, 270),
                "lower-right": (270, 360)}
        for tiles, footprint in ((7, 1), (3, 0)):
            for side, arc in arcs.items():
                with self.subTest(tiles=tiles, footprint=footprint, side=side):
                    by_side = RangeRing(tiles, footprint=footprint, side=side)(empty(8, 8, (4, 4)))
                    by_arc = RangeRing(tiles, footprint=footprint, arc=arc)(empty(8, 8, (4, 4)))
                    rows, columns = np.nonzero(is_colour(by_side.mask, MASK_SHADOW))
                    same = np.nonzero(is_colour(by_arc.mask, MASK_SHADOW))
                    np.testing.assert_array_equal(same[0] - by_arc.anchor[1], rows - by_side.anchor[1])
                    np.testing.assert_array_equal(same[1] - by_arc.anchor[0],
                                                  columns - by_side.anchor[0])

    def test_arcs_that_meet_share_out_the_ring_and_longer_ones_overlap(self):
        reach_x, reach_y = ring_reach(7)

        def part(arc, dash=0.0):
            result = RangeRing(7, dash=dash, arc=arc)(empty(8, 8, (4, 4)))
            rows, columns = np.nonzero(is_colour(result.mask, MASK_SHADOW))
            pixels = np.zeros((2 * reach_y, 2 * reach_x), bool)
            pixels[rows - result.anchor[1] + reach_y, columns - result.anchor[0] + reach_x] = True
            return pixels

        for dash in (0.0, 0.5):
            whole = ring_pixels(7, dash=dash)
            one, other = part((-45, 135), dash), part((135, 315), dash)
            self.assertFalse((one & other).any())
            np.testing.assert_array_equal(one | other, whole)
            # through 360: the lower right quarter and 45 degrees more at either end
            np.testing.assert_array_equal(part((225, 405), dash),
                                          part((225, 360), dash) | part((0, 45), dash))
        # four half turns, each a quarter with 45 degrees more at either end: every pixel twice
        held = sum(part(arc).astype(int) for arc in ((-45, 135), (45, 225), (135, 315), (225, 405)))
        np.testing.assert_array_equal(held, 2 * ring_pixels(7))
        np.testing.assert_array_equal(part((0, 360)), ring_pixels(7))

    def test_the_canvas_grows_only_as_far_as_an_arc_reaches(self):
        reach_x, reach_y = ring_reach(7)
        result = RangeRing(7, arc=(-45, 45))(empty(8, 8, (4, 4)))       # around the right end
        rows, columns = np.nonzero(is_colour(result.mask, MASK_SHADOW))
        x, y = result.anchor
        self.assertEqual(x, 4)                                          # nothing added on the left
        self.assertGreater(columns.min() - x, reach_x // 2)
        self.assertEqual(result.width - x, reach_x)
        self.assertLess(result.height, 2 * reach_y - 200)               # far less than the ring's
        self.assertTrue(2 <= rows.min() <= 5)       # two pixels kept above it, and up to a block
        self.assertEqual(result.height - 1 - rows.max(), 2)             # two below
        # cut by columns as well: the arc over the top, as far as 100 pixels to either side
        top = RangeRing(7, arc=(45, 135), columns=(-100, 100))(empty(8, 8, (4, 4)))
        rows, columns = np.nonzero(is_colour(top.mask, MASK_SHADOW))
        self.assertEqual((columns.min() - top.anchor[0], columns.max() - top.anchor[0]), (-100, 99))
        self.assertTrue((rows < top.anchor[1]).all())
        self.assertIsNone(RangeRing(7, arc=(45, 135)).free_column(-100, 100))
        self.assertEqual(RangeRing(7, arc=(-45, 45)).free_column(10, 0), 10)
        for bad in ((10, 10), (20, 10), (0, 400), (1,)):
            with self.subTest(arc=bad), self.assertRaises(ValueError):
                RangeRing(7, arc=bad)

    def test_columns_that_hold_nothing_of_the_part_leave_the_frame_alone(self):
        frame = empty(8, 8, (4, 4))
        self.assertIs(RangeRing(3, side="left", columns=(10, None))(frame), frame)
        for bad in ((5, 5), (6, 2), (None, None), (1,)):
            with self.subTest(columns=bad), self.assertRaises(ValueError):
                RangeRing(3, columns=bad)

    def test_ring_is_a_black_shadow_and_the_rest_is_empty(self):
        frame = sprite()
        result = RangeRing(7)(frame)
        ring = is_colour(result.mask, MASK_SHADOW)
        np.testing.assert_array_equal(ring_around_anchor(result), ring_pixels(7))
        self.assertEqual(int(ring.sum()), RING_7_PIXELS)
        np.testing.assert_array_equal(is_colour(result.image, (0, 0, 0)), ring)
        left, top = result.anchor[0] - frame.anchor[0], result.anchor[1] - frame.anchor[1]
        rest = ~ring
        rest[top:top + frame.height, left:left + frame.width] = False
        self.assertTrue((result.image[rest] == MAGENTA).all())
        self.assertTrue((result.mask[rest] == MASK_EMPTY).all())

    def test_ring_does_not_depend_on_the_sprite(self):
        one = RangeRing(7)(sprite())
        other = RangeRing(7)(sprite(width=165, height=141, anchor=(95, 101)))
        self.assertNotEqual(one.anchor, other.anchor)
        np.testing.assert_array_equal(ring_around_anchor(one), ring_around_anchor(other))

    def test_ring_stays_inside_the_canvas_with_a_margin(self):
        for tiles, width in ((1, 3), (3, 3), (7, 3), (9, 3), (7, 12)):
            result = RangeRing(tiles, width=width)(sprite())
            rows, columns = np.nonzero(is_colour(result.mask, MASK_SHADOW))
            self.assertGreater(rows.min(), 0, (tiles, width))
            self.assertGreater(columns.min(), 0, (tiles, width))
            self.assertLess(rows.max(), result.height - 1, (tiles, width))
            self.assertLess(columns.max(), result.width - 1, (tiles, width))

    def test_a_canvas_that_is_already_large_enough_is_not_changed(self):
        frame = sprite(width=3000, height=2000, anchor=(1400, 900))
        result = RangeRing(7)(frame)
        self.assertEqual((result.width, result.height), (3000, 2000))
        self.assertEqual(result.anchor, (1400, 900))
        # same ring, at the anchor's place
        ring = is_colour(result.mask, MASK_SHADOW)
        np.testing.assert_array_equal(ring[900 - 527:900 + 527, 1400 - 1050:1400 + 1050],
                                      ring_pixels(7))
        self.assertEqual(int(ring.sum()), RING_7_PIXELS)

    def test_the_frame_given_is_left_alone(self):
        frame = sprite(width=3000, height=2000, anchor=(1400, 900))
        image, mask = frame.image.copy(), frame.mask.copy()
        RangeRing(7)(frame)
        np.testing.assert_array_equal(frame.image, image)
        np.testing.assert_array_equal(frame.mask, mask)

    def test_darkness_sets_the_shadow_colour(self):
        result = RangeRing(7, darkness=51)(sprite())
        ring = is_colour(result.mask, MASK_SHADOW)
        self.assertTrue((result.image[ring] == (204, 0, 204)).all())

    def test_bad_arguments_are_rejected(self):
        with self.assertRaises(ValueError):
            RangeRing(0)
        with self.assertRaises(ValueError):
            RangeRing(7, darkness=300)
        with self.assertRaises(ValueError):
            RangeRing(7, width=0)
        with self.assertRaises(ValueError):
            RangeRing(7, footprint=-1)


if __name__ == "__main__":
    unittest.main()
