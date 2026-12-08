import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("manage", ROOT / "scripts" / "manage.py")
manage = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(manage)


class InstallTests(unittest.TestCase):
    def test_communication_profile_installs_dependency_once(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "installed"
            requested = manage.profile_skills(ROOT, "communication")
            manage.install(
                ROOT, manage.load_catalog(ROOT),
                [*requested, "kaushik-replies"], destination,
            )
            self.assertEqual(
                {path.name for path in destination.iterdir()},
                {"slack-triage-monitor", "kaushik-replies"},
            )
            for path in destination.iterdir():
                self.assertTrue(path.is_symlink())
                self.assertEqual(path.resolve(), ROOT / "skills" / path.name)

    def test_later_conflict_prevents_any_installation(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary)
            conflicting = destination / "stacked-mrs"
            conflicting.mkdir()
            sentinel = conflicting / "keep.txt"
            sentinel.write_text("existing installation")
            with self.assertRaisesRegex(ValueError, "Destination conflict"):
                manage.install(
                    ROOT, manage.load_catalog(ROOT),
                    ["review-mr", "stacked-mrs"], destination,
                )
            self.assertFalse((destination / "review-mr").exists())
            self.assertEqual(sentinel.read_text(), "existing installation")


if __name__ == "__main__":
    unittest.main()
