import io
import subprocess
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import date, timedelta
from unittest.mock import patch

from scripts.github import WEEKS, calendar_days, request

START = date(2026, 7, 1)


def commit(day, count):
    return {
        "occurredAt": f"{START + timedelta(days=day)}T07:00:00Z",
        "commitCount": count,
        "isRestricted": False,
    }


def group(repo_id, language, *nodes):
    return {
        "repository": {
            "id": repo_id,
            "isPrivate": False,
            "visibility": "PUBLIC",
            "primaryLanguage": {"name": language} if language is not None else None,
        },
        "head": {"nodes": list(nodes[:100])},
        "tail": {"nodes": deepcopy(list(nodes[-100:]))},
    }


class Calendar(unittest.TestCase):
    def setUp(self):
        self.days = [
            {"date": str(START + timedelta(days=i)), "contributionCount": 0}
            for i in range(7 * WEEKS)
        ]
        self.calendar = {
            "totalContributions": 0,
            "weeks": [{"contributionDays": self.days}],
        }
        self.collection = {
            "restrictedContributionsCount": 0,
            "contributionCalendar": self.calendar,
            "totalCommitContributions": 0,
            "totalRepositoriesWithContributedCommits": 0,
            "commitContributionsByRepository": [],
        }

    def commits(self, n, *groups):
        self.collection.update(
            totalCommitContributions=n,
            totalRepositoriesWithContributedCommits=len(groups),
            commitContributionsByRepository=list(groups),
        )

    def rows(self):
        return calendar_days(self.collection, START)

    def test_unambiguous_public_primary_language_only(self):
        self.commits(
            12,
            group("a", "Rust", commit(0, 2), commit(1, 1), commit(2, 2)),
            group("b", "Python", commit(0, 3), commit(1, 1)),
            group("c", "Rust", commit(0, 2)),
            group("d", None, commit(2, 1)),
        )
        for day, count in enumerate((8, 2, 3, 1)):
            self.days[day]["contributionCount"] = count
        self.calendar["totalContributions"] = 14
        rows = self.rows()
        self.assertEqual(rows[0], {"date": str(START), "count": 8, "language": "Rust"})
        # Tied languages, a missing language, non-commit activity, then inactivity.
        self.assertTrue(all(r["language"] is None for r in rows[1:]))
        self.assertEqual(sum(r["count"] for r in rows), 14)
        self.assertEqual(rows[-1]["date"], str(START + timedelta(days=7 * WEEKS - 1)))

    def test_busy_repository_overlapping_pages(self):
        for row in self.days:
            row["contributionCount"] = 1
        n = self.calendar["totalContributions"] = len(self.days)
        self.commits(n, group("a", "Python", *(commit(i, 1) for i in range(n))))
        self.assertEqual([r["language"] for r in self.rows()], ["Python"] * n)

    def test_inactive_calendar_is_distinct_from_failed_retrieval(self):
        self.assertEqual(len(self.rows()), WEEKS * 7)
        for bad in (None, {}, [], {"weeks": []}, {"weeks": [{"contributionDays": []}]}):
            self.collection["contributionCalendar"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.rows()

    def test_duplicate_unordered_and_wrong_window(self):
        self.days[0], self.days[1] = self.days[1], self.days[0]
        with self.assertRaisesRegex(ValueError, "Incomplete calendar"):
            self.rows()
        self.days[0] = self.days[1]
        with self.assertRaisesRegex(ValueError, "Incomplete calendar"):
            self.rows()
        self.days[0] = {"date": str(START - timedelta(days=1)), "contributionCount": 0}
        with self.assertRaisesRegex(ValueError, "Incomplete calendar"):
            self.rows()

    def test_invalid_calendar_values(self):
        for count, total in (
            (False, 0),
            (-1, -1),
            (None, 0),
            (0, False),
            (0, 1),
            (1.0, 1),
        ):
            self.days[0]["contributionCount"] = count
            self.calendar["totalContributions"] = total
            with self.subTest(count=count, total=total), self.assertRaises(ValueError):
                self.rows()

    @patch("scripts.github.time.sleep")
    @patch("scripts.github.subprocess.run")
    def test_no_snapshot_after_missing_or_partial_api_data(self, run, sleep):
        run.side_effect = [
            subprocess.CompletedProcess("gh", 0, stdout=body)
            for body in (
                "[]",
                '{"data":{"user":null}}',
                '{"data":{"user":{}},"errors":[{}]}',
            )
        ]
        with (
            redirect_stdout(io.StringIO()),
            self.assertRaisesRegex(RuntimeError, "GitHub unavailable"),
        ):
            request("2026-07-01", "2026-12-29")
        self.assertEqual(run.call_count, 3)
        self.assertEqual(sleep.call_count, 3)

    def test_incomplete_or_unverified_evidence(self):
        self.days[0]["contributionCount"] = self.calendar["totalContributions"] = 2
        for bad in (
            group("a", "Rust"),
            group("a", "Rust", commit(-1, 1)),
            group("a", "Rust", commit(0, 1), commit(0, 1)),
            group("a", "Rust", commit(0, True)),
            group("a", "Rust", commit(0, 0)),
            group("a", "Rust", dict(commit(0, 1), isRestricted=True)),
            group("a", "Rust", dict(commit(0, 1), occurredAt="2026-07-01")),
        ):
            self.commits(1, bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.rows()
        repo = group("x", "Python", commit(0, 1))
        self.commits(2, repo)
        with self.assertRaisesRegex(ValueError, "Incomplete commit contributions"):
            self.rows()
        self.commits(2, repo, repo)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.rows()
        self.commits(1, repo)
        repo["tail"]["nodes"][0]["commitCount"] = 2
        with self.assertRaisesRegex(ValueError, "Invalid repository commit day"):
            self.rows()
        self.collection["totalRepositoriesWithContributedCommits"] = 2
        with self.assertRaisesRegex(ValueError, "Incomplete commit repository list"):
            self.rows()

    def test_private_and_inconsistent_totals(self):
        repo = group("a", "Rust", commit(0, 1))
        self.commits(1, repo)
        with self.assertRaisesRegex(ValueError, "More commits"):
            self.rows()
        for restricted, visibility in ((True, "PRIVATE"), (False, "INTERNAL")):
            repo["repository"].update(isPrivate=restricted, visibility=visibility)
            with self.assertRaisesRegex(ValueError, "nonpublic"):
                self.rows()
