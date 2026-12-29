"""One GraphQL request for the calendar, public repositories and selected PRs."""

import json
import subprocess
import time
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
          contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
        }
      }
    """
        + "".join(fields)
        + "}"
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
            if not result.get("errors") and result.get("data"):
                return result["data"]
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, ValueError):
            pass
        print(
            "GitHub request failed or incomplete. Check API quota and token permissions."
        )
    raise RuntimeError("GitHub unavailable after three attempts")


def upstream_url(item):
    return f"https://github.com/{item['repo']}/pull/{item['number']}"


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
    collection = user["contributionsCollection"]
    if collection["restrictedContributionsCount"]:
        raise ValueError("Cannot separate restricted calendar counts")
    cal = collection["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    if [d["date"] for d in days] != [
        str(start + timedelta(days=i)) for i in range(WEEKS * 7)
    ]:
        raise ValueError("Incomplete calendar")
    counts = [d["contributionCount"] for d in days]
    if sum(counts) != cal["totalContributions"] or any(
        type(c) is not int or c < 0 for c in counts
    ):
        raise ValueError("Invalid calendar totals")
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
        "weekly": [sum(counts[i : i + 7]) for i in range(0, len(counts), 7)],
        "active_days": sum(c > 0 for c in counts),
        "repositories": dict(sorted(active.items())),
        "pull_requests": states,
    }
