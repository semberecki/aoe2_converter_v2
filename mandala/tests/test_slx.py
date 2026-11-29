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

    def test_the_result_can_be_given_another_name(self):
        source = write_project(self.temp / "in" / "unit", frames=2)
        slx.read_project(source).original.write_bytes(b"the sld")
        result = process_slx(source, self.temp / "out", [], name="hero")
        self.assertEqual(result, self.temp / "out" / "hero" / "hero.slx")
        self.assertEqual({path.name for path in result.parent.iterdir()},
                         {"hero.slx", "hero_01.bmp", "hero_01d.bmp", "hero_02.bmp",
                          "hero_02d.bmp", "hero.sld.original"})
        self.assertEqual([(entry.image_name, entry.mask_name)
                          for entry in slx.read_project(result).entries],
                         [("hero_01.bmp", "hero_01d.bmp"), ("hero_02.bmp", "hero_02d.bmp")])
        self.assertTrue(all(diff.identical for diff in compare_projects(source, result)))
        for bad in ("", "folder/hero", "hero.slx"):
            with self.subTest(name=bad), self.assertRaises(ValueError):
                process_slx(source, self.temp / "bad", [], name=bad)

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

    def building(self, damage=True) -> Frame:
        """A frame with both damage masks, or with none."""
        image = np.full((6, 8, 3), (10, 20, 30), np.uint8)
        mask = np.full((6, 8, 3), MASK_NORMAL, np.uint8)
        if not damage:
            return Frame(image, mask, (3, 2))
        return Frame(image, mask, (3, 2), np.full((6, 8, 3), (0, 255, 255), np.uint8),
                     np.full((6, 8, 3), (90, 80, 70), np.uint8))

    def write_building(self, folder: Path, ending: str = ".bmp", **options) -> Path:
        with slx.SlxWriter(folder, "house", overwrite=True) as writer:
            writer.add(self.building(**options), "house_01" + ending, "house_01d" + ending)
        return writer.path

    def test_damage_masks_are_named_after_the_data_mask(self):
        self.assertEqual(slx.damage_name("house_01d.bmp"), "house_01d_dmg.bmp")
        self.assertEqual(slx.sld_damage_name("house_01d.png"), "house_01d_dmg_sld.png")

    def test_damage_masks_are_written_and_read_with_the_frame(self):
        path = self.write_building(self.temp / "house")
        self.assertEqual({file.name for file in path.parent.iterdir()},
                         {"house.slx", "house_01.bmp", "house_01d.bmp", "house_01d_dmg.bmp",
                          "house_01d_dmg_sld.bmp"})
        self.assertEqual(path.read_text().split(),          # the .slx file does not list them
                         ["SLX", "0.5", "1", "3,2", "house_01d.bmp", "house_01.bmp"])
        project = slx.read_project(path)
        frame = project.load(project.entries[0])
        np.testing.assert_array_equal(frame.damage, self.building().damage)
        np.testing.assert_array_equal(frame.sld_damage, self.building().sld_damage)
        # a frame without them comes back without them
        plain = slx.read_project(write_project(self.temp / "unit"))
        frame = plain.load(plain.entries[0])
        self.assertIsNone(frame.damage)
        self.assertIsNone(frame.sld_damage)

    def test_pipeline_carries_damage_masks_along(self):
        source = self.write_building(self.temp / "in" / "house")
        result = process_slx(source, self.temp / "out", [lambda frame: frame.padded(left=4)],
                             pictures=".png")
        self.assertEqual({file.name for file in result.parent.iterdir()},
                         {"house.slx", "house_01.png", "house_01d.png", "house_01d_dmg.png",
                          "house_01d_dmg_sld.png"})
        project = slx.read_project(result)
        frame = project.load(project.entries[0])
        self.assertEqual(frame.damage.shape, (6, 12, 3))
        np.testing.assert_array_equal(frame.damage[:, 4:], self.building().damage)
        self.assertTrue((frame.damage[:, :4] == MAGENTA).all())
        np.testing.assert_array_equal(frame.sld_damage[:, 4:], self.building().sld_damage)
        self.assertTrue((frame.sld_damage[:, :4] == 0).all())

    def test_a_replaced_project_does_not_leave_its_damage_masks_behind(self):
        folder = self.temp / "house"
        self.write_building(folder, ".bmp")
        # replaced by the same building in the other format, then by one without damage masks
        self.write_building(folder, ".png")
        self.assertEqual(self.endings(folder), {".png", ".slx"})
        path = self.write_building(folder, ".png", damage=False)
        self.assertEqual({file.name for file in folder.iterdir()},
                         {"house.slx", "house_01.png", "house_01d.png"})
        project = slx.read_project(path)
        self.assertIsNone(project.load(project.entries[0]).damage)

    def test_a_damage_mask_in_the_way_is_not_replaced_unasked(self):
        folder = self.temp / "house"
        folder.mkdir()
        (folder / "house_01d_dmg.bmp").write_bytes(b"left over")
        with self.assertRaises(FileExistsError):
            with slx.SlxWriter(folder, "house") as writer:
                writer.add(self.building(damage=False), "house_01.bmp", "house_01d.bmp")
        self.assertEqual((folder / "house_01d_dmg.bmp").read_bytes(), b"left over")


if __name__ == "__main__":
    unittest.main()
