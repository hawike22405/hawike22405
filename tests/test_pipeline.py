import io
import json
import shutil
import subprocess
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image

from scripts import build, github, skyline, telemetry
from scripts.design import IDENTITY, PROJECTS, ROOT, THEMES


class Sources(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 29)
        self.days = [
            {"date": str(self.today - timedelta(days=i)), "contributionCount": 1}
            for i in range(7 * github.WEEKS, 0, -1)
        ]
        self.repos = [
            {
                "nameWithOwner": slug,
                "stargazerCount": 2,
                "isFork": False,
                "isArchived": False,
            }
            for slug in PROJECTS
        ]
        self.repos.extend(
            [
                dict(self.repos[0], nameWithOwner="other/fork", isFork=True),
                dict(self.repos[0], nameWithOwner="other/archive", isArchived=True),
            ]
        )
        self.collection = {
            "restrictedContributionsCount": 0,
            "totalCommitContributions": 0,
            "totalRepositoriesWithContributedCommits": 0,
            "commitContributionsByRepository": [],
            "contributionCalendar": {
                "totalContributions": len(self.days),
                "weeks": [{"contributionDays": self.days}],
            },
        }
        self.response = {
            "user": {
                "databaseId": IDENTITY["github_id"],
                "repositories": {"totalCount": len(self.repos), "nodes": self.repos},
                "contributionsCollection": self.collection,
            }
        }
        for i, pr in enumerate(github.PRS):
            self.response[f"p{i}"] = {
                "isPrivate": False,
                "pullRequest": {
                    "author": {"login": IDENTITY["login"]},
                    "state": "OPEN",
                    "isDraft": i == 0,
                    "url": github.upstream_url(pr),
                },
            }

    def snapshot(self):
        with patch("scripts.github.request", return_value=self.response):
            return github.snapshot(self.today)

    def test_public_scope_and_drafts(self):
        actual = self.snapshot()
        self.assertEqual(set(actual["repositories"]), set(PROJECTS))
        self.assertEqual(actual["weekly"], [7] * github.WEEKS)
        self.assertIn("DRAFT", actual["pull_requests"].values())

    def test_missing_data_is_never_sampled(self):
        self.days.pop()
        with self.assertRaisesRegex(ValueError, "Incomplete calendar"):
            self.snapshot()

    def test_restricted_or_wrong_author_fails_closed(self):
        self.collection["restrictedContributionsCount"] = 1
        with self.assertRaisesRegex(ValueError, "restricted"):
            self.snapshot()
        self.collection["restrictedContributionsCount"] = 0
        self.response["p0"]["pullRequest"]["author"]["login"] = "someone-else"
        with self.assertRaisesRegex(ValueError, "Unverified"):
            self.snapshot()

    @patch("scripts.github.time.sleep")
    @patch("scripts.github.subprocess.run")
    def test_quota_backoff(self, run, sleep):
        run.side_effect = [
            subprocess.TimeoutExpired("gh", 35),
            subprocess.CalledProcessError(1, "gh"),
            subprocess.CompletedProcess(
                "gh", 0, stdout=json.dumps({"data": self.response})
            ),
        ]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(github.request("start", "end"), self.response)
        self.assertEqual(run.call_count, 3)
        self.assertEqual(sleep.call_args.args, (12,))


