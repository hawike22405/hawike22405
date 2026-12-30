# Maintaining HAWIKE

The content source is [config/README.md.in](../config/README.md.in). Edit that file instead of editing the generated README. [profile.toml](../config/profile.toml) contains the identity, account ID, palettes, dot settings, featured repositories and selected upstream requests. The four ordered project slugs map to the four links in [telemetry.py](../scripts/telemetry.py). Changing the selection also requires new reviewed visuals, alt text, credits and evidence. Inter Tight is subset for this profile. Expand the subset before using names outside its character set.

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

The last command rebuilds the README, daily and weekly CSV files, city and directory graphics from the checked-in snapshot without using the network. Add `--dry-run` for offline validation without writes. Neither offline mode tests the live API, avatar or source count. For a full refresh use the Engineering profile workflow on main, or run `python -m scripts.build --live --dry-run` with Git, Perl and the authenticated GitHub CLI installed. Omit `--dry-run` to write locally. Use a repository-scoped token without access to private contributions for data you publish. Broader personal credentials may see different calendar counts. Never put a token in the repository. A live build reuses a count only for the same repository, Git HEAD and methodology, with complete and internally consistent language totals. [The counter](../scripts/count_loc.py) hashes its newline-normalized source, sorted effective allowlist and exclusions, cloc URL and pinned SHA-256. Even a comment-only edit to that module can cause one extra recount. A missing or stale fingerprint triggers a fresh count. If you edit the counter, run `python -m scripts.build --live` and commit the updated snapshot so the offline PR check can verify it. Use `--live --recount --dry-run` for a manual check that bypasses all cached entries without publishing.

The [workflow](../.github/workflows/update-card.yml) runs at minute 17 every six hours UTC, on manual dispatch and on source changes on main. Pull requests get read-only checks. Same-repository PRs also run a live generation without publishing. Only refresh on main gets write permission. The avatar is requested by GitHub account ID, decoded in memory and discarded. The action never changes the native avatar.

Generation is staged and validated before tracked files are replaced. An unavailable avatar, invalid image, API error, incomplete calendar, failed clone or tool checksum mismatch fails the job and leaves the published commit in place. GitHub requests retry twice with a bounded delay. Check the failed step and rate limit before rerunning. A normal push rejects a concurrent main update. Rerun on the current head. Identical runs do not commit. A new completed UTC day moves the calendar even on quiet days. [Scheduled runs](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) may be delayed or disabled by GitHub. Generated paths are outside the push filter and [token-generated pushes do not recursively schedule workflows](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).

## Technologies and contacts

[Directory configuration](../config/directory.toml) controls the project pairs, the two illustrated inventories and their text alternatives and both rows of contact links. Edit each list in reading order. Keep each featured technology and its partner in the projects inventory. Use the second group for tools you have explored. Only the four prominent pairings and the contact links require marks. Each row in the footer fits three links. The native address list derives its handles from the destinations.

Add an entry with the identical name to [brands.toml](../config/brands.toml), including a source note in [the palette register](brands.md). The first sRGB hex value colors the label. Additional swatches drive multicolor marks. The renderer checks luminance against each theme’s paper, keeps readable colors and adjusts HSL lightness for a minimum text contrast of 4.5 to 1. For adaptive monochrome use black and white. Directory rows wrap by measured type width. A viewport up to 640 CSS pixels selects the stacked category layout. Lists and link destinations remain available in Markdown disclosures if the images fail.

For new symbols, follow the [mark import and credit instructions](../assets/marks/README.md). The [renderer](../scripts/directory.py) takes a local grayscale mask, preserves its proportions and checks the label width. Use the mask filename without its extension in `mark`. Run `python -m scripts.build`, then `python -m scripts.build --check` and the tests. Remove any unreferenced masks and both obsolete generated variants when retiring a mark. Update [inventory and destination regression tests](../tests/test_directory.py) for intentional removals or address changes. Test live destinations manually, since a sign-in wall cannot reliably tell the scheduled job whether an account exists.

## Contribution city

