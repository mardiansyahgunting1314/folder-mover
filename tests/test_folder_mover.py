import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "folder-mover"))

from main import FolderMover, MoveConfig, main  # noqa: E402


class FolderMoverTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "src"
        self.dst = self.root / "dst"
        self.write(self.src / "a" / "new.txt", "new")
        self.write(self.src / "a" / ".DS_Store", "")
        self.write(self.src / "b" / "same.txt", "from source")
        self.write(self.dst / "b" / "same.txt", "keep me")
        quiet = contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)

    @staticmethod
    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def snapshot(self):
        return sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*"))

    def run_mover(self, dry_run=False):
        return FolderMover(MoveConfig(self.src, self.dst, dry_run)).run()

    def test_moves_without_overwriting(self):
        stats = self.run_mover()
        self.assertEqual((stats.moved, stats.skipped, stats.removed, stats.failed),
                         (1, 1, 1, 0))
        self.assertEqual((self.dst / "a" / "new.txt").read_text(), "new")
        self.assertEqual((self.dst / "b" / "same.txt").read_text(), "keep me")
        self.assertEqual((self.src / "b" / "same.txt").read_text(), "from source")
        self.assertFalse((self.src / "a").exists())
        self.assertTrue(self.src.is_dir())

    def test_dry_run_changes_nothing(self):
        before = self.snapshot()
        stats = self.run_mover(dry_run=True)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((stats.moved, stats.removed), (1, 1))

    def test_broken_symlink_at_destination_is_kept(self):
        (self.dst / "a").mkdir(parents=True)
        (self.dst / "a" / "new.txt").symlink_to(self.root / "missing")
        self.run_mover()
        self.assertTrue((self.dst / "a" / "new.txt").is_symlink())
        self.assertTrue((self.src / "a" / "new.txt").is_file())

    def test_file_blocking_a_folder_is_reported(self):
        self.write(self.dst / "a", "a file")
        stats = self.run_mover()
        self.assertEqual(stats.failed, 1)
        self.assertTrue((self.src / "a" / "new.txt").is_file())

    def test_refuses_overlapping_paths(self):
        before = self.snapshot()
        for destination in (self.src, self.src / "inside", self.root):
            self.assertEqual(main([str(self.src), str(destination)]), 1)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
