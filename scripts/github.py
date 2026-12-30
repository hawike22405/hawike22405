"""One GraphQL request for the calendar, public repositories and selected PRs."""

import json
import subprocess
import time
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta

from .design import CONFIG, IDENTITY, PROJECTS

WEEKS = CONFIG["metrics"]["weeks"]
PRS = CONFIG["contributions"]


def query():
    # These literals are reviewed configuration. Quote them as GraphQL strings.
    fields = []
    for index, item in enumerate(PRS):
        owner, name = item["repo"].split("/")
        fields.append(f"""
        p{index}: repository(owner:{json.dumps(owner)},name:{json.dumps(name)}) {{
          isPrivate
          pullRequest(number:{int(item["number"])}) {{ author {{ login }} state isDraft url }}
        }}""")
    return (
        """
    query($login:String!, $start:DateTime!, $end:DateTime!) {
      user(login:$login) {
        databaseId
        repositories(first:100,privacy:PUBLIC,ownerAffiliations:[OWNER]) {
          totalCount
          nodes { nameWithOwner isFork isArchived stargazerCount }
        }
        contributionsCollection(from:$start,to:$end) {
          restrictedContributionsCount
          totalCommitContributions
          totalRepositoriesWithContributedCommits
          commitContributionsByRepository(maxRepositories:100) {
            repository { id isPrivate visibility primaryLanguage { name } }
            head: contributions(first:100) { ...CommitDays }
            tail: contributions(last:100) { ...CommitDays }
          }
          contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
        }
      }
    """
        + "".join(fields)
        + """
    }
    fragment CommitDays on CreatedCommitContributionConnection {
      nodes { occurredAt commitCount isRestricted }
    }
    """
    )


def request(start, end):
    cmd = [
        "gh",
        "api",
        "graphql",
        "-f",
        "query=" + query(),
        "-f",
        "login=" + IDENTITY["login"],
        "-f",
        f"start={start}T00:00:00Z",
        "-f",
        f"end={end}T23:59:59Z",
    ]
    for delay in (0, 3, 12):
        time.sleep(delay)
        try:
            proc = subprocess.run(cmd, timeout=35, capture_output=True, check=True)
            result = json.loads(proc.stdout)
            if (
                isinstance(result, dict)
                and not result.get("errors")
                and isinstance(result.get("data"), dict)
                and isinstance(result["data"].get("user"), dict)
            ):
                return result["data"]
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, ValueError):
            pass
        print(
            "GitHub request failed or incomplete. Check API quota and token permissions."
        )
    raise RuntimeError("GitHub unavailable after three attempts")


def upstream_url(item):
    return f"https://github.com/{item['repo']}/pull/{item['number']}"


def _repo_days(group):
    # GitHub returns one row per repository per day, not one per commit.
    # Both ends cover 26 weeks even for daily commits. Count their overlap once.
    days = {}
    for page in (group["head"], group["tail"]):
        seen = set()
        for node in page["nodes"]:
            if node["isRestricted"] is not False:
                raise ValueError("Cannot attribute restricted commits")
            instant = datetime.fromisoformat(node["occurredAt"])
            day = str(instant.date())
            n = node["commitCount"]
            if (
                instant.utcoffset() != timedelta(0)
                or type(n) is not int
                or n <= 0
                or day in seen
                or (day in days and days[day] != n)
            ):
                raise ValueError("Invalid repository commit day")
            seen.add(day)
            days[day] = n
    if not days:
        raise ValueError("Missing repository commit days")
    return days


