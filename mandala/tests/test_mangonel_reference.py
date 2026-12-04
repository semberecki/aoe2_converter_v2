"""The mangonel range ring against the output of the old tool.

Needs ``input_data/4_units_animals/mangonel`` next to the project folder; skipped without it.

The frames list the same bitmaps in the same order. Laid over each other at
their anchors, old and new differ in three ways, each on purpose:

* the canvas - ours grows by whole SLD blocks, so it is up to 3 pixels larger
  on the left and on top, and the anchor is that much further in;
* the sprite - the old output was made from another extraction of it (colours
  from the SMX palette, frames cut a pixel differently); ours is carried over
  from the source unchanged;
* the ring - the old tool put it together from arcs and lines that did not
  quite meet. Ours is the same ring without those flaws, so the two may be no
  more than a pixel apart anywhere.
"""
import unittest
from pathlib import Path

import numpy as np

from helpers import grown, is_colour
from mandala import slx
from mandala.compare import differing, on_common_canvas
from mandala.frame import MASK_SHADOW
from mandala.range_ring import RangeRing, ring_pixels, ring_reach

NAME = "u_sie_mangonel_idleA_x2"
DATA = Path(__file__).resolve().parents[2] / "input_data" / "4_units_animals" / "mangonel"
ORG = DATA / "org" / NAME / f"{NAME}.slx"
OLD = DATA / "old" / NAME / f"{NAME}.slx"

SPRITE_MARGIN = 2       # the old extraction's frames reach a pixel further here and there
RING_TOLERANCE = 1      # pixels between the old ring and ours, at most


@unittest.skipUnless(ORG.is_file() and OLD.is_file(), "reference data not available")
class MangonelReferenceTests(unittest.TestCase):
    def test_against_the_old_tool(self):
        org, old = slx.read_project(ORG), slx.read_project(OLD)
        self.assertEqual([(e.image_name, e.mask_name) for e in org.entries],
                         [(e.image_name, e.mask_name) for e in old.entries])
        reach_x, reach_y = ring_reach(7)
        for index, (entry, old_entry) in enumerate(zip(org.entries, old.entries), start=1):
            frame = org.load(entry)
            new, was = RangeRing(7)(frame), old.load(old_entry)

            # the canvas: as the old one, or up to 3 pixels more on the left and on top
            extra = (new.anchor[0] - was.anchor[0], new.anchor[1] - was.anchor[1])
            self.assertTrue(0 <= extra[0] < 4 and 0 <= extra[1] < 4, f"frame {index}: {extra}")
            self.assertEqual((new.width - was.width, new.height - was.height), extra,
                             f"frame {index}")

            # the sprite is carried over untouched, moved by whole SLD blocks ...
            left, top = new.anchor[0] - frame.anchor[0], new.anchor[1] - frame.anchor[1]
            self.assertEqual((left % 4, top % 4), (0, 0), f"frame {index}")
            rows, columns = slice(top, top + frame.height), slice(left, left + frame.width)
            np.testing.assert_array_equal(new.image[rows, columns], frame.image)
            np.testing.assert_array_equal(new.mask[rows, columns], frame.mask)

            # ... outside of it only the ring differs from the old output ...
            new, was = on_common_canvas(new, was)
            x, y = new.anchor
            ring = np.zeros((new.height, new.width), bool)
            ring[y - reach_y:y + reach_y, x - reach_x:x + reach_x] = ring_pixels(7)
            near_ring = grown(ring, RING_TOLERANCE)
            elsewhere = np.ones(ring.shape, bool)
            elsewhere[max(0, top - SPRITE_MARGIN):top + frame.height + SPRITE_MARGIN,
                      max(0, left - SPRITE_MARGIN):left + frame.width + SPRITE_MARGIN] = False
            np.testing.assert_array_equal(is_colour(new.mask, MASK_SHADOW) & elsewhere, ring)
            changed = (differing(new.image, was.image) | differing(new.mask, was.mask)) & elsewhere
            self.assertFalse((changed & ~near_ring).any(), f"frame {index}")

            # ... and the old ring is nowhere more than a pixel away from ours
            old_ring = is_colour(was.mask, MASK_SHADOW) & elsewhere
            self.assertFalse((old_ring & ~near_ring).any(), f"frame {index}")
            self.assertFalse((ring & ~grown(old_ring, RING_TOLERANCE)).any(), f"frame {index}")


if __name__ == "__main__":
    unittest.main()
