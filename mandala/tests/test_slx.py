import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from mandala import slx
from mandala.compare import compare_projects
from mandala.frame import MAGENTA, MASK_EMPTY, MASK_NORMAL, Frame
from mandala.pipeline import process_slx


def write_project(folder: Path, name: str = "unit", frames: int = 3) -> Path:
    """A small project whose frames differ in size, content and anchor."""
    with slx.SlxWriter(folder, name) as writer:
        for i in range(frames):
            width, height = 8 + 2 * i, 6 + i
            image = np.full((height, width, 3), MAGENTA, np.uint8)
            mask = np.full((height, width, 3), MASK_EMPTY, np.uint8)
            image[1:4, 2:5] = (10 * i, 20, 30)
            mask[1:4, 2:5] = MASK_NORMAL
            writer.add(Frame(image, mask, (3 + i, 2)), f"{name}_{i + 1:02d}.bmp",
                       f"{name}_{i + 1:02d}d.bmp")
    return writer.path


class SlxTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)

    def test_index_file_format(self):
        path = write_project(self.temp / "unit", frames=2)
        self.assertEqual(path.read_bytes(),
                         b"SLX 0.5\r\n2\r\n"
                         b"3,2\r\nunit_01d.bmp\r\nunit_01.bmp\r\n"
                         b"4,2\r\nunit_02d.bmp\r\nunit_02.bmp\r\n")

    def test_read_back_what_was_written(self):
        path = write_project(self.temp / "unit")
        project = slx.read_project(path)
        self.assertEqual(project.name, "unit")
        self.assertEqual(project.header, "SLX 0.5")
        self.assertEqual([entry.anchor for entry in project.entries], [(3, 2), (4, 2), (5, 2)])
        entry, frame = list(project.frames())[2]
        self.assertEqual(entry.image_name, "unit_03.bmp")
        self.assertEqual((frame.width, frame.height), (12, 8))
        self.assertEqual(tuple(frame.image[1, 2]), (20, 20, 30))
        self.assertEqual(tuple(frame.mask[1, 2]), MASK_NORMAL)
        self.assertEqual(tuple(frame.mask[0, 0]), MASK_EMPTY)

    def test_a_folder_with_one_slx_file_names_the_project(self):
        path = write_project(self.temp / "unit")
        self.assertEqual(slx.read_project(self.temp / "unit").path, path)

    def test_nothing_existing_is_replaced_unless_asked(self):
        write_project(self.temp / "unit")
        with self.assertRaises(FileExistsError):
            write_project(self.temp / "unit")
        slx.SlxWriter(self.temp / "unit", "unit", overwrite=True)

    def test_missing_bitmap_and_bad_files_are_reported(self):
        path = write_project(self.temp / "unit")
        (self.temp / "unit" / "unit_02.bmp").unlink()
        project = slx.read_project(path)
        with self.assertRaises(slx.SlxError):
            project.load(project.entries[1])
        bad = self.temp / "bad.slx"
        bad.write_text("not an slx file\n")
        with self.assertRaises(slx.SlxError):
            slx.read_project(bad)

    def test_pipeline_without_operations_copies_the_project(self):
        source = write_project(self.temp / "in" / "unit")
        result = process_slx(source, self.temp / "out", [])
        self.assertEqual(result, self.temp / "out" / "unit" / "unit.slx")
        self.assertEqual(result.read_bytes(), source.read_bytes())
        self.assertTrue(all(diff.identical for diff in compare_projects(source, result)))

    def test_pipeline_applies_operations_in_order(self):
        source = write_project(self.temp / "in" / "unit")
        operations = [lambda frame: frame.padded(left=2), lambda frame: frame.padded(top=5)]
        result = slx.read_project(process_slx(source, self.temp / "out", operations))
        self.assertEqual([entry.anchor for entry in result.entries], [(5, 7), (6, 7), (7, 7)])
        self.assertEqual(result.load(result.entries[0]).image.shape, (11, 10, 3))

    def test_pipeline_refuses_to_write_over_its_source(self):
        source = write_project(self.temp / "unit")
        with self.assertRaises(slx.SlxError):
            process_slx(source, self.temp, [], overwrite=True)

    def endings(self, folder: Path):
        return {path.suffix for path in folder.iterdir()}

    def test_pictures_can_be_stored_as_png(self):
        source = write_project(self.temp / "in" / "unit", frames=2)
        result = process_slx(source, self.temp / "out", [], pictures=".png")
        self.assertEqual([(entry.image_name, entry.mask_name)
                          for entry in slx.read_project(result).entries],
                         [("unit_01.png", "unit_01d.png"), ("unit_02.png", "unit_02d.png")])
        self.assertEqual(self.endings(result.parent), {".png", ".slx"})
        with Image.open(result.parent / "unit_01.png") as picture:
            self.assertEqual((picture.format, picture.mode), ("PNG", "RGB"))   # nothing see-through
        self.assertTrue(all(diff.identical for diff in compare_projects(source, result)))
        with self.assertRaises(ValueError):
            process_slx(source, self.temp / "other", [], pictures=".gif")

    def test_replacing_a_result_leaves_one_kind_of_picture(self):
        source = write_project(self.temp / "in" / "unit")
        result = process_slx(source, self.temp / "out", [])             # named as the source: BMP
        self.assertEqual(self.endings(result.parent), {".bmp", ".slx"})
        with self.assertRaises(FileExistsError):
            process_slx(source, self.temp / "out", [], pictures=".png")
        process_slx(source, self.temp / "out", [], overwrite=True, pictures=".png")
        self.assertEqual(self.endings(result.parent), {".png", ".slx"})
        process_slx(source, self.temp / "out", [], overwrite=True, pictures=".bmp")
        self.assertEqual(self.endings(result.parent), {".bmp", ".slx"})

    def test_the_copy_of_the_sld_goes_along(self):
        source = write_project(self.temp / "in" / "unit")
        project = slx.read_project(source)
        self.assertEqual(project.original, source.parent / "unit.sld.original")
        project.original.write_bytes(b"the sld")
        result = process_slx(source, self.temp / "out", [], pictures=".png")
        self.assertEqual((result.parent / "unit.sld.original").read_bytes(), b"the sld")
        with self.assertRaises(FileExistsError):
            process_slx(source, self.temp / "out", [], pictures=".png")

    def test_damage_masks_are_noticed_in_either_format(self):
        project = slx.read_project(write_project(self.temp / "unit"))
        self.assertFalse(project.has_damage_masks())
        (project.folder / "unit_01d_dmg.png").write_bytes(b"")
        self.assertTrue(project.has_damage_masks())


if __name__ == "__main__":
    unittest.main()