def _languages(collection, calendar):
    """Map counted commits to current public repository languages, not changed files."""
    groups = collection["commitContributionsByRepository"]
    repo_count = collection["totalRepositoriesWithContributedCommits"]
    if (
        not isinstance(groups, list)
        or type(repo_count) is not int
        or repo_count != len(groups)
    ):
        raise ValueError("Incomplete commit repository list")

    weights = defaultdict(Counter)
    repos = set()
    for group in groups:
        repo = group["repository"]
        if repo["isPrivate"] is not False or repo["visibility"] != "PUBLIC":
            raise ValueError("Cannot attribute nonpublic commits")
        if not repo["id"] or repo["id"] in repos:
            raise ValueError("Duplicate or missing commit repository")
        repos.add(repo["id"])
        language = repo["primaryLanguage"]
        if language is not None:
            language = language["name"]
            if not isinstance(language, str) or not language.strip():
                raise ValueError("Invalid primary language")
        for day, n in _repo_days(group).items():
            if day not in calendar:
                raise ValueError("Commit outside the calendar")
            weights[day][language] += n

    total = collection["totalCommitContributions"]
    if type(total) is not int or total != sum(row.total() for row in weights.values()):
        raise ValueError("Incomplete commit contributions")
    dominant = {}
    for day, row in weights.items():
        if row.total() > calendar[day]:
            raise ValueError("More commits than calendar contributions")
        leaders = row.most_common(2)
        if None not in row and (len(leaders) == 1 or leaders[0][1] > leaders[1][1]):
            dominant[day] = leaders[0][0]
    return dominant


def calendar_days(collection, start):
    """Reject incomplete data before assigning a color to any day."""
    try:
        restricted = collection["restrictedContributionsCount"]
        if type(restricted) is not int or restricted != 0:
            raise ValueError("Cannot separate restricted calendar counts")
        cal = collection["contributionCalendar"]
        days = [d for w in cal["weeks"] for d in w["contributionDays"]]
        dates = [str(start + timedelta(days=i)) for i in range(WEEKS * 7)]
        if [d["date"] for d in days] != dates:
            raise ValueError("Incomplete calendar or dates out of order")
        counts = [d["contributionCount"] for d in days]
        if (
            type(cal["totalContributions"]) is not int
            or any(type(c) is not int or c < 0 for c in counts)
            or sum(counts) != cal["totalContributions"]
        ):
            raise ValueError("Invalid calendar totals")
        calendar = dict(zip(dates, counts, strict=True))
        languages = _languages(collection, calendar)
        return [
            {"date": day, "count": count, "language": languages.get(day)}
            for day, count in calendar.items()
        ]
    except (KeyError, TypeError) as exc:
        raise ValueError("Malformed calendar or commit attribution") from exc


def snapshot(today=None):
    today = today or datetime.now(UTC).date()
    start = today - timedelta(weeks=WEEKS)
    end = today - timedelta(days=1)
    result = request(start, end)
    user = result["user"]
    if user["databaseId"] != IDENTITY["github_id"]:
        raise ValueError("Unexpected account")
    repos = user["repositories"]
    if len(repos["nodes"]) != repos["totalCount"]:
        raise ValueError(
            "Incomplete repository list. Add pagination before publishing."
        )
    active = {
        r["nameWithOwner"]: r["stargazerCount"]
        for r in repos["nodes"]
        if not r["isFork"] and not r["isArchived"]
    }
    if not set(PROJECTS).issubset(active):
        raise ValueError("A selected repository is missing, archived or a fork")
    daily = calendar_days(user["contributionsCollection"], start)
    counts = [d["count"] for d in daily]
    states = {}
    for i, item in enumerate(PRS):
        upstream = result[f"p{i}"]
        pr = upstream["pullRequest"]
        if (
            upstream["isPrivate"]
            or pr["author"]["login"] != IDENTITY["login"]
            or pr["url"] != upstream_url(item)
        ):
            raise ValueError("Unverified pull request")
        states[pr["url"]] = (
            "DRAFT" if pr["isDraft"] and pr["state"] == "OPEN" else pr["state"]
        )
    return {
        "start": str(start),
        "end": str(end),
        "daily": daily,
        "weekly": [sum(counts[i : i + 7]) for i in range(0, len(counts), 7)],
        "active_days": sum(c > 0 for c in counts),
        "repositories": dict(sorted(active.items())),
        "pull_requests": states,
    }
