"""Derive all activity copy and accessible tables from the same daily series."""

import csv
import io
from datetime import date, timedelta

from . import directory
from .design import IDENTITY, PROJECTS, ROOT
from .github import PRS, WEEKS, upstream_url


def counts(data):
    """Verify the cached period and both previously published aggregates."""
    start = date.fromisoformat(data["start"])
    daily = data.get("daily", [])
    if (
        not isinstance(daily, list)
        or len(daily) != 7 * WEEKS
        or not all(isinstance(row, dict) for row in daily)
        or data["end"] != str(start + timedelta(days=7 * WEEKS - 1))
    ):
        raise ValueError("Invalid calendar range")
    values = []
    for i, row in enumerate(daily):
        n = row.get("count")
        if (
            row.get("date") != str(start + timedelta(days=i))
            or type(n) is not int
            or n < 0
            or "language" not in row
            or (
                row["language"] is not None
                and (
                    not n
                    or not isinstance(row["language"], str)
                    or not row["language"].strip()
                    or not row["language"][0].isalpha()
                    or not row["language"].isprintable()
                )
            )
        ):
            raise ValueError("Invalid daily contribution data")
        values.append(n)
    weekly = [sum(values[i : i + 7]) for i in range(0, len(values), 7)]
    if (
        data["weekly"] != weekly
        or any(type(n) is not int for n in data["weekly"])
        or type(data["active_days"]) is not int
        or data["active_days"] != sum(n > 0 for n in values)
    ):
        raise ValueError("Daily contributions disagree with the summary")
    return values


def stats(data):
    values = counts(data)
    current = longest = 0
    for n in values:
        current = current + 1 if n else 0
        longest = max(current, longest)
    return {
        "total": sum(values),
        "days": data["active_days"],
        "peak": max(values),
        "streak": current,
        "longest": longest,
    }


def daily_table(data):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["date", "contributions", "leading_repository_language"])
    for row in data["daily"]:
        writer.writerow([row["date"], row["count"], row["language"]])
    return buf.getvalue()


def table(data):
    start = date.fromisoformat(data["start"])
    lines = ["week_start,week_end,contributions"]
    for count in data["weekly"]:
        lines.append(f"{start},{start + timedelta(days=6)},{count}")
        start += timedelta(weeks=1)
    return "\n".join(lines) + "\n"


def readme(activity, source):
    labels = {
        "MERGED": "Merged",
        "OPEN": "Open",
        "CLOSED": "Closed without merge",
        "DRAFT": "Draft",
    }
    items = []
    for item in PRS:
        link = upstream_url(item)
        title = item["repo"].split("/")[1].replace("_", " ") + f" #{item['number']}"
        state = labels[activity["pull_requests"][link]]
        items.append(f"- **{state}** · [{title}]({link}) — {item['summary']}")
    repos = activity["repositories"]
    cipher, panorama, ocr, redis = [f"https://github.com/{name}" for name in PROJECTS]
    template = (ROOT / "config/README.md.in").read_text()
    return template.format(
        **{**IDENTITY, "subject": IDENTITY["subject"].lower()},
        cipher=cipher,
        panorama=panorama,
        ocr=ocr,
        redis=redis,
        technology=directory.technology(),
        projects=directory.section("projects"),
        exploration=directory.section("exploration"),
        links=directory.links(),
        upstream="\n".join(items),
        repos=len(repos),
        stars=sum(repos.values()),
        **stats(activity),
        start=date.fromisoformat(activity["start"]).strftime("%d %b %Y").lstrip("0"),
        end=date.fromisoformat(activity["end"]).strftime("%d %b %Y").lstrip("0"),
        loc=f"{sum(p['code'] for p in source.values()):,}",
    )
