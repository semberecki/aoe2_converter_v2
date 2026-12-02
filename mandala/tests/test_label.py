import tempfile
import unittest
from pathlib import Path

import numpy as np

from helpers import is_colour
from mandala import Label, Labels, find_label, find_overlay, process_slx, slx
from mandala.frame import (MAGENTA, MASK_EMPTY, MASK_NORMAL, MASK_PLAYER, MASK_SHADOW,
                           SLD_DAMAGE_EMPTY, Frame)
from mandala.label import NO_DAMAGE

SIGN_BLUE = (40, 40, 240)
WHITE = (250, 250, 250)


def foundation(width=80, height=60, anchor=(40, 30)):
    """A building: a patterned block with a shadow strip under it and a damage mask."""
    rows, columns = np.mgrid[0:height, 0:width]
    image = np.full((height, width, 3), MAGENTA, np.uint8)
    mask = np.full((height, width, 3), MASK_EMPTY, np.uint8)
    solid = (rows >= 10) & (rows < 45) & (columns >= 10) & (columns < 70)
    pattern = np.stack([rows * 4 + 10, columns * 3 + 10, (rows + columns) % 150 + 50], axis=2)
    image[solid] = pattern[solid]
    mask[solid] = MASK_NORMAL
    shadow = (rows >= 45) & (rows < 50) & (columns >= 10) & (columns < 70)
    image[shadow] = (100, 0, 100)
    mask[shadow] = MASK_SHADOW
    damage = np.full((height, width, 3), MAGENTA, np.uint8)
    damage[solid] = (0, 200, 200)
    sld_damage = np.zeros((height, width, 3), np.uint8)
    sld_damage[solid] = (8, 8, 8)
    return Frame(image, mask, anchor, damage, sld_damage)


def with_sign(game, noise=True, left=60, top=36, size=16):
    """The game's frame as an old mod has it: palette noise everywhere, a sign at the corner.

    The sign is a player colour panel with a white square in it. Where it is
    put first, it lies partly over the building, its shadow and the ground.
    """
    image, mask = game.image.copy(), game.mask.copy()
    if noise:
        solid = is_colour(mask, MASK_NORMAL)
        noisy = image.astype(int)
        noisy[solid] += 7                                   # what a palette does to every pixel
        noisy[15, 15] += 90                                 # and, here and there, more
        noisy[40, 20] -= 80
        image[solid] = np.clip(noisy, 0, 255).astype(np.uint8)[solid]
    sign = (slice(top, top + size), slice(left, left + size))
    image[sign] = SIGN_BLUE
    mask[sign] = MASK_PLAYER
    middle = (slice(top + 4, top + size - 4), slice(left + 4, left + size - 4))
    image[middle] = WHITE
    mask[middle] = MASK_NORMAL
    damage = game.damage.copy()
    damage[sign] = (0, 255, 255)
    sld_damage = game.sld_damage.copy()
    sld_damage[sign] = (16, 16, 16)
    return Frame(image, mask, game.anchor, damage, sld_damage), sign