[Activity](../data/activity.json) covers 26 rolling weeks through the last complete UTC day. The [GitHub GraphQL calendar](https://docs.github.com/en/graphql/reference/users#contributioncalendar) counts more than commits. Each of the 182 consecutive dates contributes to the total, active days, daily peak, [weekly sums](../data/weeks.csv) and streaks. A streak counts consecutive nonzero days within this window. The ending streak is zero if the final day is quiet. The earlier HTML calendar sometimes assigned contributions to different dates. This profile uses GraphQL consistently.

[The renderer](../scripts/skyline.py) projects two equal axes at 30 degrees. Weeks advance down and right. Within a week, days advance down and left. Empty plots stay flat. Active plots rise by `30 + 318 × sqrt(count / max(64, period peak))` drawing units. The plinth keeps small counts visible. A peak above 64 rescales the full city without clipping. Counts can be read exactly in the [daily table](../data/days.csv), including days hidden by taller foreground buildings. Floor and window counts carry no additional measurements.

Color uses a different field from height. For each day the [collector](../scripts/github.py) sums public GitHub commit contributions by the repository’s **current primary language**. A unique leader gets that language’s material. This proxy describes repositories, not the files modified in each commit. It can change if GitHub reclassifies a repository. A tie, absent commit data or missing primary language leaves the CSV field blank. A language missing from the palette retains its CSV name. All of these use gray. The key lists only materials present. Windows and rooftop accents come from the same palette as the masonry.

One request fetches the first and last 100 commit-day records per repository. Overlapping records must agree and count once. Keep the window at or below 200 days unless pagination is added. The job rejects incomplete totals, private or restricted data, nonconsecutive dates and more than 100 contributing repositories. A valid all-zero calendar still has 182 dated records. An empty response never replaces the last good snapshot. Run `python -m studies.skyline` to compare the crimson, green and language editions using the current snapshot.

## Measurements

- Repository and star counts include public, owned, non-archived non-forks, including this profile. The API query fails closed above 100 public repositories until pagination is implemented. PR states are fetched directly and checked against the author, repository visibility and URL. Descriptions are editorial. Update them if a proposal changes scope.
- [Source counts](../data/source.json) are code lines from cloc 2.12 at the four recorded default-branch commits. They include tests, tools and collaborators. The initial count was 5,290 for Lorenz, 1,235 for Panorama, 2,990 for DocKavach and 341 for Redis. Shallow bare clones defer blobs of 128 KiB or more so an unrelated recording cannot dominate the transfer. Git fetches any qualifying large source file on demand. Each pair of regular Git blob and normalized extension counts once per repository. Identical copies in the same language suffix collapse, while an identical .js and .ts file each reach cloc under their own extension. The [allowlist and filters](../scripts/count_loc.py) skip documentation, data, lockfiles, binaries, build trees, known dependency directories and common generated-file markers. Unmarked copies can remain. The last suffix is matched case-insensitively after directory and compound-name exclusions. Script extensions outside the list are excluded apart from Panorama’s extensionless launcher. This measures repository contents, never personal authorship.

## Rebuilding project images

Reviewed visuals stay fixed until a human checks a new capture for provenance and privacy. See [evidence and credits](evidence.md). Download the linked capture ZIP, keep it untracked and run the commands below with temporary project copies at the documented commits.

1. Run `uv run studies/panorama.py /tmp/panorama.png` with ffmpeg, EGL and OpenGL 4.4. This checks the shader and texture digests.
2. In a disposable DocKavach checkout, run `uv run /path/to/studies/dockavach.py`. Adjust the local Liberation Mono font path if needed. This writes synthetic scan.png and mask.png and skips the OCR model.
3. In a disposable Redis Rate Limiter checkout, install its development requirements. Point TEST_REDIS_URL at a private throwaway Redis server, run the upstream tests and `python /path/to/studies/redis_trace.py`. Compare with the recorded sequence before changing the chart.
4. Back here, run `python -m studies.plates /tmp/capture.zip /tmp/panorama.png /path/to/temporary/DocKavach_v2`. Review the outputs in both themes before committing.
