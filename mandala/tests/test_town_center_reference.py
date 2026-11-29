"""The farms around the dark age town center against the output of the old tool.

Needs ``input_data/tc-dark`` next to the project folder; skipped without it.
``...-astra`` is the source project, ``...-farms`` what the old tool made of it.

Laid over each other at their anchors, old and new hold the same pixels: the
picture, the data mask and the damage mask. Only the canvas differs - ours
grows by whole SLD blocks, so it is up to 3 pixels larger on the left and on
top, and the anchor is that much further in.
"""
import tempfile
import unittest
from pathlib import Path

from helpers import is_colour
from mandala import FarmOutlines, run, slx
from mandala.compare import compare_frames, compare_projects
from mandala.frame import MASK_SHADOW

NAME = "b_dark_town_center_age1_main_x2"
DATA = Path(__file__).resolve().parents[2] / "input_data" / "tc-dark"
ORG = DATA / f"{NAME}-astra" / f"{NAME}.slx"
OLD = DATA / f"{NAME}-farms" / f"{NAME}.slx"


@unittest.skipUnless(ORG.is_file() and OLD.is_file(), "reference data not available")
class TownCenterReferenceTests(unittest.TestCase):
    def test_against_the_old_tool(self):
        org, old = slx.read_project(ORG), slx.read_project(OLD)
        self.assertEqual([(e.image_name, e.mask_name) for e in org.entries],
                         [(e.image_name, e.mask_name) for e in old.entries])
        for index, (entry, old_entry) in enumerate(zip(org.entries, old.entries), start=1):
            frame, was = org.load(entry), old.load(old_entry)
            self.assertIsNotNone(frame.damage)
            self.assertIsNotNone(was.damage)
            new = FarmOutlines()(frame)

            # the canvas: as the old one, or up to 3 pixels more on the left and on top
            extra = (new.anchor[0] - was.anchor[0], new.anchor[1] - was.anchor[1])
            self.assertTrue(0 <= extra[0] < 4 and 0 <= extra[1] < 4, f"frame {index}: {extra}")
            self.assertEqual((new.width - was.width, new.height - was.height), extra,
                             f"frame {index}")
            left, top = new.anchor[0] - frame.anchor[0], new.anchor[1] - frame.anchor[1]
            self.assertEqual((left % 4, top % 4), (0, 0), f"frame {index}")

            # the pixels: the same, the damage mask included
            difference = compare_frames(index, new, was)
            self.assertTrue(difference.same_pixels,
                            f"frame {index}: {difference.image_pixels} image, "
                            f"{difference.mask_pixels} mask and {difference.damage_pixels} "
                            f"damage mask pixels differ within {difference.box}")

            # and there is something to compare: the farms are there
            drawn = is_colour(new.mask, MASK_SHADOW).sum() - is_colour(frame.mask, MASK_SHADOW).sum()
            self.assertGreater(drawn, 50000, f"frame {index}")

    def test_the_whole_run_writes_the_same_pictures(self):
        with tempfile.TemporaryDirectory() as temp:
            result = run(ORG, temp, [FarmOutlines()])
            names = {path.name for path in result.slx.parent.iterdir()}
            self.assertEqual(names, {f"{NAME}.slx", f"{NAME}_01.png", f"{NAME}_01d.png",
                                     f"{NAME}_01d_dmg.png"})
            differences = list(compare_projects(result.slx, OLD))
            written = slx.read_project(result.slx)
            damage = written.load(written.entries[0]).damage
        self.assertEqual(len(differences), 1)
        self.assertTrue(all(difference.same_pixels for difference in differences))
        # the damage mask was written and compared, not missing on both sides
        self.assertTrue(is_colour(damage, (0, 255, 255)).any())


if __name__ == "__main__":
    unittest.main()
