"""The farms around the dark age town center against the output of the old tool.

Needs ``input_data/5_buildings_walls/town_center_dark`` next to the project folder; skipped without it.
``...-astra`` is the source project the old tool worked on, ``...-farms`` what
it made of it, and ``...-astra2`` the same town center with its final damage
masks, as an SLX project and as an SLD.

Laid over each other at their anchors, old and new differ in three ways, each
on purpose:

* the canvas - ours holds the lines, which reach half their width beyond the
  farms, and grows by whole SLD blocks: 3 to 6 pixels more on the left and on
  top, 3 on the right and at the bottom;
* the lines - the old tool gave every farm a band of its own inside the farm,
  which doubled the line between two farms and made the two lower edges a step
  thicker than the upper ones. Ours is one line of one thickness on the farms'
  edges. Nothing differs further than a few pixels from those lines;
* what the lines are drawn on - the old tool told that from the picture's
  colour: it stopped at the building's darker shadows and drew over a few
  bright pixels of the building. Ours go through shadows and leave the
  building alone.
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from helpers import grown, is_colour
from mandala import FarmOutlines, run, sld, slx
from mandala.compare import differing, on_common_canvas
from mandala.frame import MASK_NORMAL, MASK_PLAYER, MASK_SHADOW

DATA = Path(__file__).resolve().parents[2] / "input_data" / "5_buildings_walls" / "town_center_dark"
NAME = "b_dark_town_center_age1_main_x2"
ORG = DATA / f"{NAME}-astra" / f"{NAME}.slx"
OLD = DATA / f"{NAME}-farms" / f"{NAME}.slx"
FINAL = DATA / f"{NAME}-astra2"
FINAL_SLD = FINAL / "b_dark_town_center_age1_main_x2.sld"

try:
    smxconv = sld._smxconv()
except sld.ConverterNotFound:
    smxconv = None

LINE_TOLERANCE = 4      # the old bands reach 3.3 pixels further into a farm than our lines


def building(frame):
    return is_colour(frame.mask, MASK_NORMAL) | is_colour(frame.mask, MASK_PLAYER)


@unittest.skipUnless(ORG.is_file() and OLD.is_file(), "reference data not available")
class TownCenterReferenceTests(unittest.TestCase):
    def test_against_the_old_tool(self):
        org, old = slx.read_project(ORG), slx.read_project(OLD)
        self.assertEqual([(e.image_name, e.mask_name) for e in org.entries],
                         [(e.image_name, e.mask_name) for e in old.entries])
        farms = FarmOutlines()
        for index, (entry, old_entry) in enumerate(zip(org.entries, old.entries), start=1):
            frame, was = org.load(entry), old.load(old_entry)
            new = farms(frame)

            # the canvas: the old one and half a line more, in whole SLD blocks
            # on the left and on top
            extra = (new.anchor[0] - was.anchor[0], new.anchor[1] - was.anchor[1])
            self.assertTrue(3 <= extra[0] < 7 and 3 <= extra[1] < 7, f"frame {index}: {extra}")
            self.assertEqual((new.width - new.anchor[0], new.height - new.anchor[1]),
                             (was.width - was.anchor[0] + 3, was.height - was.anchor[1] + 3))
            left, top = new.anchor[0] - frame.anchor[0], new.anchor[1] - frame.anchor[1]
            self.assertEqual((left % 4, top % 4), (0, 0), f"frame {index}")

            # the lines lie on the ground and nowhere else ...
            source = frame.padded(left=left, top=top, right=new.width - left - frame.width,
                                  bottom=new.height - top - frame.height)
            lines = farms.lines(new)
            ground = ~building(source)
            changed = differing(new.image, source.image) | differing(new.mask, source.mask)
            self.assertFalse((changed & ~(lines & ground)).any(), f"frame {index}")
            on_lines = lines & ground
            self.assertTrue(is_colour(new.image, (0, 0, 0))[on_lines].all(), f"frame {index}")
            self.assertTrue(is_colour(new.mask, MASK_SHADOW)[on_lines].all(), f"frame {index}")
            # ... also where the building's shadow falls on them
            self.assertGreater((lines & is_colour(source.mask, MASK_SHADOW)).sum(), 1000)

            # against the old output: the same damage mask, and no difference
            # further than a few pixels from the lines
            new, was = on_common_canvas(new, was)
            np.testing.assert_array_equal(new.damage, was.damage)
            near_lines = grown(farms.lines(new), LINE_TOLERANCE)
            differs = differing(new.image, was.image) | differing(new.mask, was.mask)
            self.assertTrue(differs.any())
            self.assertFalse((differs & ~near_lines).any(), f"frame {index}")
            # the old tool drew over four pixels of the building, we over none
            source, _ = on_common_canvas(source, was)
            walls = building(source)
            self.assertEqual(int((differing(was.image, source.image) & walls).sum()), 4)
            self.assertFalse((differing(new.image, source.image) & walls).any())

    @unittest.skipUnless(FINAL.is_dir(), "reference data not available")
    def test_the_final_town_center_keeps_its_building_and_damage_masks(self):
        project = slx.read_project(FINAL)
        frame = project.load(project.entries[0])
        self.assertIsNotNone(frame.damage)
        self.assertIsNotNone(frame.sld_damage)
        with tempfile.TemporaryDirectory() as temp:
            result = run(FINAL, temp, [FarmOutlines()])
            written = slx.read_project(result.slx)
            self.assertEqual({path.name for path in written.folder.iterdir()},
                             {f"{written.name}.slx"} | {f"{written.name}_01{kind}.png" for kind in
                                                        ("", "d", "d_dmg", "d_dmg_sld")})
            new = written.load(written.entries[0])
        left, top = new.anchor[0] - frame.anchor[0], new.anchor[1] - frame.anchor[1]
        own = (slice(top, top + frame.height), slice(left, left + frame.width))
        walls = building(frame)
        np.testing.assert_array_equal(new.image[own][walls], frame.image[walls])
        np.testing.assert_array_equal(new.mask[own][walls], frame.mask[walls])
        # the damage masks: as they were, with nothing around them
        for grown_mask, was in ((new.damage, frame.damage), (new.sld_damage, frame.sld_damage)):
            np.testing.assert_array_equal(grown_mask[own], was)
            around = np.ones(grown_mask.shape[:2], bool)
            around[own] = False
            self.assertEqual(len(np.unique(grown_mask[around], axis=0)), 1)
        self.assertGreater(len(np.unique(frame.damage.reshape(-1, 3), axis=0)), 100)

    @unittest.skipUnless(FINAL_SLD.is_file() and smxconv is not None,
                         "reference data or the smx-converter not available")
    def test_from_its_sld_the_final_town_center_comes_back_exactly(self):
        farms = FarmOutlines()
        lines = []
        with tempfile.TemporaryDirectory() as temp:
            result = run(FINAL_SLD, temp, [farms], to_sld=True, log=lines.append)
            project = slx.read_project(result.slx)
            frame = project.load(project.entries[0])
            old = smxconv.read_sprite(FINAL_SLD).frames[0]
            new = smxconv.read_sprite(result.sld).frames[0]
        self.assertTrue(any("taken unchanged" in line for line in lines), lines)

        def laid(layer):
            """A layer of the old frame on the canvas of the new one, by their anchors."""
            canvas = np.zeros(new.alpha.shape + layer.shape[2:], layer.dtype)
            x, y = new.anchor_x - old.anchor_x, new.anchor_y - old.anchor_y
            box = old.content_box()
            canvas[y + box[1]:y + box[3], x + box[0]:x + box[2]] = layer[box[1]:box[3],
                                                                         box[0]:box[2]]
            return canvas

        # the building, its player colour and its damage mask: as in the SLD
        walls = laid(old.alpha)
        np.testing.assert_array_equal(new.alpha, walls)
        np.testing.assert_array_equal(new.rgb[walls], laid(old.rgb)[walls])
        np.testing.assert_array_equal(new.player, laid(old.player))
        np.testing.assert_array_equal(new.damage_alpha, laid(old.damage_alpha))
        np.testing.assert_array_equal(new.damage[walls], laid(old.damage)[walls])
        # the lines: black on all of the ground they cross, and nothing else is
        # (an SLD's canvas is a whole number of blocks, so a little larger)
        self.assertEqual((new.anchor_x, new.anchor_y), frame.anchor)
        on_lines = np.zeros(new.alpha.shape, bool)
        on_lines[:frame.height, :frame.width] = farms.lines(frame)
        on_lines &= ~walls
        self.assertGreater(on_lines.sum(), 40000)
        np.testing.assert_array_equal(new.shadow == 255, on_lines)
        # the building's shadow: changed only next to a line, where it shares
        # a block of the SLD with it
        changed = (new.shadow != laid(old.shadow)) & ~on_lines
        self.assertFalse((changed & ~grown(on_lines, 3)).any())


if __name__ == "__main__":
    unittest.main()
