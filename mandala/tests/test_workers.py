"""Frames shared out between several processes: the same files as with one."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mandala import RangeRing, slx, workers
from mandala.pipeline import process_slx

from test_slx import write_project

TILES = 0.5             # a small ring keeps the pictures small


def files(folder: Path) -> dict:
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir())}


class WorkerCountTests(unittest.TestCase):
    def test_a_process_needs_frames_to_do(self):
        self.assertEqual(workers.worker_count(1, 8), 1)
        self.assertEqual(workers.worker_count(3, 8), 1)
        self.assertEqual(workers.worker_count(4, 8), 2)
        self.assertEqual(workers.worker_count(5, 8), 2)
        self.assertEqual(workers.worker_count(960, 8), 8)
        self.assertEqual(workers.worker_count(960, 1), 1)

    def test_left_open_it_is_one_a_core_up_to_the_usual_limit(self):
        with mock.patch.object(workers, "available_cores", return_value=6):
            self.assertEqual(workers.usual(), 6)
            self.assertEqual(workers.worker_count(960), 6)
        with mock.patch.object(workers, "available_cores", return_value=128):
            self.assertEqual(workers.usual(), workers.USUAL_LIMIT)
            self.assertEqual(workers.worker_count(960), workers.USUAL_LIMIT)
            # a number asked for is taken, as far as the system goes along
            self.assertEqual(workers.worker_count(960, 100),
                             workers.WINDOWS_LIMIT if sys.platform == "win32" else 100)

    def test_fewer_than_one_is_refused(self):
        with self.assertRaises(ValueError):
            workers.worker_count(10, 0)

    def test_what_can_be_handed_to_another_process(self):
        self.assertTrue(workers.can_be_sent(RangeRing(TILES)))
        self.assertFalse(workers.can_be_sent(lambda frame: frame))


class SeveralProcessesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.source = write_project(self.temp / "in" / "unit", frames=7)

    def test_same_files_as_with_one_process(self):
        alone = process_slx(self.source, self.temp / "alone", [RangeRing(TILES)],
                            pictures=".png", workers=1)
        shared = process_slx(self.source, self.temp / "shared", [RangeRing(TILES)],
                             pictures=".png", workers=3)
        self.assertEqual(len(slx.read_project(shared).entries), 7)
        self.assertEqual(files(shared.parent), files(alone.parent))

    def test_operations_that_cannot_be_handed_over_are_applied_here(self):
        seen = []

        def note(frame):                    # defined in here: no other process can be given it
            seen.append(frame.anchor)
            return frame.padded(left=4)

        result = slx.read_project(process_slx(self.source, self.temp / "out", [note], workers=3))
        self.assertEqual(seen, [(3 + i, 2) for i in range(7)])
        self.assertEqual([entry.anchor for entry in result.entries], [(7 + i, 2) for i in range(7)])

    def test_what_goes_wrong_in_a_process_is_reported_here(self):
        (self.source.parent / "unit_05.bmp").unlink()
        with self.assertRaises(slx.SlxError) as raised:
            process_slx(self.source, self.temp / "out", [RangeRing(TILES)], workers=3)
        self.assertIn("unit_05.bmp", str(raised.exception))
        # and nothing existing is replaced, whichever process meets it
        process_slx(write_project(self.temp / "again" / "unit", frames=7), self.temp / "kept",
                    [RangeRing(TILES)], workers=3)
        with self.assertRaises(FileExistsError):
            process_slx(self.temp / "again" / "unit", self.temp / "kept", [RangeRing(TILES)],
                        workers=3)

    def test_nothing_is_left_behind(self):
        def job_files():
            return set(Path(tempfile.gettempdir()).glob("mandala-*.job"))

        before = job_files()
        with mock.patch.dict(os.environ, {"OMP_NUM_THREADS": "5"}):
            os.environ.pop("OPENBLAS_NUM_THREADS", None)
            process_slx(self.source, self.temp / "out", [RangeRing(TILES)], workers=2)
            # the settings the processes were started with are this process's own again
            self.assertEqual(os.environ["OMP_NUM_THREADS"], "5")
            self.assertNotIn("OPENBLAS_NUM_THREADS", os.environ)
        self.assertLessEqual(job_files(), before)       # the file the processes started from


if __name__ == "__main__":
    unittest.main()
