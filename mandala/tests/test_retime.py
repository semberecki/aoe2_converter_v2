"""Another number of frames: the lists of frames, and frames picked from an SLD as they are.

The tests with SLD files are skipped when the smx-converter is not found.
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from mandala import RangeRing, each, evenly, retime, run, sld
from mandala.retime import frame_order, synced
from test_sld_steps import laid, smxconv, write_unit


class SyncedTests(unittest.TestCase):
    def test_the_frame_lands_on_its_place(self):
        for frames, count, at, to in ((45, 60, 26, 26), (60, 30, 30, 10), (30, 30, 21, 13),
                                      (30, 45, 19, 20), (45, 60, 23, 46), (30, 30, 5, 12)):
            numbers = synced(frames, count, at, to)
            self.assertEqual(len(numbers), count)
            self.assertEqual(numbers[to - 1], at)
            self.assertEqual(numbers[0], 1)
            self.assertEqual(numbers[-1], frames)
            self.assertEqual(numbers, sorted(numbers))       # never back in time

    def test_both_parts_are_spread_evenly(self):
        cavalier = synced(45, 60, 26, 26)
        self.assertEqual(cavalier[:26], each(1, 26))
        self.assertEqual(sorted(set(cavalier[26:])), each(27, 45))   # every frame after shown
        self.assertEqual(synced(60, 30, 30, 10)[:10], [1, 4, 7, 11, 14, 17, 20, 24, 27, 30])
        self.assertEqual(synced(30, 30, 12, 12), each(1, 30))
        held = [cavalier[26:].count(n) for n in range(27, 46)]
        self.assertLessEqual(max(held) - min(held), 1)                # none held much longer

    def test_the_frame_is_not_shown_before_its_place(self):
        janissary = synced(30, 30, 5, 12)
        self.assertEqual(janissary[:12], [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 5])
        kotyan = synced(45, 60, 23, 46)
        self.assertEqual(kotyan.index(23), 45)
        held = [kotyan[:45].count(n) for n in range(1, 23)]
        self.assertLessEqual(max(held) - min(held), 1)
        for frames in (30, 45, 60):
            for count in (30, 45, 60):
                for at in range(2, frames + 1):
                    for to in range(1, count + 1):
                        numbers = synced(frames, count, at, to)
                        self.assertEqual(numbers.index(at), to - 1, (frames, count, at, to))
                        self.assertEqual(numbers, sorted(numbers))

    def test_the_ends(self):
        self.assertEqual(synced(30, 30, 30, 20)[19:], [30] * 11)
        self.assertEqual(synced(30, 20, 10, 20)[-1], 10)
        self.assertEqual(synced(30, 20, 10, 20)[0], 1)

    def test_no_frame_or_place_outside(self):
        for arguments in ((30, 30, 0, 5), (30, 30, 31, 5), (30, 30, 5, 0), (30, 30, 5, 31)):
            with self.assertRaises(ValueError):
                synced(*arguments)


class ListTests(unittest.TestCase):
    def test_each(self):
        self.assertEqual(each(1, 3), [1, 2, 3])
        self.assertEqual(each(2, 3, times=2), [2, 2, 3, 3])
        self.assertEqual(each(4), [4])
        self.assertEqual(each(1, times=3), [1, 1, 1])
        self.assertEqual(each(1, 2) + each(3, 4, times=2), [1, 2, 3, 3, 4, 4])
        self.assertEqual(each(9, 15, step=2), [9, 11, 13, 15])
        self.assertEqual(each(1, 6, step=2, times=2), [1, 1, 3, 3, 5, 5])

    def test_each_takes_no_nonsense(self):
        for arguments in ((0,), (3, 2), (0, 2)):
            with self.assertRaises(ValueError):
                each(*arguments)
        with self.assertRaises(ValueError):
            each(1, 2, times=0)

    def test_evenly(self):
        self.assertEqual(evenly(30, 60), each(1, 30, times=2))
        self.assertEqual(evenly(45, 60)[:8], [1, 2, 3, 3, 4, 5, 6, 6])
        self.assertEqual(evenly(60, 60), each(1, 60))
        self.assertEqual(evenly(45, 30, keep="first")[:6], [1, 2, 4, 5, 7, 8])
        self.assertEqual(evenly(45, 30, keep="first")[-1], 44)
        self.assertEqual(evenly(60, 45, keep="first")[:5], [1, 2, 3, 5, 6])
        self.assertEqual(evenly(60, 30, keep="first"), each(1, 59, step=2))
        self.assertEqual(evenly(30, 60, keep="first"), evenly(30, 60))
        with self.assertRaises(ValueError):
            evenly(30, 60, keep="middle")
        self.assertEqual(evenly(60, 30), list(range(2, 61, 2)))
        self.assertEqual(evenly(1, 4), [1, 1, 1, 1])
        with self.assertRaises(ValueError):
            evenly(0, 60)
        with self.assertRaises(ValueError):
            evenly(30, 0)

    def test_evenly_loses_no_frame_and_ends_on_the_last(self):
        for frames, count in ((30, 60), (45, 60), (7, 60), (60, 61), (60, 45), (60, 7)):
            with self.subTest(frames=frames, count=count):
                got = evenly(frames, count)
                self.assertEqual(len(got), count)
                self.assertEqual(got, sorted(got))
                self.assertEqual(got[-1], frames)
                self.assertGreaterEqual(got[0], 1)
                if count >= frames:
                    self.assertEqual(set(got), set(range(1, frames + 1)))
                    shown = [got.count(number) for number in range(1, frames + 1)]
                    self.assertLessEqual(max(shown) - min(shown), 1)      # none much longer
                else:
                    self.assertEqual(len(set(got)), count)                # none twice

    def test_every_direction_gets_the_same_list_and_the_last_frame_stays(self):
        # 3 directions of 2 frames, and one frame more
        self.assertEqual(frame_order([1, 1, 2], 7, directions=3), [0, 0, 1, 2, 2, 3, 4, 4, 5, 6])
        self.assertEqual(frame_order([2], 6, directions=3), [1, 3, 5])
        # a hero's 16 x 30 + 1 as a unit's 16 x 60 + 1
        order = frame_order(evenly(30, 60), 481)
        self.assertEqual(len(order), 961)
        self.assertEqual(order[:4] + order[58:62] + order[-3:], [0, 0, 1, 1, 29, 29, 30, 30,
                                                                 479, 479, 480])

    def test_a_frame_a_direction_does_not_have(self):
        for pattern, frames in (([3], 7), ([0], 7), ([1], 2)):
            with self.assertRaises(ValueError):
                frame_order(pattern, frames, directions=3)


@unittest.skipUnless(smxconv is not None, "the smx-converter was not found")
class PickFramesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.source = self.temp / "hero.sld"
        # seven different frames: 3 directions of 2, and one more
        write_unit(self.source, shifts=(0, 5, 2, 7, 1, 6, 3))
        self.was = smxconv.read_sprite(self.source).frames

    def assert_as_it_was(self, new, old):
        """``new`` is ``old`` in every layer, on a canvas cut down to what is drawn."""
        old = old.cropped(align=4).padded(4)
        self.assertEqual((new.anchor_x, new.anchor_y), (old.anchor_x, old.anchor_y))
        for layer in ("alpha", "rgb", "player", "shadow"):
            np.testing.assert_array_equal(getattr(new, layer), getattr(old, layer), layer)

    def test_the_number_of_frames_of_a_file(self):
        self.assertEqual(sld.frame_count(self.source), 7)
        other = self.temp / "other.sld"
        other.write_bytes(b"not a sprite at all")
        with self.assertRaises(sld.SldError):
            sld.frame_count(other)
        with self.assertRaises(sld.SldError):
            sld.frame_count(self.temp / "missing.sld")

    def test_frames_come_over_as_they_are(self):
        order = [0, 0, 1, 6, 3, 3]
        picked = sld.pick_frames(self.source, self.temp / "out" / "unit.sld", order)
        self.assertEqual(picked.path, self.temp / "out" / "unit.sld")
        self.assertEqual(picked.frames, 6)
        self.assertGreater(picked.blocks, 0)
        self.assertEqual(picked.packed_anew, 0)             # byte for byte the source's blocks
        self.assertEqual(sld.frame_count(picked.path), 6)
        self.assertEqual([path.name for path in picked.path.parent.iterdir()], ["unit.sld"])
        now = smxconv.read_sprite(picked.path).frames
        self.assertEqual(len(now), 6)
        for index, new in zip(order, now):
            self.assert_as_it_was(new, self.was[index])
        # the same frame twice is the same bytes twice
        self.assertFalse(np.array_equal(self.was[0].alpha, self.was[1].alpha))
        np.testing.assert_array_equal(now[0].rgb, now[1].rgb)

    def test_moved_by_any_number_of_pixels_block_for_block(self):
        moved = sld.move(self.source, self.temp / "out" / "moved.sld", right=-3, down=55)
        self.assertEqual(moved.frames, 7)
        self.assertEqual(moved.packed_anew, 0)              # byte for byte the source's blocks
        now = smxconv.read_sprite(moved.path).frames
        for new, old in zip(now, self.was):
            old = old.cropped(align=4).padded(4)
            self.assertEqual((new.anchor_x, new.anchor_y), (old.anchor_x + 3, old.anchor_y - 55))
            np.testing.assert_array_equal(new.rgb, old.rgb)
            np.testing.assert_array_equal(new.alpha, old.alpha)
        with self.assertRaises(FileExistsError):
            sld.move(self.source, moved.path, down=1)

    def test_nothing_existing_is_replaced_unasked(self):
        target = self.temp / "unit.sld"
        sld.pick_frames(self.source, target, [0])
        with self.assertRaises(FileExistsError):
            sld.pick_frames(self.source, target, [1, 2])
        self.assertEqual(sld.frame_count(target), 1)
        sld.pick_frames(self.source, target, [1, 2], overwrite=True)
        self.assertEqual(sld.frame_count(target), 2)

    def test_what_cannot_be_done_writes_nothing(self):
        target = self.temp / "unit.sld"
        for frames in ([7], [-1], []):
            with self.assertRaises(ValueError):
                sld.pick_frames(self.source, target, frames)
        with self.assertRaises(ValueError):
            sld.pick_frames(self.source, self.temp / "unit.slx", [0])
        with self.assertRaises(sld.SldError):
            sld.pick_frames(self.temp / "missing.sld", target, [0])
        self.assertEqual([path.name for path in self.temp.iterdir()], ["hero.sld"])

    def test_another_number_of_frames_and_then_a_ring(self):
        # every frame of the 3 directions twice; the seventh stays the last
        picked = retime(self.source, self.temp / "retimed" / "unit.sld", each(1, 2, times=2),
                        directions=3)
        order = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6]
        self.assertEqual((picked.frames, picked.packed_anew), (13, 0))
        lines = []
        result = run(picked.path, self.temp / "out", [RangeRing(0.5)], to_sld=True,
                     log=lines.append)
        self.assertEqual(result.frames, 13)
        self.assertTrue(any("taken unchanged" in line for line in lines), lines)
        now = smxconv.read_sprite(result.sld).frames
        self.assertEqual(len(now), 13)
        for index, new in zip(order, now):
            old = self.was[index]
            # the unit as the hero's file has it, under a ring that keeps clear of it
            alpha = laid(new.alpha, new, old)
            np.testing.assert_array_equal(alpha, old.alpha)
            np.testing.assert_array_equal(laid(new.rgb, new, old)[alpha], old.rgb[alpha])
            np.testing.assert_array_equal(laid(new.player, new, old)[alpha], old.player[alpha])
            np.testing.assert_array_equal(laid(new.shadow, new, old), old.shadow)
            self.assertEqual(int(new.alpha.sum()), int(old.alpha.sum()))
            self.assertGreater(int((new.shadow > 0).sum()), int((old.shadow > 0).sum()))


if __name__ == "__main__":
    unittest.main()
