"""Tests for command-line configuration and error handling."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from config import parse_settings, print_settings


class ConfigTests(unittest.TestCase):
    """Validate required, optional, and invalid CLI settings."""

    def test_all_settings_are_parsed(self) -> None:
        settings = parse_settings([
            "--package", "demo", "--repository", "https://example.test/api/",
            "--version", "1.2", "--ascii", "--max-depth", "4",
            "--exclude", "skip", "--format", "all",
        ])
        self.assertEqual(settings.package, "demo")
        self.assertEqual(settings.repository, "https://example.test/api")
        self.assertEqual(settings.max_depth, 4)
        self.assertTrue(settings.ascii_tree)

    def test_settings_print_key_value_pairs(self) -> None:
        settings = parse_settings(["--package", "demo"])
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            print_settings(settings)
        self.assertIn("package=demo", output.getvalue())
        self.assertIn("max_depth=3", output.getvalue())

    def test_negative_depth_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "max-depth"):
            parse_settings(["--package", "demo", "--max-depth", "-1"])

    def test_missing_test_repository_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "does not exist"):
            parse_settings(["--package", "demo", "--test-repo", "/missing"])

    def test_existing_test_repository_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            graph_file = Path(folder) / "graph.json"
            graph_file.write_text("{}", encoding="utf-8")
            settings = parse_settings([
                "--package", "demo", "--test-repo", str(graph_file),
            ])
            self.assertEqual(settings.test_repo, graph_file)


if __name__ == "__main__":
    unittest.main()
