import subprocess
import unittest
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts.count_loc import _cloc, _extension, count_projects


class SourceCounts(unittest.TestCase):
    def test_scope(self):
        for name in (
            "vendor/x.py",
            ".next/x.ts",
            "x.min.js",
            "next-env.d.ts",
            "shader.frag.qsb",
            "tests/fixture.json",
            "a/generated/b.rs",
        ):
            self.assertIsNone(_extension(PurePosixPath(name)))
        self.assertEqual(_extension(PurePosixPath("src/ryoku-panorama")), ".bash")
        self.assertEqual(_extension(PurePosixPath("src/x.frag")), ".frag")

    @patch("scripts.count_loc._git")
    def test_cache_and_empty(self, git):
        old = {"u/p": {"sha": "a" * 40, "code": 4, "languages": {"Rust": 4}}}
        git.return_value = b"a" * 40 + b"\tHEAD\n"
        self.assertEqual(count_projects(["u/p"], old), old)
        git.assert_called_once_with("ls-remote", "https://github.com/u/p.git", "HEAD")
        git.return_value = b""
        self.assertEqual(count_projects(["u/p"], old)["u/p"]["code"], 0)
        self.assertEqual(count_projects([], old), {})

    @patch("scripts.count_loc._git", side_effect=subprocess.TimeoutExpired("git", 90))
    def test_failure_propagates(self, git):
        with self.assertRaises(subprocess.TimeoutExpired):
            count_projects(["u/p"], {})

    @patch("scripts.count_loc.urlopen")
    def test_reject_changed_tool(self, fetch):
        fetch.return_value.__enter__.return_value.read.return_value = b"unexpected"
        with TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            _cloc(Path(tmp) / "cloc.pl")
