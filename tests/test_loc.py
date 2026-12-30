import subprocess
import unittest
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import count_loc
from scripts.count_loc import _cloc, _extension, count_projects, methodology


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
            "a/VENDOR/Main.PY",
            "app.MiN.Js",
            "index.D.TS",
            "shader.FRAG.QSB",
            "test.PY.bak",
            "main.PYC",
            "launcher",
        ):
            self.assertIsNone(_extension(PurePosixPath(name)), name)
        self.assertEqual(_extension(PurePosixPath("src/ryoku-panorama")), ".bash")
        self.assertEqual(_extension(PurePosixPath("src/x.frag")), ".frag")
        for path in ("main.py", "main.PY", "main.Py", "module.RS", "component.QML"):
            with self.subTest(path=path):
                self.assertEqual(
                    _extension(PurePosixPath(path)), PurePosixPath(path).suffix.lower()
                )
        self.assertEqual(_extension(PurePosixPath("src/page.TsX")), ".tsx")

    def test_nested_source_is_unique_per_blob_and_extension(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            repo = root / "fixture"
            nested = repo / "src" / "commands"
            nested.mkdir(parents=True)
            # The source exceeds the initial transfer filter. It must still
            # reach cloc, while the large non-source blob can stay remote.
            source = "const value = '" + "x" * (130 * 1024) + "';\n"
            for name in ("first.JS", "duplicate.js", "same.ts"):
                (nested / name).write_text(source)
            (nested / "capture.bin").write_bytes(bytes(140 * 1024))
            git = ("-C", repo)
            count_loc._git(*git, "init", "-q")
            count_loc._git(*git, "config", "uploadpack.allowFilter", "true")
            count_loc._git(*git, "add", "src")
            count_loc._git(
                *git,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=test@example.org",
                "commit",
                "--no-gpg-sign",
                "-qm",
                "Nested sources",
            )
            sha = count_loc._git(*git, "rev-parse", "HEAD").decode().strip()
            # Use real Git commands and an offline stand-in for the cloc report.
            tool = root / "cloc.pl"
            tool.write_text(
                """print '{"JavaScript":{"code":1},"TypeScript":{"code":1},"SUM":{"nFiles":2}}';"""
            )
            result = count_loc._count(repo.as_uri(), sha, root, tool)
            self.assertEqual(result, {"JavaScript": 1, "TypeScript": 1})
            for path in (root / "files").iterdir():
                self.assertEqual(path.read_text(), source)
            self.assertEqual(
                sorted(p.suffix for p in (root / "files").iterdir()), [".js", ".ts"]
            )
            tool.write_text("""print '{"JavaScript":{"code":1},"SUM":{"nFiles":1}}';""")
            with (
                TemporaryDirectory() as other,
                self.assertRaisesRegex(RuntimeError, "cloc skipped"),
            ):
                count_loc._count(repo.as_uri(), sha, Path(other), tool)

    def cached(self):
        return {
            "sha": "a" * 40,
            "methodology": methodology(),
            "code": 4,
            "languages": {"Rust": 4},
        }

    @patch("scripts.count_loc._git")
    def test_cache_and_empty(self, git):
        old = {"u/p": self.cached()}
        git.return_value = b"a" * 40 + b"\tHEAD\n"
        self.assertEqual(count_projects(["u/p"], old), old)
        git.assert_called_once_with("ls-remote", "https://github.com/u/p.git", "HEAD")
        git.return_value = b""
        self.assertEqual(count_projects(["u/p"], old)["u/p"]["code"], 0)
        self.assertEqual(count_projects([], old), {})

    def assert_recount(self, entry):
        head = b"a" * 40 + b"\tHEAD\n"
        with (
            patch("scripts.count_loc._git", return_value=head),
            patch("scripts.count_loc._count", return_value={"Rust": 4}) as count,
        ):
            result = count_projects(["u/p"], {"u/p": entry})
        count.assert_called_once()
        self.assertEqual(result["u/p"], self.cached())

    def test_revision_change(self):
        self.assert_recount(self.cached() | {"sha": "b" * 40})

    def test_methodology_change(self):
        entry = self.cached()
        for field, replacement in (
            ("EXTENSIONS", count_loc.EXTENSIONS | {".go"}),
            ("SKIP", count_loc.SKIP | {"bundles"}),
            ("CLOC_URL", "https://example.org/cloc-3.pl"),
            ("CLOC_SHA256", "0" * 64),
        ):
            with self.subTest(field=field), patch.object(count_loc, field, replacement):
                self.assert_recount(entry)
        with patch.object(Path, "read_text", return_value="# revised counting logic"):
            self.assert_recount(entry)

    def test_invalid_cache(self):
        entry = self.cached()
        for bad in (
            None,
            [],
            *({k: v for k, v in entry.items() if k != key} for key in entry),
            entry | {"code": 8},
            entry | {"code": 4.0},
            entry | {"code": 0, "languages": {}},
            entry | {"languages": []},
            entry | {"languages": {"Rust": "4"}},
            entry | {"languages": {"Rust": 5, "Python": -1}},
            entry | {"languages": {"Rust": 3, "Python": True}},
        ):
            with self.subTest(entry=bad):
                self.assert_recount(bad)

    @patch("scripts.count_loc._git", side_effect=subprocess.TimeoutExpired("git", 90))
    def test_failure_propagates(self, git):
        with self.assertRaises(subprocess.TimeoutExpired):
            count_projects(["u/p"], {})

    @patch("scripts.count_loc.urlopen")
    def test_reject_changed_tool(self, fetch):
        fetch.return_value.__enter__.return_value.read.return_value = b"unexpected"
        with TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            _cloc(Path(tmp) / "cloc.pl")
