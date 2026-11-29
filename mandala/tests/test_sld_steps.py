"""The whole pipeline with the smx-converter: SLD -> pictures -> range ring -> SLD.

Skipped when the smx-converter is not found.

What it is about: the SLD that comes out holds the unit exactly as the SLD that
went in, pixel for pixel in every layer - also what the pictures in between
cannot show (how strong the player colour is, the shadow under the unit) - and
the ring exactly as it was drawn.
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from mandala import FarmOutlines, RangeRing, run, sld, slx
from mandala.farms import outline_pixels
from mandala.range_ring import ring_pixels, ring_reach

try:
    smxconv = sld._smxconv()
except sld.ConverterNotFound:
    smxconv = None

TILES = 0.5             # a small ring keeps the pictures small


def write_unit(path: Path, shifts=(0, 5)) -> None:
    """A small SLD of two frames (one for every shift): a blob with player
    colour of every strength and a shadow that runs on under it."""
    height, width = 48, 64
    yy, xx = np.mgrid[0:height, 0:width]
    frames = []
    for shift in shifts:
        alpha = ((xx - 30 - shift) ** 2 / 20 ** 2 + (yy - 20) ** 2 / 14 ** 2) < 1.0
        rgb = np.zeros((height, width, 3), np.uint8)
        rgb[..., 0] = 40 + xx * 3
        rgb[..., 1] = 200 - yy * 3
        rgb[..., 2] = 70 + (xx * 7 + yy * 3) % 20
        player = np.where(alpha & (xx < 26), 40 + xx * 5, 0).astype(np.uint8)
        grey = (60 + yy * 3).astype(np.uint8)
        rgb[player > 0] = np.repeat(grey[player > 0][:, None], 3, axis=1)
        rgb[~alpha] = 0
        shadow = np.where(yy > 24, np.clip(xx * 3, 1, 200), 0).astype(np.uint8)
        frames.append(smxconv.Frame(32, 30, rgb, alpha, player, shadow))
    smxconv.write_sprite(smxconv.Sprite(frames), path)


def write_building(path: Path) -> None:
    """A small SLD of one frame: a block with a damage mask of many colours."""
    height, width = 48, 64
    yy, xx = np.mgrid[0:height, 0:width]
    alpha = (np.abs(xx - 32) < 20) & (np.abs(yy - 24) < 14)
    rgb = np.zeros((height, width, 3), np.uint8)
    rgb[..., 0] = 40 + xx * 2
    rgb[..., 1] = 190 - yy * 3
    rgb[..., 2] = 60 + (xx * 5 + yy * 3) % 30
    rgb[~alpha] = 0
    damage = np.zeros((height, width, 3), np.uint8)
    damage[..., 0] = xx * 3
    damage[..., 1] = yy * 5
    damage[..., 2] = 255 - xx * 3
    frame = smxconv.Frame(32, 24, rgb, alpha, damage=damage, damage_alpha=alpha.copy())
    smxconv.write_sprite(smxconv.Sprite([frame]), path)


def laid(array, frame, like):
    """A layer of ``frame`` cut to the canvas of the frame ``like``, by their anchors."""
    left, top = frame.anchor_x - like.anchor_x, frame.anchor_y - like.anchor_y
    return array[top:top + like.height, left:left + like.width]


@unittest.skipUnless(smxconv is not None, "the smx-converter was not found")
class SldStepsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.source = self.temp / "unit.sld"
        write_unit(self.source)

    def check_result(self, result_sld: Path, exact: bool) -> None:
        was, now = smxconv.read_sprite(self.source), smxconv.read_sprite(result_sld)
        self.assertEqual(len(now.frames), len(was.frames))
        reach_x, reach_y = ring_reach(TILES)
        for old, new in zip(was.frames, now.frames):
            alpha = laid(new.alpha, new, old)
            np.testing.assert_array_equal(alpha, old.alpha)
            same = (np.array_equal(laid(new.rgb, new, old)[alpha], old.rgb[alpha])
                    and np.array_equal(laid(new.player, new, old)[alpha], old.player[alpha])
                    and np.array_equal(laid(new.shadow, new, old), old.shadow))
            self.assertEqual(same, exact)
            # everything outside the unit's own frame is the ring, as it was drawn
            ring = np.zeros(new.alpha.shape, bool)
            ring[new.anchor_y - reach_y:new.anchor_y + reach_y,
                 new.anchor_x - reach_x:new.anchor_x + reach_x] = ring_pixels(TILES)
            outside = np.ones(new.alpha.shape, bool)
            left, top = new.anchor_x - old.anchor_x, new.anchor_y - old.anchor_y
            outside[top:top + old.height, left:left + old.width] = False
            self.assertTrue((ring & outside).any())
            np.testing.assert_array_equal(new.shadow[outside], np.where(ring, 255, 0)[outside])
            self.assertFalse(new.alpha[outside].any())

    def test_from_sld_to_sld_the_unit_comes_back_exactly(self):
        lines = []
        result = run(self.source, self.temp / "out", [RangeRing(TILES)], to_sld=True,
                     log=lines.append)
        self.assertEqual(result.sld, self.temp / "out" / "unit.sld")
        for project in (self.temp / "out" / "org" / "unit", self.temp / "out" / "unit"):
            self.assertEqual({path.suffix for path in project.iterdir()},
                             {".png", ".slx", ".original"})
            self.assertEqual((project / "unit.sld.original").read_bytes(), self.source.read_bytes())
        self.assertTrue(any("taken unchanged" in line for line in lines), lines)
        self.assertFalse(any("no copy of the original" in line for line in lines), lines)
        self.check_result(result.sld, exact=True)

    def test_everything_written_can_be_given_another_name(self):
        lines = []
        result = run(self.source, self.temp / "out", [RangeRing(TILES)], to_sld=True,
                     log=lines.append, name="hero")
        out = self.temp / "out"
        self.assertEqual(result.sld, out / "hero.sld")
        self.assertEqual(result.slx, out / "hero" / "hero.slx")
        self.assertEqual({path.name for path in out.iterdir()}, {"hero", "hero.sld", "org"})
        self.assertEqual([path.name for path in (out / "org").iterdir()], ["hero"])
        for project in (out / "org" / "hero", out / "hero"):
            names = {path.name for path in project.iterdir()}
            self.assertTrue(all(name.startswith("hero") for name in names), names)
            self.assertEqual((project / "hero.sld.original").read_bytes(), self.source.read_bytes())
        self.assertTrue(any("taken unchanged" in line for line in lines), lines)
        self.check_result(result.sld, exact=True)

    def test_bmp_on_request(self):
        result = run(self.source, self.temp / "out", [RangeRing(TILES)], to_sld=True, png=False)
        for project in (self.temp / "out" / "org" / "unit", self.temp / "out" / "unit"):
            self.assertEqual({path.suffix for path in project.iterdir()},
                             {".bmp", ".slx", ".original"})
        self.check_result(result.sld, exact=True)

    def test_a_project_without_its_sld_is_packed_anew(self):
        project = sld.sld_to_slx(self.source, self.temp / "org", png=False)
        slx.read_project(project).original.unlink()
        lines = []
        result = run(project, self.temp / "out", [RangeRing(TILES)], to_sld=True, log=lines.append)
        self.assertTrue(any("no copy of the original" in line for line in lines), lines)
        self.assertEqual({path.suffix for path in result.slx.parent.iterdir()}, {".png", ".slx"})
        self.check_result(result.sld, exact=False)
        # the converter can still be told where the SLD is
        again = sld.slx_to_sld(result.slx, self.temp / "named", original=self.source)
        self.check_result(again, exact=True)

    def test_frames_are_read_cut_down_to_what_is_drawn(self):
        was = smxconv.read_sprite(self.source).frames
        cut = sld.read_frames(self.source)
        self.assertEqual(len(cut), len(was))
        for full, frame in zip(was, cut):
            self.assertLessEqual((frame.width, frame.height), (full.width, full.height))
            self.assertEqual(int(frame.alpha.sum()), int(full.alpha.sum()))
            # the same pixel lies on the anchor
            left, top = full.anchor_x - frame.anchor_x, full.anchor_y - frame.anchor_y
            np.testing.assert_array_equal(
                frame.alpha, full.alpha[top:top + frame.height, left:left + frame.width])

    def test_several_processes_write_the_same_files(self):
        def everything(out: Path) -> dict:
            return {str(path.relative_to(out)): path.read_bytes()
                    for path in sorted(out.rglob("*")) if path.is_file()}

        self.source.unlink()
        write_unit(self.source, shifts=(0, 5, 2, 7, 1, 6, 3))       # enough frames to share out
        lines = []
        alone = run(self.source, self.temp / "alone", [RangeRing(TILES)], to_sld=True, workers=1)
        shared = run(self.source, self.temp / "shared", [RangeRing(TILES)], to_sld=True,
                     workers=3, log=lines.append)
        self.assertEqual(shared.frames, 7)
        self.assertTrue(any("3 processes" in line for line in lines), lines)
        self.assertTrue(any("taken unchanged" in line for line in lines), lines)
        self.assertEqual(everything(self.temp / "shared"), everything(self.temp / "alone"))
        self.check_result(shared.sld, exact=True)


@unittest.skipUnless(smxconv is not None, "the smx-converter was not found")
class BuildingSldStepsTests(unittest.TestCase):
    """SLD -> pictures -> farm outlines -> SLD, for a building with a damage mask."""

    def test_the_building_and_its_damage_mask_come_back_exactly(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "house.sld"
            write_building(source)
            farm = FarmOutlines(farms=((0, 0),), size=1)        # one tile around the anchor
            result = run(source, Path(temp) / "out", [farm], to_sld=True)
            pictures = {path.name for path in result.slx.parent.iterdir()}
            old = smxconv.read_sprite(source).frames[0]
            new = smxconv.read_sprite(result.sld).frames[0]
        # the damage mask went through the pictures, in both of its forms
        self.assertLessEqual({"house_01d_dmg.png", "house_01d_dmg_sld.png"}, pictures)
        alpha = laid(new.alpha, new, old)
        np.testing.assert_array_equal(alpha, old.alpha)
        np.testing.assert_array_equal(laid(new.rgb, new, old)[alpha], old.rgb[alpha])
        self.assertTrue(old.damage_alpha[alpha].all())
        np.testing.assert_array_equal(laid(new.damage_alpha, new, old), old.damage_alpha)
        np.testing.assert_array_equal(laid(new.damage, new, old)[alpha], old.damage[alpha])
        self.assertGreater(len(np.unique(old.damage[alpha].reshape(-1, 3), axis=0)), 50)
        # around it lies the farm's outline, as it was drawn: the farm reaches
        # 96 and 48 pixels from the anchor, its line 3 pixels further
        outline = np.zeros(new.alpha.shape, bool)
        outline[new.anchor_y - 51:new.anchor_y + 51,
                new.anchor_x - 99:new.anchor_x + 99] = outline_pixels(1)
        self.assertFalse((outline & new.alpha).any())
        np.testing.assert_array_equal(new.shadow, np.where(outline, 255, 0))

    def test_farms_and_a_range_ring_together(self):
        # one after the other on the same frame, as for the town center with its rings
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "house.sld"
            write_building(source)
            operations = [FarmOutlines(farms=((0, 0),), size=1), RangeRing(1), RangeRing(1.5)]
            result = run(source, Path(temp) / "out", operations, to_sld=True)
            old = smxconv.read_sprite(source).frames[0]
            new = smxconv.read_sprite(result.sld).frames[0]
        alpha = laid(new.alpha, new, old)
        np.testing.assert_array_equal(alpha, old.alpha)
        np.testing.assert_array_equal(laid(new.rgb, new, old)[alpha], old.rgb[alpha])
        np.testing.assert_array_equal(laid(new.damage, new, old)[alpha], old.damage[alpha])
        drawn = np.zeros(new.alpha.shape, bool)
        drawn[new.anchor_y - 51:new.anchor_y + 51,
              new.anchor_x - 99:new.anchor_x + 99] = outline_pixels(1)
        for tiles in (1, 1.5):
            reach_x, reach_y = ring_reach(tiles)
            around = (slice(new.anchor_y - reach_y, new.anchor_y + reach_y),
                      slice(new.anchor_x - reach_x, new.anchor_x + reach_x))
            self.assertFalse((drawn[around] & ring_pixels(tiles)).any())      # each on its own ground
            drawn[around] |= ring_pixels(tiles)
        np.testing.assert_array_equal(new.shadow, np.where(drawn, 255, 0))


if __name__ == "__main__":
    unittest.main()
