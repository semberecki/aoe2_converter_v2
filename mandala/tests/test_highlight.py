import unittest

import numpy as np

from mandala import highlight as hl


def icon(size=64):
    """A grey square unit on black, alpha 255 but for a player colour patch."""
    rgba = np.zeros((size, size, 4), np.uint8)
    rgba[..., 3] = 255
    rgba[16:48, 16:48, :3] = 150
    rgba[20:24, 20:24, 3] = 40          # player colour mask
    return rgba


class BackgroundTests(unittest.TestCase):
    def test_black_around_the_unit_takes_the_colour(self):
        out = hl.highlight(icon(), hl.BLUE)
        self.assertEqual(tuple(out[2, 2, :3]), hl.BLUE)
        self.assertEqual(tuple(out[60, 5, :3]), hl.BLUE)

    def test_the_unit_and_the_alpha_channel_stay(self):
        before = icon()
        out = hl.highlight(before, hl.BLUE)
        np.testing.assert_array_equal(out[18:46, 18:46], before[18:46, 18:46])
        np.testing.assert_array_equal(out[..., 3], before[..., 3])

    def test_a_large_enclosed_black_gap_takes_the_colour(self):
        rgba = icon()
        rgba[24:40, 24:40, :3] = 0          # 256 pixels of pure black inside the unit
        out = hl.highlight(rgba, hl.RED)
        self.assertEqual(tuple(out[32, 32, :3]), hl.RED)

    def test_a_small_black_spot_stays(self):
        rgba = icon()
        rgba[30:34, 30:34, :3] = 0          # 16 pixels: a detail, not a gap
        out = hl.highlight(rgba, hl.RED)
        self.assertEqual(tuple(out[32, 32, :3]), (0, 0, 0))

    def test_dark_but_not_black_inside_stays(self):
        rgba = icon()
        rgba[24:40, 24:40, :3] = 10         # a black robe: dark, never pure black
        out = hl.highlight(rgba, hl.PURPLE)
        self.assertEqual(tuple(out[32, 32, :3]), (10, 10, 10))

    def test_a_dark_belt_running_into_the_black_stays(self):
        rgba = icon()
        rgba[30:34, 16:48, :3] = 14         # dark, but not nearly black, across the whole unit
        out = hl.highlight(rgba, hl.BLUE)
        self.assertEqual(tuple(out[32, 17, :3]), hl.BLUE)        # its first pixels: the faded outline
        np.testing.assert_array_equal(out[30:34, 22:42], rgba[30:34, 22:42])

    def test_the_faded_edge_gets_the_colour_behind_it(self):
        rgba = icon()
        rgba[16:48, 15, :3] = 24            # half way between DARK and SOFT
        out = hl.highlight(rgba, (100, 0, 0))
        self.assertEqual(tuple(out[30, 15, :3]), (24 + 50, 24, 24))


class HaloTests(unittest.TestCase):
    def hero(self):
        """A grey figure in the middle with a smooth gold glow fading to black around it."""
        size = 96
        y, x = np.mgrid[:size, :size]
        dist = np.maximum(np.abs(x - 48), np.abs(y - 48)) - 16      # 0 at the figure's border
        strength = np.clip(1 - dist / 30, 0, 1) * 0.6
        rgba = np.zeros((size, size, 4), np.uint8)
        rgba[..., 3] = 255
        rgba[..., :3] = np.round(strength[..., None] * np.array(hl.GOLD)).astype(np.uint8)
        figure = dist < 0
        rgba[figure, :3] = (120, 130, 140)
        return rgba, dist

    def test_bright_glow_becomes_the_gold_band(self):
        rgba, dist = self.hero()
        out = hl.highlight(rgba, hl.PURPLE, halo=True)
        y = 48
        x = 48 + 16 + 3                      # 3 pixels out from the figure: bright glow
        self.assertEqual(tuple(out[y, x, :3]), hl.GOLD)

    def test_faint_glow_and_black_become_the_colour(self):
        rgba, dist = self.hero()
        out = hl.highlight(rgba, hl.PURPLE, halo=True)
        self.assertEqual(tuple(out[48, 48 + 16 + 26, :3]), hl.PURPLE)
        self.assertEqual(tuple(out[2, 2, :3]), hl.PURPLE)

    def test_the_figure_stays(self):
        rgba, dist = self.hero()
        out = hl.highlight(rgba, hl.PURPLE, halo=True)
        np.testing.assert_array_equal(out[40:56, 40:56], rgba[40:56, 40:56])

    def test_textured_brown_next_to_the_glow_stays(self):
        rgba, dist = self.hero()
        rng = np.random.default_rng(1)
        hair = (dist >= -4) & (dist < 0)     # a ring of hair: gold in hue, but noisy
        shade = rng.uniform(0.1, 0.35, hair.sum())[:, None]
        rgba[hair, :3] = np.round(shade * np.array(hl.GOLD)).astype(np.uint8)
        out = hl.highlight(rgba, hl.PURPLE, halo=True)
        inner = (dist >= -3) & (dist < -1)
        np.testing.assert_array_equal(out[inner], rgba[inner])


if __name__ == "__main__":
    unittest.main()
