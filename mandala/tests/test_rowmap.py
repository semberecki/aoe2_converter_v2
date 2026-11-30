"""A sprite lowered by another tool, rebuilt from the game's SLD (mandala.rowmap).

The SLD parts are skipped when the smx-converter is not found.
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from mandala import rowmap, sld

try:
    smxconv = sld._smxconv()
except sld.ConverterNotFound:
    smxconv = None


class BlockGridTests(unittest.TestCase):
    def test_whole_blocks_stay(self):
        for shift in (0, 4, 52, 164, -8):
            self.assertEqual(rowmap.on_block_grid(shift, large=True), shift)
            self.assertEqual(rowmap.on_block_grid(shift, large=False), shift)

    def test_the_nearest_whole_block(self):
        self.assertEqual(rowmap.on_block_grid(27, large=False), 28)
        self.assertEqual(rowmap.on_block_grid(25, large=False), 24)
        self.assertEqual(rowmap.on_block_grid(53, large=True), 52)
        self.assertEqual(rowmap.on_block_grid(-5, large=False), -4)

    def test_halfway_small_takes_less_large_twice_its_small_counterpart(self):
        self.assertEqual(rowmap.on_block_grid(26, large=False), 24)
        self.assertEqual(rowmap.on_block_grid(82, large=False), 80)
        self.assertEqual(rowmap.on_block_grid(54, large=True), 56)      # 27 -> 28
        self.assertEqual(rowmap.on_block_grid(62, large=True), 64)      # 31 -> 32
        self.assertEqual(rowmap.on_block_grid(50, large=True), 48)      # 25 -> 24

    def test_plateaus_are_rounded_and_what_lies_between_stretched(self):
        shift = np.full((40, 1), rowmap.NONE, np.int32)
        shift[:20, 0] = 54          # the part above the band
        shift[20:30, 0] = np.arange(10)[::-1] * 5     # squeezed: 45 .. 0
        shift[30:, 0] = 0           # the foot
        out, knots = rowmap.rounded(shift, large=True)
        self.assertEqual(knots, {54: 56})
        self.assertTrue((out[:20] == 56).all())
        self.assertTrue((out[30:] == 0).all())
        self.assertTrue((np.diff(out[:, 0]) <= 0).all())


class LiningUpTests(unittest.TestCase):
    def test_a_band_taken_out_is_found(self):
        rng = np.random.default_rng(3)
        game = rng.integers(0, 255, (60, 4))
        lowered = np.concatenate([game[:20], game[34:]])
        rows, cost = rowmap.column_rows(game, lowered)
        np.testing.assert_array_equal(rows, np.r_[0:20, 34:60])
        self.assertEqual(cost, 0)

    def test_more_rows_than_the_game_has_cannot_be_lined_up(self):
        rows, _cost = rowmap.column_rows(np.zeros((3, 4)), np.zeros((5, 4)))
        self.assertIsNone(rows)

    def test_shifts_never_grow_downwards(self):
        out = rowmap.non_increasing(np.array([5, 5, 3, 4, 0, 1, 0]))
        self.assertTrue((np.diff(out) <= 1e-9).all())
        self.assertAlmostEqual(out.sum(), 18)


class GroundShadowTests(unittest.TestCase):
    def setUp(self):
        self.shadow = np.zeros((40, 60), np.uint8)
        self.shadow[:, :10] = 80                # cast to the left
        self.shadow[10:30, 10:50] = 255         # filled under the wall
        self.shadow[30:32, 10:50] = 150         # its blur in front of the wall
        self.wall = np.zeros((40, 60), bool)
        self.wall[5:30, 10:30] = True           # the left part stands, the right is broken down

    def test_none_of_the_filling_is_seen(self):
        ground, seen = rowmap.ground_shadow(self.shadow, self.wall)
        self.assertEqual(seen, 20 * 20)
        self.assertLess(ground[~self.wall].max(), rowmap.FILLED)
        self.assertFalse(ground[self.wall].any())

    def test_what_shows_takes_the_ground_around_it_smoothly(self):
        ground, _seen = rowmap.ground_shadow(self.shadow, self.wall)
        gap = ground[12:28, 32:48].astype(int)
        self.assertLessEqual(np.abs(np.diff(gap, axis=1)).max(), 10)
        self.assertLessEqual(np.abs(np.diff(gap, axis=0)).max(), 10)

    def test_what_no_ground_reaches_gets_no_shadow(self):
        wall = self.wall.copy()
        wall[12:28, 32:48] = True
        wall[16:24, 36:44] = False      # a courtyard, closed all round
        ground, _seen = rowmap.ground_shadow(self.shadow, wall)
        np.testing.assert_array_equal(ground[16:24, 36:44], 0)

    def test_the_blur_in_front_of_a_standing_wall_stays(self):
        ground, _seen = rowmap.ground_shadow(self.shadow, self.wall)
        np.testing.assert_array_equal(ground[30:32, 10:24], 150)
        np.testing.assert_array_equal(ground[:, :5], 80)


@unittest.skipUnless(smxconv is not None, "the smx-converter was not found")
class RebuildTests(unittest.TestCase):
    """A wall of noise; the lowered one has 14 rows taken out (64 rows from the
    top up), was packed anew and has the ground under it filled with shadow."""
    HEIGHT, WIDTH, ANCHOR = 128, 96, (48, 100)
    BAND = (50, 64)
    HOLE = (slice(40, 46), slice(32, 38))       # in the lowered wall, above the band

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        rng = np.random.default_rng(7)
        height, width = self.HEIGHT, self.WIDTH
        yy, xx = np.mgrid[0:height, 0:width]
        alpha = (xx >= 20) & (xx < 76) & (yy >= 20) & (yy < 100)
        alpha &= ~((yy < 28) & ((xx // 8) % 2 == 1))            # battlements
        rgb = rng.integers(30, 230, (height, width, 3)).astype(np.uint8)
        rgb[~alpha] = 0
        player = np.where(alpha & (yy >= 84) & (yy < 92), 60 + xx, 0).astype(np.uint8)
        self.game_path = self.temp / "game" / "wall_x2.sld"
        self.game_path.parent.mkdir()
        smxconv.write_sprite(smxconv.Sprite([smxconv.Frame(*self.ANCHOR, rgb, alpha, player)]),
                             self.game_path)
        self.game = smxconv.read_sprite(self.game_path).frames[0]
        self.game = self.on_canvas(self.game)

        top, bottom = self.BAND
        keep = np.r_[0:top, bottom:height]
        lowered = {}
        for name in ("rgb", "alpha", "player"):
            layer = getattr(self.game, name)
            moved = np.zeros_like(layer)
            moved[height - len(keep):] = layer[keep]
            lowered[name] = moved
        lowered["alpha"][(xx >= 60)] &= yy[(xx >= 60)] >= 80      # the right end broken down
        lowered["alpha"][self.HOLE] = False         # a piece cut away where the game's wall is whole
        lowered["rgb"][~lowered["alpha"]] = 0
        lowered["player"][~lowered["alpha"]] = 0
        shadow = np.zeros((height, width), np.uint8)
        shadow[60:100, 20:76] = 255                             # the filled ground under it
        shadow[60:100, 4:20] = 80                               # cast to the left
        self.lowered_path = self.temp / "mod" / "wall_x2.sld"
        self.lowered_path.parent.mkdir()
        smxconv.write_sprite(smxconv.Sprite([smxconv.Frame(
            *self.ANCHOR, lowered["rgb"], lowered["alpha"], lowered["player"], shadow)]),
            self.lowered_path)

    def on_canvas(self, frame):
        """A frame read from a file laid onto the full canvas, by its anchor."""
        out = smxconv.Frame(*self.ANCHOR, np.zeros((self.HEIGHT, self.WIDTH, 3), np.uint8),
                            np.zeros((self.HEIGHT, self.WIDTH), bool),
                            np.zeros((self.HEIGHT, self.WIDTH), np.uint8),
                            np.zeros((self.HEIGHT, self.WIDTH), np.uint8))
        top, left = self.ANCHOR[1] - frame.anchor_y, self.ANCHOR[0] - frame.anchor_x
        h, w = frame.alpha.shape
        for name in ("rgb", "alpha", "player", "shadow"):
            layer = getattr(frame, name)
            if layer is not None:
                getattr(out, name)[top:top + h, left:left + w] = layer
        return out

    def rebuilt(self):
        done = rowmap.rebuild(self.game_path, self.lowered_path, self.temp / "out" / "wall_x2.sld")
        return done, self.on_canvas(smxconv.read_sprite(done.path).frames[0])

    def test_the_part_above_moves_by_whole_blocks_with_the_games_pixels(self):
        done, new = self.rebuilt()
        self.assertEqual(done.frames[0].plateaus, {14: 16})
        top, bottom = self.BAND
        standing = np.ones(new.alpha.shape, bool)
        standing[:80, 60:] = False                  # the right end, broken down
        standing[42:48, 32:38] = False              # the hole: 14 rows down in the lowered wall, 16 here
        # the foot: the game's own pixels where they were
        foot = slice(bottom + 4, self.HEIGHT)
        np.testing.assert_array_equal(new.alpha[foot], (self.game.alpha & standing)[foot])
        np.testing.assert_array_equal(new.rgb[foot][new.alpha[foot]],
                                      self.game.rgb[foot][new.alpha[foot]])
        np.testing.assert_array_equal(new.player[foot], np.where(standing, self.game.player, 0)[foot])
        # above the band: the game's pixels 16 rows further up, every one exact
        # (but for the block next to the seam, where rows of the packed-anew
        # lowered wall may line up with a neighbouring row)
        above, was = slice(16, bottom - 8), slice(0, bottom - 8 - 16)
        np.testing.assert_array_equal(new.alpha[above], (self.game.alpha[was] & standing[above]))
        # the blocks round the hole hold see-through pixels now: packed anew
        exact = new.alpha.copy()
        exact[40:52, 32:40] = False
        np.testing.assert_array_equal(new.rgb[above][exact[above]], self.game.rgb[was][exact[above]])
        np.testing.assert_array_equal(new.player[above][exact[above]],
                                      self.game.player[was][exact[above]])
        self.assertFalse(new.alpha[:16].any())

    def test_without_rounding_every_part_stays_at_the_lowered_height(self):
        done = rowmap.rebuild(self.game_path, self.lowered_path, self.temp / "out" / "wall_x2.sld",
                              whole_blocks=False)
        new = self.on_canvas(smxconv.read_sprite(done.path).frames[0])
        self.assertEqual(done.frames[0].plateaus, {14: 14})
        lowered = self.on_canvas(smxconv.read_sprite(self.lowered_path).frames[0])
        np.testing.assert_array_equal(new.alpha, lowered.alpha)
        # the part above the band, 14 rows down: the game's pixels, packed once -
        # as close to them as the lowered wall, which is the same pixels packed once
        above, was = slice(14, self.BAND[1] - 8), slice(0, self.BAND[1] - 8 - 14)
        shown = new.alpha[above]

        def off(frame):
            return np.abs(frame.rgb[above].astype(int) - self.game.rgb[was].astype(int))[shown].mean()
        self.assertLessEqual(off(new), off(lowered) + 0.5)
        player = np.abs(new.player[above].astype(int) - self.game.player[was].astype(int))[shown]
        self.assertLessEqual(player.max(), 2)

    def test_a_hole_in_the_lowered_wall_stays_a_hole(self):
        _done, new = self.rebuilt()
        self.assertFalse(new.alpha[42:48, 32:38].any())                 # rounded: 2 rows lower
        self.assertTrue(new.alpha[40:42, 32:38].all())
        done = rowmap.rebuild(self.game_path, self.lowered_path, self.temp / "height" / "wall_x2.sld",
                              whole_blocks=False)
        self.assertFalse(self.on_canvas(smxconv.read_sprite(done.path).frames[0]).alpha[self.HOLE].any())

    def test_moved_blocks_are_the_games_own(self):
        done, _new = self.rebuilt()
        kept, written = done.blocks["main"]
        self.assertGreater(kept / written, 0.8)
        self.assertLess(done.frames[0].rebuilt_off, done.frames[0].lowered_off)

    def test_the_filled_ground_is_gone(self):
        done, new = self.rebuilt()
        self.assertGreater(done.frames[0].filling_seen, 0)
        self.assertLess(new.shadow[~new.alpha].max(), rowmap.FILLED)
        self.assertFalse(new.shadow[new.alpha].any())
        self.assertTrue((np.abs(new.shadow[60:100, 4:14].astype(int) - 80) <= 2).all())


if __name__ == "__main__":
    unittest.main()
