"""The mangonel range ring against the output of the old tool.

Needs ``input_data/mango`` next to the project folder; skipped without it.

The old output was made from another extraction of the same sprite (colours
from the SMX palette, frames cut a pixel differently), so the sprite itself
differs from ours. Everything else has to be identical: the ``.slx`` file, the
size of every frame, and every pixel outside the sprite, the ring included.
"""
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

from mandala import slx
from mandala.compare import compare_frames
from mandala.range_ring import RangeRing

NAME = "u_sie_mangonel_idleA_x2"
DATA = Path(__file__).resolve().parents[2] / "input_data" / "mango"
ORG = DATA / "org" / NAME / f"{NAME}.slx"
OLD = DATA / "old" / NAME / f"{NAME}.slx"

SPRITE_MARGIN = 2       # the old extraction's frames reach a pixel further here and there


@unittest.skipUnless(ORG.is_file() and OLD.is_file(), "reference data not available")
class MangonelReferenceTests(unittest.TestCase):
    def test_same_result_as_the_old_tool(self):
        org, old = slx.read_project(ORG), slx.read_project(OLD)
        self.assertEqual(len(org.entries), len(old.entries))
        entries = []
        for index, (entry, old_entry) in enumerate(zip(org.entries, old.entries), start=1):
            frame = org.load(entry)
            new = RangeRing(7)(frame)
            entries.append(replace(entry, anchor=new.anchor))
            diff = compare_frames(index, new, old.load(old_entry))
            self.assertTrue(diff.same_layout, f"frame {index}: size or anchor differs")

            # the sprite is carried over untouched ...
            left, top = new.anchor[0] - frame.anchor[0], new.anchor[1] - frame.anchor[1]
            rows, columns = slice(top, top + frame.height), slice(left, left + frame.width)
            np.testing.assert_array_equal(new.image[rows, columns], frame.image)
            np.testing.assert_array_equal(new.mask[rows, columns], frame.mask)

            # ... and nothing differs from the old output outside of it
            if diff.box is not None:
                x, y = frame.anchor
                self.assertGreaterEqual(diff.box[0], -x - SPRITE_MARGIN, f"frame {index}")
                self.assertGreaterEqual(diff.box[1], -y - SPRITE_MARGIN, f"frame {index}")
                self.assertLess(diff.box[2], frame.width - x + SPRITE_MARGIN, f"frame {index}")
                self.assertLess(diff.box[3], frame.height - y + SPRITE_MARGIN, f"frame {index}")

        with tempfile.TemporaryDirectory() as temp:
            index_file = Path(temp) / f"{NAME}.slx"
            slx.write_index(index_file, org.header, entries)
            self.assertEqual(index_file.read_bytes(), OLD.read_bytes())


if __name__ == "__main__":
    unittest.main()