class FindLabelTest(unittest.TestCase):
    def test_finds_the_sign_and_nothing_else(self):
        game = foundation()
        old, sign = with_sign(game)
        label = find_label(game, old)
        self.assertEqual(label.pixels, 16 * 16)
        self.assertEqual(label.offset, (60 - 40, 36 - 30))
        self.assertEqual(label.take.shape, (16, 16))
        self.assertTrue(label.take.all())

    def test_laid_on_the_game_frame_only_the_sign_changes(self):
        game = foundation()
        old, sign = with_sign(game)
        new = find_label(game, old)(game)
        self.assertEqual((new.width, new.height, new.anchor), (game.width, game.height, game.anchor))
        changed = (new.image != game.image).any(axis=2) | (new.mask != game.mask).any(axis=2)
        expected = np.zeros(changed.shape, bool)
        expected[sign] = True
        np.testing.assert_array_equal(changed, expected)
        # the sign itself is the old frame's, its damage mask too
        np.testing.assert_array_equal(new.image[sign], old.image[sign])
        np.testing.assert_array_equal(new.mask[sign], old.mask[sign])
        np.testing.assert_array_equal(new.damage[sign], old.damage[sign])
        np.testing.assert_array_equal(new.sld_damage[sign], old.sld_damage[sign])
        # the noise of the old frame is not taken over
        np.testing.assert_array_equal(new.image[15, 15], game.image[15, 15])

    def test_sign_pixels_like_the_game_ones_are_taken_too(self):
        game = foundation()
        old, sign = with_sign(game, noise=False)
        # a pixel of the sign that happens to have the game's colour and kind
        image = old.image.copy()
        mask = old.mask.copy()
        image[37, 61], mask[37, 61] = game.image[37, 61], game.mask[37, 61]
        old = Frame(image, mask, old.anchor, old.damage, old.sld_damage)
        label = find_label(game, old)
        self.assertEqual(label.pixels, 16 * 16)

    def test_frames_on_other_canvases(self):
        """The old mod's frames are cut down to what they show; they are matched at the anchors."""
        game = foundation()
        old, sign = with_sign(game)
        cut = Frame(old.image[5:55, 8:], old.mask[5:55, 8:], (40 - 8, 30 - 5),
                    old.damage[5:55, 8:], old.sld_damage[5:55, 8:])
        label = find_label(game, cut)
        self.assertEqual(label.offset, (20, 6))
        self.assertEqual(label.pixels, 16 * 16)

    def test_a_shadow_it_throws_goes_along_specks_do_not(self):
        game = foundation()
        old, sign = with_sign(game, noise=False)
        image, mask = old.image.copy(), old.mask.copy()
        thrown = (slice(52, 58), slice(10, 30))             # 120 pixels on the bare ground
        speck = (slice(52, 55), slice(40, 43))              # 9 pixels
        for place in (thrown, speck):
            image[place] = (60, 0, 60)
            mask[place] = MASK_SHADOW
        old = Frame(image, mask, old.anchor, old.damage, old.sld_damage)
        new = find_label(game, old)(game)
        np.testing.assert_array_equal(new.image[thrown], old.image[thrown])
        self.assertTrue(is_colour(new.mask[thrown], MASK_SHADOW).all())
        self.assertTrue(is_colour(new.damage[thrown], MAGENTA).all())
        np.testing.assert_array_equal(new.image[speck], game.image[speck])
        self.assertTrue(is_colour(new.mask[speck], MASK_EMPTY).all())

    def test_nothing_added(self):
        game = foundation()
        with self.assertRaises(ValueError):
            find_label(game, game)

    def test_without_the_outline_only_what_stands_out(self):
        """A panel in two pieces (the palisade wall's): taken as it is, nothing between them."""
        game = foundation()
        image, mask = game.image.copy(), game.mask.copy()
        pieces = np.zeros(mask.shape[:2], bool)
        pieces[30:34, 14:30] = True                     # 64 pixels
        pieces[30:34, 40:66] = True                     # 104 pixels, 10 away
        image[pieces], mask[pieces] = SIGN_BLUE, MASK_PLAYER
        image[20, 35] = 255 - image[20, 35]             # the palette's noise, between them
        old = Frame(image, mask, game.anchor, game.damage, game.sld_damage)
        label = find_label(game, old, hull=False)
        self.assertEqual(label.pixels, int(pieces.sum()))
        new = label(game)
        np.testing.assert_array_equal((new.image != game.image).any(axis=2), pieces)
        # with the outline: only the larger piece, and what lies within its outline
        self.assertEqual(find_label(game, old).pixels, 4 * 26)

    def test_without_the_outline_noise_alone_is_nothing(self):
        game = foundation()
        image = game.image.copy()
        image[20, 35] = 255 - image[20, 35]
        old = Frame(image, game.mask, game.anchor, game.damage, game.sld_damage)
        with self.assertRaises(ValueError):
            find_label(game, old, hull=False)


class LabelTest(unittest.TestCase):
    def test_grows_the_canvas_when_needed(self):
        game = foundation()
        for left, top, cut in ((60, 36, (slice(0, 40), slice(0, 64))),      # right and below
                               (2, 2, (slice(8, None), slice(8, None)))):    # left and above
            old, sign = with_sign(game, noise=False, left=left, top=top)
            label = find_label(game, old)
            small = Frame(game.image[cut], game.mask[cut],
                          (40 - (cut[1].start or 0), 30 - (cut[0].start or 0)),
                          game.damage[cut], game.sld_damage[cut])
            new = label(small)
            # grown on the left and on top by whole SLD blocks only
            self.assertEqual((new.anchor[0] - small.anchor[0]) % 4, 0)
            self.assertEqual((new.anchor[1] - small.anchor[1]) % 4, 0)
            x = new.anchor[0] + label.offset[0]
            y = new.anchor[1] + label.offset[1]
            np.testing.assert_array_equal(new.image[y:y + 16, x:x + 16], old.image[sign])

    def test_without_damage_mask_of_its_own(self):
        game = foundation()
        old, sign = with_sign(game, noise=False)
        old = Frame(old.image, old.mask, old.anchor)
        new = find_label(game, old)(game)
        self.assertTrue(is_colour(new.damage[sign], NO_DAMAGE).all())
        self.assertTrue(is_colour(new.sld_damage[sign], SLD_DAMAGE_EMPTY).all())

    def test_on_a_frame_without_damage_mask(self):
        game = foundation()
        old, sign = with_sign(game, noise=False)
        unit = Frame(game.image, game.mask, game.anchor)
        new = find_label(game, old)(unit)
        self.assertIsNone(new.damage)
        self.assertIsNone(new.sld_damage)


