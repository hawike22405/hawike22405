# HAWIKE profile review

Reviewed on 29 December 2026. [Open the branch on GitHub](https://github.com/hawike22405/hawike22405/tree/redesign/premium-engineering-profile#readme) · [Artwork and experiments](../artwork.md) · [Evidence](../evidence.md) · [Maintenance](../maintenance.md)

## Hosted screenshots

These are article captures in an isolated Chromium 161 session. Before shows the public profile at the time of review. After shows the actual branch README served by GitHub. The branch uses GitHub's repository typography. The public profile still uses the default branch.

| Browser width | Before | After |
| --- | --- | --- |
| 1,376 px | [Dark](before-dark.webp) · [Light](before-light.webp) | [Dark](after-dark.webp) · [Light](after-light.webp) |
| 390 px | [Dark](before-mobile-dark.webp) · [Light](before-mobile-light.webp) | [Dark](after-mobile-dark.webp) · [Light](after-mobile-light.webp) |

The new hosted article measured 838 and 324 CSS px across. Both had zero excess scroll width. All six images decoded, including the correct themed sources. The old article measured 846 and 308 px. Some old external widgets returned errors or were still animating at capture. Screenshots are compressed for review.

## Profile width checks

The second pass uses the profile's 14 px Markdown context with CSS fetched from the public profile, [GitHub-rendered Markdown](https://docs.github.com/en/rest/markdown/markdown) and the branch's files. It isolates exact content widths independently of GitHub’s sidebars. The same dimensions also passed with the article HTML extracted from the hosted branch. Links below open full-page captures.

| Content width | Dark | Light | Height | Overflow |
| ---: | --- | --- | ---: | ---: |
| 800 px | [View](dark-800.webp) | [View](light-800.webp) | 2,737 px | 0 |
| 760 px | [View](dark-760.webp) | [View](light-760.webp) | 2,709 px | 0 |
| 600 px | [View](dark-600.webp) | [View](light-600.webp) | 2,511 px | 0 |
| 390 px | [View](dark-390.webp) | [View](light-390.webp) | 2,498 px | 0 |
| 320 px | [View](dark-320.webp) | [View](light-320.webp) | 2,542 px | 0 |

To repeat, install the optional [Playwright](../../studies/preview.py) test dependency with `uv run --with playwright==1.66.1 playwright install chromium --only-shell`. Run `uv run studies/preview.py` with an authenticated GitHub CLI. The harness checks theme selection, decoding, image alternatives and horizontal bounds. It saves PNGs under .preview. No test code runs in the README.

GitHub documents [theme-aware pictures](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github) and [relative paths](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-the-repository-readme). [GitHub Markup](https://github.com/github/markup#github-markup) explains the sanitizer. Native headings and links carry the navigation. Static img elements provide the fallbacks. Chromium testing included reduced motion. Physical iOS and Android devices, screen readers and GitHub's native mobile apps remain untested.

## Payload and verification

| Image bytes | Dark | Light |
| --- | ---: | ---: |
| Cover | 117,820 | 255,498 |
| Cover plus first project | 285,034 | 422,712 |
| All six README images | 450,747 | 588,391 |
| Separate 1,728 px field, on demand | 481,842 | 1,342,272 |

These are file sizes, excluding GitHub chrome, network headers, browser cache and review files. The covers differ in transfer cost because the ink field covers more of the light plate. The cover and first project fit the 500 kB target even with the ciphertext preview. The entire set of README images stays under 600 kB per theme. The full-resolution fields, typeface and comparison studies are never requested by the README.

- The 19 distinct GitHub HTTPS destinations in the profile returned HTTP 200. LinkedIn blocked the automated request with HTTP 999. The email link matches the previous public README. Delivery was not tested.
- [PR verification](https://github.com/hawike22405/hawike22405/actions/runs/52565304648) passed the 17 offline tests, tracked snapshot validation and a live read-only run with the repository token. The publishing job was skipped by design. Main-only push and scheduled operation remain untested before merge.
- A separate local live run forced a fresh cloc recount. A repeat live build wrote no changed tracked files. Ruff and actionlint 1.7.12 passed. Simulated failures cover quota backoff, malformed calendars, invisible contributions, author mismatches, a changed cloc download, avatar timeout, stale charts and failed validation.
- GraphQL and the public calendar show the same 595 contributions but differ by one active day. [Measurement notes](../maintenance.md#measurements) describe this discrepancy. The [evidence log](../evidence.md) distinguishes the original recorded research run, the historical archive and the 22-input pilot.

## Design decisions

The initial [54-file tree](https://github.com/hawike22405/hawike22405/tree/9a91c77e6f85a03bcf6a06c57fbf880fc8adfb5c) used a 46-column ASCII raster in a timestamped SVG. Its LOC badge counted JSON, Markdown and generated sources alongside code. The game generator could substitute a seeded waveform for sparse or unavailable activity. The checked-in HTML at that revision identified its data as sample. The old source, license and generated outputs remain in Git history. The profile now references no game files, third-party statistics widgets, tracking counters or social badges.

The [2026 design retrospective](https://www.creativebloq.com/features/what-2026-got-wrong-and-what-it-got-right-according-to-creatives) and [2027 type forecast](https://www.fontfabric.com/blog/top-10-typography-trends-for-2027-character-meets-clarity/) informed the decision to test a custom letterform against a conventional editorial masthead. Forecasts were treated as opinions. [Stefan Vitasović’s case study](https://tympanus.net/codrops/2025/03/05/case-study-stefan-vitasovic-portfolio-2025/) and [Nathan Dallaire’s project tour](https://tympanus.net/codrops/2026/01/08/from-whats-a-string-to-sites-of-the-day-nathan-dallaires-high-end-web-experiences/) prompted a test of how much a single shader frame could communicate. [Giorgia Lupi’s data work](https://giorgialupi.com/design), [Pentagram’s MIT Media Lab identity](https://www.pentagram.com/work/mit-media-lab) and [Primer](https://primer.style/) informed the choice to use a consistent mark, explicit measurement units and GitHub’s own type for navigation.

Review lenses below describe design judgments, not an external user study.

- **Designer** — the original circular emitters were too hard beside the supplied reference. A second pass used a softer squared aperture and two diffusion scales. The letter H replaced the generic four-point masthead.
- **Engineer** — actual bytes, an offscreen shader, an OpenCV mask and HTTP responses replace stock project cards. The chart is backed by a CSV.
- **Maintainer** — an invalid upstream response must leave the published snapshot intact. Read-only PR checks and staging precede the only writer.
- **Recruiter** — the school line was illegible inside a shrinking cover. It now appears in the first sentence. Project titles lead directly to source.
- **Research supervisor** — the CPU/CUDA finding is qualified by pilot size, exact recovery by its recorded scope, and the prototype by an explicit security limitation.
- **Mobile visitor** — moving the biography outside the image and enlarging the panel captions reduced the need to zoom. At phone widths, the dot field blends into tone. The cover links to the full-size views.
- **Final copy and visual review** — removed the welcome text, fictional activity fallback, quote, trophies, terminal prompt and skill wall. Kept the tools list short. No generated photo, synthetic project screenshot or looping effect was added. The one synthetic input is identified in the document example.

## Acceptance review

These are subjective scores on a ten-point scale. The exact tests and unverified cases above take precedence.

| Criterion | Score | Basis |
| --- | ---: | --- |
| Originality | 9.3 | A custom H, avatar field and activity marks use the same geometry. |
| Braille artwork fidelity | 9.1 | Five prototypes and three diffusion trials. Native avatar hues win over the reference palette. The finest points merge on small screens. |
| Typography | 9.0 | Subset Inter Tight for the cover and diagrams. GitHub controls all prose. |
| Composition | 9.1 | The first project's comparison fits early in the page, with a single reading order. |
| Premium aesthetic | 9.0 | Restrained accent and consistent caption rails. Native link colors are outside the design palette. |
| Technical credibility | 9.4 | Direct artifacts, revisions, scoped totals and no benchmark extrapolation. |
| Project presentation | 9.2 | Four distinct visual proofs. Panorama is an offscreen demonstration. |
| Motion handling | 9.0 | Stable first frame and voluntary playback through the recorded demo. No inline animation to grade. |
| Dark theme | 9.2 | Cover type contrast 18.2 to 1. Shadow detail remains subtle. |
| Light theme | 9.0 | Warm substrate and ink coverage. Cover type contrast 15.8 to 1. |
| Mobile | 9.0 | Ten combinations pass, plus hosted narrow captures. Small labels are supplemented in text. |
| Accessibility | 8.8 | Six image alternatives, native links, no autoplay and a readable data file. No assistive technology session. |
| GitHub compatibility | 9.3 | Both hosted themes resolved the expected assets. Final profile context awaits merge. |
| Loading performance | 9.4 | The larger theme uses 588,391 image bytes. No network speed claim. |
| Automation reliability | 8.9 | Real read-only integration passed. Publication and future scheduled runs still need observation. |
| Maintainability | 9.0 | Two runtime dependencies, pinned actions, reproducible checks. Manual exhibit captures need more tools. |
| Absence of generic filler | 9.3 | Each featured visual has an inspectable source. Scores and design commentary stay off the public profile. |