class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "data", self.root / "data")
        shutil.copyfile(ROOT / "README.md", self.root / "README.md")
        for name in ("hero", "artwork", "telemetry", "directory"):
            shutil.copytree(ROOT / "assets" / name, self.root / "assets" / name)
        self.activity, self.source = build.load(self.root)
        # The fixture represents a current count. A counter-only change on main
        # must reach the live job, which refreshes the actual snapshot.
        for entry in self.source.values():
            entry["methodology"] = build.methodology()
        (self.root / "data/source.json").write_text(
            json.dumps(self.source, indent=2, sort_keys=True) + "\n"
        )

    def files(self):
        return {
            p.relative_to(self.root): p.read_bytes()
            for p in self.root.rglob("*")
            if p.is_file()
        }

    def test_idempotence(self):
        build.build(root=self.root)
        before = self.files()
        build.build(root=self.root)
        self.assertEqual(before, self.files())

    def test_offline_dry_run(self):
        before = self.files()
        with (
            patch("scripts.github.snapshot") as fetch,
            patch("scripts.artwork.avatar") as avatar,
            patch("scripts.build.count_projects") as count,
            redirect_stdout(io.StringIO()) as log,
        ):
            build.build(dry_run=True, root=self.root)
        for call in (fetch, avatar, count):
            call.assert_not_called()
        self.assertEqual(
            log.getvalue().strip(), "Offline snapshot validated without publishing."
        )
        self.assertEqual(before, self.files())

    def test_live_dry_run(self):
        def render(source, stage):
            for name in ("hero", "artwork"):
                shutil.copytree(self.root / "assets" / name, stage / "assets" / name)

        before = self.files()
        with (
            patch("scripts.github.snapshot", return_value=self.activity) as fetch,
            patch("scripts.artwork.avatar") as avatar,
            patch("scripts.artwork.render", side_effect=render) as draw,
            patch("scripts.build.count_projects", return_value=self.source) as count,
            redirect_stdout(io.StringIO()) as log,
        ):
            build.build(live=True, dry_run=True, recount=True, root=self.root)
        for call in (fetch, avatar, draw):
            call.assert_called_once()
        count.assert_called_once_with(PROJECTS, {})
        self.assertEqual(
            log.getvalue().splitlines()[-1],
            "Live generation validated without publishing.",
        )
        self.assertEqual(before, self.files())

    def test_old_counter_rejected(self):
        self.source[PROJECTS[0]].pop("methodology")
        with self.assertRaisesRegex(ValueError, "Incomplete source"):
            build.check_data(self.activity, self.source)

    def test_avatar_failure_retains_output(self):
        before = self.files()
        with (
            patch("scripts.github.snapshot", return_value=self.activity),
            patch("scripts.artwork.avatar", side_effect=TimeoutError),
            redirect_stdout(io.StringIO()),
            self.assertRaises(TimeoutError),
        ):
            build.build(live=True, root=self.root)
        self.assertEqual(before, self.files())

    def test_late_failure_retains_output(self):
        before = self.files()
        with (
            patch("scripts.build.validate", side_effect=ValueError),
            self.assertRaises(ValueError),
        ):
            build.build(root=self.root)
        self.assertEqual(before, self.files())

    def test_fractional_type_rejected_even_for_whole_numbers(self):
        entry = self.source[PROJECTS[0]]
        entry["code"] = float(entry["code"])
        with self.assertRaisesRegex(ValueError, "Incomplete source"):
            build.check_data(self.activity, self.source)

    def test_wrong_totals_rejected(self):
        self.source[PROJECTS[0]]["code"] += 1
        with self.assertRaises(ValueError):
            build.check_data(self.activity, self.source)

    def test_stale_mark_rejected(self):
        mark = self.root / "assets/directory/dark/github.webp"
        with Image.open(mark) as im:
            im.putpixel((0, 0), (0, 0, 0))
            im.save(mark, lossless=True)
        with self.assertRaisesRegex(ValueError, "Stale directory"):
            build.validate(self.root)

    def test_stale_chart_rejected(self):
        chart = self.root / "assets/telemetry/dark.webp"
        with Image.open(chart) as im:
            im.putpixel((0, 0), (0, 0, 0))
            im.save(chart)
        with self.assertRaisesRegex(ValueError, "Chart differs"):
            build.validate(self.root)

    def test_empty_week_is_empty(self):
        data = self.activity | {
            "weekly": [0] * github.WEEKS,
            "active_days": 0,
            "daily": [
                row | {"count": 0, "language": None} for row in self.activity["daily"]
            ],
        }
        with patch("scripts.skyline.tower") as draw:
            skyline.render(data, THEMES["dark"])
        draw.assert_not_called()
        self.assertEqual(len(telemetry.table(data).splitlines()), github.WEEKS + 1)
        self.assertEqual(
            len(telemetry.daily_table(data).splitlines()), github.WEEKS * 7 + 1
        )

    def test_calendar_failure_retains_output(self):
        before = self.files()
        with (
            patch(
                "scripts.github.snapshot", side_effect=ValueError("Incomplete calendar")
            ),
            self.assertRaisesRegex(ValueError, "Incomplete calendar"),
        ):
            build.build(live=True, root=self.root)
        self.assertEqual(before, self.files())
