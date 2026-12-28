import tempfile
import unittest
from pathlib import Path

from organizer import build_move_plan, category_for_file, organize_files


class CategoryTests(unittest.TestCase):
    def test_known_extensions_are_case_insensitive(self):
        self.assertEqual(category_for_file(Path("PHOTO.JPG")), "Images")
        self.assertEqual(category_for_file(Path("notes.PDF")), "Documents")

    def test_unknown_and_extensionless_files_go_to_other(self):
        self.assertEqual(category_for_file(Path("data.custom")), "Other")
        self.assertEqual(category_for_file(Path("README")), "Other")


class PlanningTests(unittest.TestCase):
    def test_plan_groups_files_and_ignores_directories(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "photo.png").write_text("image")
            (root / "notes.txt").write_text("text")
            (root / "subfolder").mkdir()
            plan = build_move_plan(root)
            self.assertEqual(len(plan), 2)
            destinations = {item.destination.parent.name for item in plan}
            self.assertEqual(destinations, {"Images", "Documents"})

    def test_dry_run_does_not_change_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "photo.png"
            source.write_text("image")
            plan = organize_files(root)
            self.assertEqual(len(plan), 1)
            self.assertTrue(source.exists())
            self.assertFalse((root / "Images").exists())

    def test_existing_destination_gets_numbered_name(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "Images").mkdir()
            (root / "Images" / "photo.png").write_text("old")
            (root / "photo.png").write_text("new")
            plan = build_move_plan(root)
            self.assertEqual(plan[0].destination.name, "photo (1).png")

    def test_apply_moves_files_into_category(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "report.pdf"
            source.write_text("report")
            organize_files(root, dry_run=False)
            self.assertFalse(source.exists())
            self.assertEqual((root / "Documents" / "report.pdf").read_text(), "report")

    def test_apply_does_not_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            images = root / "Images"
            images.mkdir()
            (images / "photo.png").write_text("keep")
            (root / "photo.png").write_text("move")
            organize_files(root, dry_run=False)
            self.assertEqual((images / "photo.png").read_text(), "keep")
            self.assertEqual((images / "photo (1).png").read_text(), "move")

    def test_missing_folder_raises_clear_error(self):
        with tempfile.TemporaryDirectory() as temporary:
            missing = Path(temporary) / "missing"
            with self.assertRaises(FileNotFoundError):
                build_move_plan(missing)

    def test_file_path_raises_not_a_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            file_path = Path(temporary) / "file.txt"
            file_path.write_text("x")
            with self.assertRaises(NotADirectoryError):
                build_move_plan(file_path)


if __name__ == "__main__":
    unittest.main()
