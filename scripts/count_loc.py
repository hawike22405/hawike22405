"""Count source in selected public default branches, including tests and tools."""

import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from urllib.request import urlopen

CLOC_URL = "https://github.com/AlDanial/cloc/releases/download/v2.12/cloc-2.12.pl"
CLOC_SHA256 = "621592d34f835ef178115a1643f15ebc8e73ec1d47b5484c46376fc15b78f03e"
EXTENSIONS = {
    ".rs",
    ".cu",
    ".py",
    ".sh",
    ".bash",
    ".ps1",
    ".qml",
    ".glsl",
    ".frag",
    ".vert",
    ".lua",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".css",
}
SKIP = {
    "vendor",
    "vendored",
    "third_party",
    "third-party",
    "external",
    "deps",
    "node_modules",
    ".venv",
    "venv",
    "target",
    "dist",
    "build",
    "out",
    "coverage",
    "generated",
    ".next",
    "__pycache__",
}


def _cloc(path):
    if not path.exists():
        with urlopen(CLOC_URL, timeout=25) as response:
            data = response.read(2_000_000)
        if hashlib.sha256(data).hexdigest() != CLOC_SHA256:
            raise ValueError("cloc download failed checksum verification")
        path.write_bytes(data)
    return path


def _extension(path):
    if SKIP.intersection(part.lower() for part in path.parts[:-1]):
        return None
    if path.as_posix() == "src/ryoku-panorama":
        return ".bash"  # Panorama's extensionless Bash launcher
    if re.search(r"\.(min|bundle|generated|gen|d)\.", path.name.lower()):
        return None
    return path.suffix if path.suffix in EXTENSIONS else None


def _git(*args):
    return subprocess.check_output(["git", *args], timeout=90, stdin=subprocess.DEVNULL)


def _count(url, sha, folder, tool):
    # Bare clones never check out filters, submodules or symlinks. Present only
    # regular source blobs to cloc, under local filenames with known extensions.
    repo, files = folder / "repo", folder / "files"
    files.mkdir()
    _git(
        "clone",
        "-q",
        "--bare",
        "--depth=1",
        "--no-tags",
        "--no-recurse-submodules",
        url,
        repo,
    )
    if _git("-C", repo, "rev-parse", "HEAD").decode().strip() != sha:
        raise RuntimeError("Default branch changed during clone")
    seen = set()
    for entry in _git("-C", repo, "ls-tree", "-rz", "HEAD").split(b"\0"):
        if not entry.startswith(b"100"):
            continue
        metadata, name = entry.split(b"\t", 1)
        blob = metadata.split()[2].decode()
        ext = _extension(PurePosixPath(name.decode(errors="replace")))
        if not ext or blob in seen:
            continue
        source = _git("-C", repo, "cat-file", "blob", blob)
        if not source.strip() or re.search(
            rb"(?im)^.{0,8}(@generated|code generated|auto-?generated|do not edit)\b",
            source[:512],
        ):
            continue
        (files / (blob + ext)).write_bytes(source)
        seen.add(blob)
    if not seen:
        return {}
    report = json.loads(
        subprocess.check_output(
            [
                "perl",
                _cloc(tool),
                "--config=/dev/null",
                "--quiet",
                "--show-errors",
                "--json",
                "--skip-uniqueness",
                "--timeout=0",
                files,
            ],
            cwd=folder,
            timeout=90,
        )
    )
    if report["SUM"]["nFiles"] != len(seen):
        raise RuntimeError("cloc skipped a selected source file")
    return {k: v["code"] for k, v in report.items() if k not in ("header", "SUM")}


def count_projects(repos: list[str], previous: dict) -> dict:
    """Reuse unchanged commits. Raise on failure so the caller keeps the prior snapshot."""
    result = {}
    with TemporaryDirectory() as tmp:
        for repo in repos:
            if not re.fullmatch(r"[\w-]+/[\w.-]+", repo, re.ASCII) or repo.endswith(
                ("/.", "/..")
            ):
                raise ValueError("Expected owner/repository")
            url = f"https://github.com/{repo}.git"
            head = _git("ls-remote", url, "HEAD").decode().strip()
            if head and not re.fullmatch(r"[0-9a-f]{40}\s+HEAD", head):
                raise ValueError("Unexpected git HEAD")
            sha = head.split()[0] if head else ""
            old = previous.get(repo, {})
            if (
                sha
                and old.get("sha") == sha
                and old["code"] == sum(old["languages"].values())
            ):
                result[repo] = old
                continue
            with TemporaryDirectory(dir=tmp) as folder:
                languages = (
                    _count(url, sha, Path(folder), Path(tmp) / "cloc.pl") if sha else {}
                )
            result[repo] = {
                "sha": sha,
                "code": sum(languages.values()),
                "languages": languages,
            }
    return result
