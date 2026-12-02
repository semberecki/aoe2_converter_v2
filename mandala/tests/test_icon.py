import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from helpers import is_colour
from mandala import Icon, run, sld
from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW, Frame
from mandala.icon import PLAYER_BLUE, icon_pixels, scaled_size

try:
    smxconv = sld._smxconv()
except sld.ConverterNotFound:
    smxconv = None

YELLOW = (252, 234, 43)
ICONS = Path(__file__).resolve().parents[1] / "icons"


def write_icon(path: Path, width=40, height=24) -> Path:
    """A yellow block with a blue block to its right, on see-through black.

    Its outermost columns fade: one barely solid, one nearly solid.
    """
    rgba = np.zeros((height, width, 4), np.uint8)
    rgba[4:20, 4:24, :3] = YELLOW
    rgba[4:20, 24:36, :3] = PLAYER_BLUE
    rgba[4:20, 4:36, 3] = 255
    rgba[4:20, 4, 3] = 100              # too faint to be drawn
    rgba[4:20, 35, 3] = 200             # solid enough
    Image.fromarray(rgba).save(path)
    return path


def sprite(width=24, height=32, anchor=(12, 30)):
    """A small unit: a recognisable pattern (no magenta), with a shadow in its bottom rows."""
    rows, columns = np.mgrid[0:height, 0:width]
    image = np.stack([rows * 3 + 1, columns * 5 + 1, (rows + columns) % 200 + 1],
                     axis=2).astype(np.uint8)
    mask = np.full((height, width, 3), MASK_NORMAL, np.uint8)
    mask[-4:] = MASK_SHADOW
    return Frame(image, mask, anchor)


class IconPixelsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.picture = str(write_icon(Path(temp.name) / "icon.png"))

    def test_at_its_own_size_the_icon_is_taken_as_stored(self):
        icon = icon_pixels(self.picture)
        self.assertEqual((icon.width, icon.height), (40, 24))
        solid = np.zeros((24, 40), bool)
        solid[4:20, 5:36] = True        # without the faint column, with the nearly solid one
        np.testing.assert_array_equal(icon.solid, solid)
        player = np.zeros((24, 40), bool)
        player[4:20, 24:36] = True
        np.testing.assert_array_equal(icon.player, player)
        self.assertTrue(is_colour(icon.colour, YELLOW)[solid & ~player].all())
        self.assertTrue(is_colour(icon.colour, PLAYER_BLUE)[player].all())

    def test_scaled_down_it_keeps_its_shape_and_its_colours(self):
        icon = icon_pixels(self.picture, 20)
        self.assertEqual((icon.width, icon.height), (20, 12))
        # every part is half as large, to a pixel at the faded ends
        self.assertTrue(icon.solid[2:10, 3:17].all())
        self.assertFalse(icon.solid[:, :2].any() or icon.solid[:, 18:].any())
        self.assertFalse(icon.solid[:2].any() or icon.solid[10:].any())
        np.testing.assert_array_equal(icon.player[2:10], icon.solid[2:10] & (np.arange(20) >= 12))
        # The surroundings are black in the file. They do not darken the edge:
        # the outermost yellow pixels are the yellow of the file, like those
        # in the middle. (The column next to the faded edge is left out:
        # scaling overshoots a little there, as it does beside any edge.)
        self.assertLessEqual(np.abs(icon.colour[2:10, 2].astype(int) - YELLOW).max(), 2)
        self.assertLessEqual(np.abs(icon.colour[2:10, 4:10].astype(int) - YELLOW).max(), 3)
        self.assertTrue(is_colour(icon.colour, PLAYER_BLUE)[2:10, 13:17].all())

    def test_a_darker_shade_of_the_blue_is_the_players_colour_too(self):
        # the soft edge of a blue shape: the blue run into black, or into the
        # yellow next to it. Navy is not it, nor are sky blue and violet.
        colours = {(0, 0, 255): True, (0, 0, 220): True, (0, 0, 128): True, (44, 36, 216): True,
                   (100, 100, 255): True, (0, 0, 127): False, (0, 0, 60): False,
                   (140, 140, 255): False, (115, 167, 193): False, (200, 0, 255): False,
                   (0, 0, 0): False, YELLOW: False}
        rgba = np.zeros((4, 4 * len(colours), 4), np.uint8)
        for index, colour in enumerate(colours):
            rgba[:, 4 * index:4 * index + 4] = colour + (255,)
        picture = Path(self.picture).with_name("blues.png")
        Image.fromarray(rgba).save(picture)
        icon = icon_pixels(str(picture))
        self.assertTrue(icon.solid.all())
        for index, (colour, player) in enumerate(colours.items()):
            with self.subTest(colour=colour):
                self.assertEqual(icon.player[:, 4 * index:4 * index + 4].all(), player)
                self.assertEqual(icon.player[:, 4 * index:4 * index + 4].any(), player)
                self.assertTrue(is_colour(icon.colour[:, 4 * index:4 * index + 4], colour).all())

    def test_height_follows_the_width(self):
        self.assertEqual(scaled_size((256, 247), 62), (62, 60))
        self.assertEqual(scaled_size((256, 178), 80), (80, 56))
        self.assertEqual(scaled_size((256, 168), 76), (76, 50))
        self.assertEqual(scaled_size((120, 120), 84), (84, 84))
        self.assertEqual(scaled_size((400, 3), 20), (20, 1))

    def test_a_missing_picture_is_said_plainly(self):
        with self.assertRaisesRegex(ValueError, "no such icon"):
            icon_pixels(self.picture + ".not-there")
        with self.assertRaisesRegex(ValueError, "at least 1 pixel wide"):
            Icon(self.picture, width=0)


class IconTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.picture = write_icon(Path(temp.name) / "icon.png")

    def test_icon_lies_above_the_anchor_and_the_canvas_grows_to_hold_it(self):
        before = sprite()
        after = Icon(self.picture, top=60)(before)
        icon = icon_pixels(str(self.picture))
        # 20 pixels to either side of the anchor and 60 above it: 8 more on the
        # left, 8 on the right, 32 on top (whole SLD blocks on the left and on top)
        self.assertEqual((after.width, after.height), (8 + 24 + 8, 32 + 32))
        self.assertEqual(after.anchor, (20, 62))
        x, y = after.anchor
        placed = np.zeros((after.height, after.width), bool)
        placed[y - 60:y - 60 + 24, x - 20:x + 20] = icon.solid
        blue = np.zeros_like(placed)
        blue[y - 60:y - 60 + 24, x - 20:x + 20] = icon.player
        np.testing.assert_array_equal(is_colour(after.image, PLAYER_BLUE), blue)
        np.testing.assert_array_equal(is_colour(after.image, YELLOW), placed & ~blue)
        np.testing.assert_array_equal(is_colour(after.mask, MASK_PLAYER), blue)
        # the unit is where it was, as it was
        unit = (slice(32, 64), slice(8, 32))
        np.testing.assert_array_equal(after.image[unit], before.image)
        np.testing.assert_array_equal(after.mask[unit], before.mask)
        np.testing.assert_array_equal(is_colour(after.mask, MASK_NORMAL)[:32], (placed & ~blue)[:32])
        # and nothing else was drawn
        empty = ~placed
        empty[unit] = False
        self.assertTrue(is_colour(after.image, MAGENTA)[empty].all())
        self.assertTrue(is_colour(after.mask, MASK_EMPTY)[empty].all())

    def test_icon_is_drawn_over_the_unit(self):
        before = sprite(width=64, height=64, anchor=(32, 60))
        after = Icon(self.picture, top=40)(before)
        self.assertEqual((after.width, after.height, after.anchor), (64, 64, (32, 60)))
        icon = icon_pixels(str(self.picture))
        where = (slice(20, 44), slice(12, 52))
        np.testing.assert_array_equal(after.image[where][icon.solid], icon.colour[icon.solid])
        np.testing.assert_array_equal(after.image[where][~icon.solid],
                                      before.image[where][~icon.solid])
        self.assertTrue(is_colour(after.mask[where], MASK_PLAYER)[icon.player].all())
        outside = np.ones((64, 64), bool)
        outside[where] = False
        np.testing.assert_array_equal(after.image[outside], before.image[outside])
        np.testing.assert_array_equal(after.mask[outside], before.mask[outside])

    def test_width_scales_the_icon_around_the_same_place(self):
        after = Icon(self.picture, width=20, top=60)(sprite())
        x, y = after.anchor
        drawn = is_colour(after.image, YELLOW) | is_colour(after.image, PLAYER_BLUE)
        rows, columns = np.nonzero(drawn[:y - 34])          # above the unit
        self.assertEqual((rows.min(), rows.max()), (y - 60 + 2, y - 60 + 9))
        self.assertEqual((columns.min(), columns.max()), (x - 10 + 2, x - 10 + 17))

    def test_shift_moves_the_icon_sideways_and_the_canvas_follows(self):
        centred = Icon(self.picture, top=60)(sprite())
        for shift in (-8, 6):
            with self.subTest(shift=shift):
                after = Icon(self.picture, top=60, shift=shift)(sprite())
                x, y = after.anchor
                drawn = is_colour(after.image, YELLOW) | is_colour(after.image, PLAYER_BLUE)
                columns = np.nonzero(drawn[:y - 34].any(axis=0))[0]          # above the unit
                cx = centred.anchor[0]
                was = np.nonzero((is_colour(centred.image, YELLOW)
                                  | is_colour(centred.image, PLAYER_BLUE))[:y - 34].any(axis=0))[0]
                self.assertEqual((columns.min() - x, columns.max() - x),
                                 (was.min() - cx + shift, was.max() - cx + shift))
        # moved left by 8, the icon reaches 28 left of the anchor (12 in the sprite): the
        # canvas grows by 16 on the left, whole SLD blocks; the unit is where it was
        after = Icon(self.picture, top=60, shift=-8)(sprite())
        self.assertEqual(after.anchor, (28, 62))
        np.testing.assert_array_equal(after.image[32:64, 16:40], sprite().image)

    def test_an_icon_taller_than_its_place_reaches_below_the_anchor(self):
        before = sprite(width=64, height=20, anchor=(32, 16))
        after = Icon(self.picture, top=12)(before)          # 24 rows from 12 above the anchor
        self.assertEqual((after.width, after.height, after.anchor), (64, 28, (32, 16)))

    def test_the_games_icons_come_out_at_the_old_tools_sizes(self):
        for name, width, size in (("folded-hands.256x247_blue.png", 62, (62, 60)),
                                  ("0001_no_alpha3_cropped_borderize_alpha255.png", None, (120, 120)),
                                  ("5896_floink_contour2_0.png", 84, (84, 84)),
                                  ("rhinoceros.256x168_contour1.png", 76, (76, 50)),
                                  ("elephant.256x178_contour1.png", 80, (80, 56))):
            with self.subTest(icon=name):
                icon = Icon(ICONS / name, width).pixels()
                self.assertEqual((icon.width, icon.height), size)
                self.assertGreater(icon.solid.sum(), icon.solid.size // 4)
                self.assertFalse((icon.player & ~icon.solid).any())
        # blue sleeves and a blue rim: the player's colour; the animals have none
        self.assertGreater(Icon(ICONS / "folded-hands.256x247_blue.png", 62).pixels().player.sum(), 200)
        self.assertEqual(Icon(ICONS / "elephant.256x178_contour1.png", 80).pixels().player.sum(), 0)


@unittest.skipUnless(smxconv is not None, "the smx-converter was not found")
class IconSldTests(unittest.TestCase):
    """SLD -> pictures -> icon -> SLD: the unit comes back exactly, the icon as it was drawn."""

    def test_from_sld_to_sld(self):
        from test_sld_steps import laid, write_unit

        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "unit.sld"
            write_unit(source)
            picture = write_icon(Path(temp) / "icon.png")
            lines = []
            result = run(source, Path(temp) / "out", [Icon(picture, top=80)], to_sld=True,
                         log=lines.append)
            was, now = smxconv.read_sprite(source), smxconv.read_sprite(result.sld)
            icon = icon_pixels(str(picture))
        self.assertTrue(any("taken unchanged" in line for line in lines), lines)
        self.assertEqual(len(now.frames), len(was.frames))
        for old, new in zip(was.frames, now.frames):
            # the unit, in every layer
            alpha = laid(new.alpha, new, old)
            np.testing.assert_array_equal(alpha, old.alpha)
            np.testing.assert_array_equal(laid(new.rgb, new, old)[alpha], old.rgb[alpha])
            np.testing.assert_array_equal(laid(new.player, new, old)[alpha], old.player[alpha])
            np.testing.assert_array_equal(laid(new.shadow, new, old), old.shadow)
            # the icon: 80 pixels above the anchor, well clear of the unit
            where = (slice(new.anchor_y - 80, new.anchor_y - 80 + icon.height),
                     slice(new.anchor_x - 20, new.anchor_x + 20))
            np.testing.assert_array_equal(new.alpha[where], icon.solid)
            # blue is the player's colour at full strength, yellow is not his at all
            np.testing.assert_array_equal(new.player[where], np.where(icon.player, 255, 0))
            plain = icon.solid & ~icon.player
            # (an SLD keeps 5 or 6 bits of each colour)
            self.assertLessEqual(np.abs(new.rgb[where][plain].astype(int) - YELLOW).max(), 8)
            self.assertFalse(new.shadow[where].any())
            # and nothing else is new
            outside = np.ones(new.alpha.shape, bool)
            outside[where] = False
            left, top = new.anchor_x - old.anchor_x, new.anchor_y - old.anchor_y
            outside[top:top + old.height, left:left + old.width] = False
            self.assertFalse(new.alpha[outside].any() or new.shadow[outside].any())


if __name__ == "__main__":
    unittest.main()
