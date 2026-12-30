"""Check agreement between the cached calendar, human-readable stats and city."""

import csv
import io
import unittest
from copy import deepcopy

from scripts import build, telemetry
from scripts.design import ROOT, THEMES


class Activity(unittest.TestCase):
    def setUp(self):
        self.data, self.source = build.load(ROOT)
        # Keep this fixture independent of the checked-in source counter revision.
        for entry in self.source.values():
            entry["methodology"] = build.methodology()
        self.days = len(self.data["daily"])

    def series(self, values):
        data = deepcopy(self.data)
        for row, count in zip(data["daily"], values, strict=True):
            row.update(count=count, language="Python" if count else None)
        data["active_days"] = sum(n > 0 for n in values)
        data["weekly"] = [sum(values[i : i + 7]) for i in range(0, self.days, 7)]
        return data

    def test_period_boundaries(self):
        empty = self.series([0] * self.days)
        build.check_data(empty, self.source)
        self.assertEqual(
            telemetry.stats(empty),
            {"total": 0, "days": 0, "peak": 0, "streak": 0, "longest": 0},
        )
        full = self.series([2] * self.days)
        self.assertEqual(telemetry.counts(full), [2] * self.days)
        self.assertEqual(
            telemetry.stats(full),
            {
                "total": 2 * self.days,
                "days": self.days,
                "peak": 2,
                "streak": self.days,
                "longest": self.days,
            },
        )

    def test_streak_crosses_weeks_but_not_gaps(self):
        values = [0] * self.days
        values[5:10] = [4, 1, 2, 1, 3]
        values[-2:] = [1, 2]
        self.assertEqual(
            telemetry.stats(self.series(values)),
            {"total": 14, "days": 7, "peak": 4, "streak": 2, "longest": 5},
        )
        values[-1] = 0
        self.assertEqual(telemetry.stats(self.series(values))["streak"], 0)

    def test_daily_csv(self):
        data = self.series([0] * (self.days - 2) + [2, 1])
        data["daily"][-1]["language"] = None
        rows = list(csv.reader(io.StringIO(telemetry.daily_table(data))))
        self.assertEqual(
            rows[0], ["date", "contributions", "leading_repository_language"]
        )
        self.assertEqual(len(rows), self.days + 1)
        self.assertEqual(rows[1], [data["start"], "0", ""])
        self.assertEqual(rows[-2][1:], ["2", "Python"])
        self.assertEqual(rows[-1], [data["end"], "1", ""])

    def test_redistribution_changes_city_without_changing_weekly_summary(self):
        prefix = [0] * (self.days - 3)
        before = self.series(prefix + [2, 1, 0])
        after = self.series(prefix + [0, 1, 2])
        self.assertEqual(telemetry.table(before), telemetry.table(after))
        self.assertNotEqual(telemetry.daily_table(before), telemetry.daily_table(after))
        self.assertEqual(telemetry.stats(before)["streak"], 0)
        self.assertEqual(telemetry.stats(after)["streak"], 2)
        self.assertNotEqual(
            telemetry.readme(before, self.source), telemetry.readme(after, self.source)
        )
        # The city headline figures (total, active days and peak) are identical.
        self.assertNotEqual(
            build.city_bytes(before, THEMES["dark"]),
            build.city_bytes(after, THEMES["dark"]),
        )

    def test_corrupt_cached_rows_fail_build_validation(self):
        data = self.series([0] * self.days)
        for change in (
            {"date": data["end"]},
            {"count": -1},
            {"count": False},
            {"count": 0.0},
            {"language": "Python"},
            {"count": 1, "language": "=not-a-language"},
        ):
            damaged = deepcopy(data)
            damaged["daily"][0].update(change)
            with (
                self.subTest(change=change),
                self.assertRaisesRegex(ValueError, "Invalid daily"),
            ):
                build.check_data(damaged, self.source)
        for daily in (None, [None] * self.days, data["daily"][1:]):
            with self.assertRaises(ValueError):
                build.check_data(dict(data, daily=daily), self.source)
        with self.assertRaises(ValueError):
            build.check_data(dict(data, end=data["start"]), self.source)

    def test_stale_or_weakly_typed_aggregates(self):
        data = self.series([0] * self.days)
        for field, value in (
            ("active_days", 1),
            ("active_days", False),
            ("weekly", [1] + data["weekly"][1:]),
            ("weekly", [False] + data["weekly"][1:]),
        ):
            with (
                self.subTest(field=field, value=value),
                self.assertRaisesRegex(ValueError, "summary"),
            ):
                build.check_data(dict(data, **{field: value}), self.source)