class LabelsInThePipelineTest(unittest.TestCase):
    def test_every_frame_gets_its_own(self):
        game = foundation()
        olds = [with_sign(game, left=left)[0] for left in (12, 30, 50)]
        labels = Labels(tuple(find_label(game, old) for old in olds) + (None,))
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            with slx.SlxWriter(temp / "src", "src") as writer:
                for index in range(4):
                    writer.add(game, f"src_{index + 1}.png", f"src_{index + 1}d.png")
            result = process_slx(temp / "src", temp / "out", [labels], workers=1)
            frames = [frame for _entry, frame in slx.read_project(result).frames()]
        for frame, left in zip(frames, (12, 30, 50)):
            old, sign = with_sign(game, left=left)
            np.testing.assert_array_equal(frame.image[sign], old.image[sign])
        np.testing.assert_array_equal(frames[3].image, game.image)

    def test_too_few_labels(self):
        game = foundation()
        labels = Labels((find_label(game, with_sign(game)[0]),))
        with self.assertRaises(ValueError):
            labels(game, 1)


RING_BLUE = (160, 220, 250)
FISH = (200, 120, 40)


def pond(frames=6, anchor=(30, 20)):
    """A fish animation: in frame N a 6 x 4 fish swims N * 8 pixels further right,
    over a strip of shadow; the canvases differ in size from frame to frame."""
    out = []
    for index in range(frames):
        width, height = 60 + index * 4, 40
        image = np.full((height, width, 3), MAGENTA, np.uint8)
        mask = np.full((height, width, 3), MASK_EMPTY, np.uint8)
        image[30:32, :] = (90, 0, 90)
        mask[30:32, :] = MASK_SHADOW
        fish = (slice(18, 22), slice(4 + index * 8, 10 + index * 8))
        image[fish] = FISH
        mask[fish] = MASK_NORMAL
        out.append(Frame(image, mask, anchor))
    return out


def ringed(frame):
    """The frame as the old mod has it: a ring (rows 16 to 23, columns 20 to 40, hollow)
    under the fish, palette noise on the fish."""
    image, mask = frame.image.copy(), frame.mask.copy()
    fish = is_colour(mask, MASK_NORMAL)
    image[fish] = np.clip(image[fish].astype(int) + 9, 0, 255).astype(np.uint8)
    ring = np.zeros(mask.shape[:2], bool)
    ring[16:24, 20:40] = True
    ring[18:22, 22:38] = False
    ring &= ~fish
    image[ring] = RING_BLUE
    mask[ring] = MASK_NORMAL
    return Frame(image, mask, frame.anchor), ring


class OverlayTest(unittest.TestCase):
    def test_finds_the_ring_not_the_fish(self):
        games = pond()
        olds = [ringed(frame)[0] for frame in games]
        overlay = find_overlay(games, olds)
        self.assertEqual(overlay.label.pixels, 20 * 8 - 16 * 4)
        self.assertEqual(overlay.label.offset, (20 - 30, 16 - 20))
        self.assertTrue((overlay.label.image[overlay.label.take] == RING_BLUE).all())

    def test_laid_under_the_fish_and_over_the_shadow(self):
        games = pond()
        olds = [ringed(frame) for frame in games]
        overlay = find_overlay(games, [old for old, _ring in olds])
        for game, (_old, ring) in zip(games, olds):
            new = overlay(game)
            dx, dy = new.anchor[0] - game.anchor[0], new.anchor[1] - game.anchor[1]
            here = new.image[dy:dy + game.height, dx:dx + game.width]
            # the ring where the old frame has it, the game's own fish (not the noisy one) elsewhere
            self.assertTrue((here[ring] == RING_BLUE).all())
            fish = is_colour(game.mask, MASK_NORMAL)
            np.testing.assert_array_equal(here[fish], game.image[fish])

    def test_nothing_that_often(self):
        games = pond()
        olds = [ringed(frame)[0] if index == 0 else frame for index, frame in enumerate(games)]
        with self.assertRaises(ValueError):
            find_overlay(games, olds)

    def test_in_the_pipeline(self):
        games = pond(frames=3, anchor=(30, 20))
        same = [Frame(games[0].image, games[0].mask, games[0].anchor)] * 3
        overlay = find_overlay(same, [ringed(frame)[0] for frame in same])
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            with slx.SlxWriter(temp / "src", "src") as writer:
                for index, frame in enumerate(same):
                    writer.add(frame, f"src_{index + 1}.png", f"src_{index + 1}d.png")
            result = process_slx(temp / "src", temp / "out", [overlay], workers=1)
            frames = [frame for _entry, frame in slx.read_project(result).frames()]
        ring = ringed(same[0])[1]
        for frame in frames:
            dx, dy = frame.anchor[0] - 30, frame.anchor[1] - 20
            here = frame.image[dy:dy + 40, dx:dx + 60]
            self.assertTrue((here[ring] == RING_BLUE).all())


if __name__ == "__main__":
    unittest.main()
