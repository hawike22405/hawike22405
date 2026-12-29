# Maintaining HAWIKE

The content source is [config/README.md.in](../config/README.md.in). Edit that file instead of editing the generated README. [profile.toml](../config/profile.toml) contains the identity, contact links, account ID, palettes, dot settings, featured repositories and selected upstream requests. The four ordered project slugs map to the four links in [telemetry.py](../scripts/telemetry.py). Changing the selection also requires new reviewed visuals, alt text, credits and evidence. Inter Tight is subset for this profile. Expand the subset before using names outside its character set.

## Build

Use Python 3.13 and install the two pinned dependencies in a virtual environment. Run commands from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m scripts.build --check
python -m scripts.build
```

The last command rebuilds the README, weekly CSV and charts from the checked-in snapshot without using the network. For a full refresh use the Engineering profile workflow on main, or run `python -m scripts.build --live --dry-run` with Git, Perl and the authenticated GitHub CLI installed. Omit `--dry-run` to write locally. Use a repository-scoped token without access to private contributions for data you publish. Broader personal credentials may see different calendar counts. Never put a token in the repository. Set `--live --recount` after changing counting rules or cloc to bypass the revision cache.

The [workflow](../.github/workflows/update-card.yml) runs at minute 17 every six hours UTC, on manual dispatch and on source changes on main. Pull requests get read-only checks. Same-repository PRs also run a live generation without publishing. Only refresh on main gets write permission. The avatar is requested by GitHub account ID, decoded in memory and discarded. The action never changes the native avatar.

Generation is staged and validated before tracked files are replaced. An unavailable avatar, invalid image, API error, incomplete calendar, failed clone or tool checksum mismatch fails the job and leaves the published commit in place. GitHub requests retry twice with a bounded delay. Check the failed step and rate limit before rerunning. A normal push rejects a concurrent main update. Rerun on the current head. Identical runs do not commit. A new completed UTC day moves the calendar even on quiet days. [Scheduled runs](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) may be delayed or disabled by GitHub. Generated paths are outside the push filter and [token-generated pushes do not recursively schedule workflows](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).

## Measurements

- [Activity](../data/activity.json) comes from GitHub’s [GraphQL contribution calendar](https://docs.github.com/en/graphql/reference/users#contributioncalendar) through the last complete UTC day. Every column covers seven consecutive dates, oldest first. One mark is one contribution as counted by GitHub, which includes more than commits. The [weekly CSV](../data/weeks.csv) preserves exact boundaries. An empty week has a baseline only. The input window rolls daily. The initial GraphQL run counted 595 contributions across 46 active days. The logged-out HTML calendar had the same total but assigned four November dates differently, showing 47 active days. The chart consistently uses GraphQL.
- Repository and star counts include public, owned, non-archived non-forks, including this profile. The API query fails closed above 100 public repositories until pagination is implemented. PR states are fetched directly and checked against the author, repository visibility and URL. Descriptions are editorial. Update them if a proposal changes scope.
- [Source counts](../data/source.json) are code lines from cloc 2.12 at the four recorded default-branch commits. They include tests, tools and collaborators. The initial count was 5,290 for Lorenz, 1,235 for Panorama, 2,990 for DocKavach and 341 for Redis. Each distinct regular blob counts once per repository. The [allowlist and filters](../scripts/count_loc.py) skip documentation, data, lockfiles, binaries, build trees, known dependency directories and common generated-file markers. Unmarked copies can remain. Script extensions outside the list are excluded apart from Panorama’s extensionless launcher. This measures repository contents, never personal authorship.

## Rebuilding project images

Reviewed visuals stay fixed until a human checks a new capture for provenance and privacy. See [evidence and credits](evidence.md). Download the linked capture ZIP, keep it untracked and run the commands below with temporary project copies at the documented commits.

1. Run `uv run studies/panorama.py /tmp/panorama.png` with ffmpeg, EGL and OpenGL 4.4. This checks the shader and texture digests.
2. In a disposable DocKavach checkout, run `uv run /path/to/studies/dockavach.py`. Adjust the local Liberation Mono font path if needed. This writes synthetic scan.png and mask.png and skips the OCR model.
3. In a disposable Redis Rate Limiter checkout, install its development requirements. Point TEST_REDIS_URL at a private throwaway Redis server, run the upstream tests and `python /path/to/studies/redis_trace.py`. Compare with the recorded sequence before changing the chart.
4. Back here, run `python -m studies.plates /tmp/capture.zip /tmp/panorama.png /path/to/temporary/DocKavach_v2`. Review the outputs in both themes before committing.
