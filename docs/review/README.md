# HAWIKE profile review

Updated on 30 December 2026. [Open the branch on GitHub](https://github.com/hawike22405/hawike22405/tree/redesign/premium-engineering-profile#readme) · [Artwork and experiments](../artwork.md) · [Evidence](../evidence.md) · [Maintenance](../maintenance.md)

## Hosted screenshots

These are article captures in an isolated Chromium 161 session. Before preserves the 29 December public profile. After shows [the updated branch](https://github.com/hawike22405/hawike22405/tree/3df4637d562be3b93e6d135a4b8aa02466a1bf54#readme) served by GitHub on 30 December. The branch uses GitHub's repository typography. The public profile still uses the default branch.

| Browser width | Before | After |
| --- | --- | --- |
| 1,376 px | [Dark](before-dark.webp) · [Light](before-light.webp) | [Dark](after-dark.webp) · [Light](after-light.webp) |
| 390 px | [Dark](before-mobile-dark.webp) · [Light](before-mobile-light.webp) | [Dark](after-mobile-dark.webp) · [Light](after-mobile-light.webp) |

The new hosted article measured 838 and 324 CSS px across. Both had zero excess scroll width. All 15 images decoded, selected the expected theme and matched the checked-in bytes in all four captures. At 390 px, both directory plates switched to their compact layouts. The six anchor destinations survived GitHub’s sanitizer, as did the separate link to the portrait guide. At the narrower width, each contact link measured 107 × 31 px. Opening the three text disclosures caused no overflow. With all image requests blocked at both widths, every inventory name and all six text links remained readable in both themes. The old article measured 846 and 308 px. Some old external widgets returned errors or were still animating at capture. Screenshots are compressed for review.

## Technology and contact studies

| Section | Rendered concepts | Hosted result |
| --- | --- | --- |
| Technology | [Dark](technology-dark.webp) · [Light](technology-light.webp) | [Dark](stack-dark.webp) · [Light](stack-light.webp) |
| Contact | [Dark](contact-dark.webp) · [Light](contact-light.webp) | [Dark](links-dark.webp) · [Light](links-light.webp) |

The original studies compare three layouts per section at 780 and 320 px. They predate the color pass. The result column shows crops of the hosted README.

- **Technology** — The two-column and four-line experiments squeezed the pairing captions to about 10 px on phones. The four featured pairs follow the project order and leave room for full names. The index underneath sets 37 project entries and 31 coursework and exploration entries in rows with measured word wrapping. It moves category titles above the rows on narrow screens. Rust keeps a screened silhouette. Python gets two interlocking colors. Figma keeps its five lobes. Fine outlines stay solid. A reader can expand both lists as native text.
- **Contacts** — Six across reduced the labels to about 8 px. A directory of handles gave too much space to long URLs. Two rows keep the professional destinations first, with six distinct anchors and a disclosure for copyable handles. Each mark and label uses its own palette on the same paper.
- **Contrast** — Across 110 swatches the lowest measured text contrast after 8-bit conversion was 4.5004 to 1 on dark and 4.5006 to 1 on light. This measures solid foregrounds against the actual paper, excluding antialiased edges. Tests check hue, monochrome switching, the Instagram gradient and 17 small technology masks. [Sources and licenses](../brands.md) · [Regression tests](../../tests/test_brand.py)

## Contribution city

[Hosted dark](activity-dark.webp) · [Hosted light](activity-light.webp) · [Daily data](../../data/days.csv) · [Projection and counting](../maintenance.md#contribution-city)

| Same 182 dates | Observation at 800 px |
| --- | --- |
| [Crimson, linear](city-crimson.webp) | Matches the cover accent but compresses the shorter buildings into nearly identical plinths. |
| [Green, square root](city-green.webp) | Resolves low counts and creates a clear silhouette. The single material leaves repository language out of the picture. |
| [Language colors, square root](city-languages.webp) | The selected version gives each day one material, including a neutral one where evidence is insufficient. A key uses the same three faces as the buildings. |

The renderer uses solid RGB masonry, two differently lit walls, a recessed roof, staggered joints and inset windows. Windows are architectural detail. Height encodes the daily count. The previous dot chart had no depth. In this projection, close towers can hide shorter ones, especially on phones. The daily table makes every value and language available independently of color and visibility.

From 1 July through 29 December 2026 the calendar showed **600 contributions on 47 days**, a peak of **56** on 1 September, an ending streak of **4** and a longest run of **8** days. TypeScript led on 17 days, Python on 16, JavaScript on four and QML on one. Nine days lacked a unique attributable leader. These are commit-weighted current repository languages. GitHub does not identify the language of each modified line in this query.

## Profile width checks

The second pass uses the profile's 14 px Markdown context with CSS fetched from the public profile, [GitHub-rendered Markdown](https://docs.github.com/en/rest/markdown/markdown) and the branch's files. It isolates exact content widths independently of GitHub’s sidebars. Links below open full-page captures.

| Content width | Dark | Light | Height | Overflow |
| ---: | --- | --- | ---: | ---: |
| 800 px | [View](dark-800.webp) | [View](light-800.webp) | 4,322 px | 0 |
| 760 px | [View](dark-760.webp) | [View](light-760.webp) | 4,226 px | 0 |
| 600 px | [View](dark-600.webp) | [View](light-600.webp) | 3,778 px | 0 |
| 390 px | [View](dark-390.webp) | [View](light-390.webp) | 4,060 px | 0 |
| 320 px | [View](dark-320.webp) | [View](light-320.webp) | 3,869 px | 0 |

To repeat, install the optional [Playwright](../../studies/preview.py) test dependency with `uv run --with playwright==1.66.1 playwright install chromium --only-shell`. Run `uv run studies/preview.py` with an authenticated GitHub CLI. The harness checks theme selection, decoding, aspect ratios within one pixel, image alternatives, native inventory, contact targets, expanded text links and horizontal bounds. It saves PNGs under .preview. No test code runs in the README.

GitHub documents [theme-aware pictures](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github) and [relative paths](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-the-repository-readme). [GitHub Markup](https://github.com/github/markup#github-markup) explains the sanitizer. Native headings and links carry the navigation. Static img elements provide the fallbacks. Chromium testing included reduced motion. Physical iOS and Android devices, screen readers and GitHub's native mobile apps remain untested.

### Image dimensions and fallbacks

All 15 images use the light edition as the static fallback. With GitHub-rendered markup and profile CSS in Chromium, explicit intrinsic sizes on the img or matched source distorted the artwork. A 2,160 × 810 cover rendered at 320 × 810 and 800 × 810. The 520 × 150 contact source overrode the tile width and filled 320 × 150. With percentage widths alone the same elements measured 320 × 120, 800 × 300 and 106 × 30 respectively. The README keeps proportional scaling. Content can shift while images load. [Design re-review](https://github.com/hawike22405/hawike22405/pull/1#issuecomment-8208733245)

## Payload and verification

| Image bytes | Dark | Light |
| --- | ---: | ---: |
| Cover | 117,820 | 255,498 |
| Cover plus first project | 285,034 | 422,596 |
| Four exhibits | 310,915 | 310,323 |
| Project pairs | 40,636 | 41,154 |
| Two directories, desktop | 136,518 | 138,258 |
| Two directories, compact | 130,020 | 130,884 |
| Six linked contact images | 20,744 | 20,514 |
| City and key | 182,384 | 190,094 |
| Previous 13 images | 501,726 | 637,694 |
| Current 15 images, desktop | 809,017 | 955,841 |
| Current 15 images, compact | 802,519 | 948,467 |
| Separate 1,728 px field, on demand | 481,842 | 1,342,272 |

These are the selected files’ byte lengths before transport headers. Desktop and compact rows are alternatives. The added cost comes mainly from two lossless text plates and the detailed isometric calendar. Only the selected theme and directory width load. The cover and first exhibit remain unchanged and together stay below 500 kB. The full-size portrait, typeface, masks, studies and review captures do not load with the profile.

- All 19 GitHub destinations returned HTTP 200. Instagram, X and Reddit also returned 200, which can include access screens. LinkedIn returned 999. See [contact checks](../evidence.md#public-contacts) for the original destinations and limitations.
- Local verification ran 63 tests, offline validation and dry run, live generation, a forced live dry run, Ruff and actionlint 1.7.12. Two unfiltered clone attempts hit the 90-second limit. Deferring large blobs restored the full recount. The four projects still contained 9,856 source lines. A local Git fixture tests that selected files larger than the transfer threshold still reach the counter. [PR checks](https://github.com/hawike22405/hawike22405/pull/1/checks) run read-only. Publishing requires a trusted main run.
- Normal merges of main at `5d9ab65` and `3bd4f83` kept the two retired outputs deleted. Their only incoming changes were timestamps. Both merge trees matched their respective pre-merge redesigns. The [cache fix](https://github.com/hawike22405/hawike22405/pull/1#discussion_r5093903706) and [six further findings](https://github.com/hawike22405/hawike22405/pull/1#issuecomment-8208554256) have test evidence.
- A second review questioned [recursive traversal](https://github.com/hawike22405/hawike22405/pull/1#discussion_r5093955129) and [language attribution](https://github.com/hawike22405/hawike22405/pull/1#discussion_r5093955343). Git returned identical trees for the combined and separated flags. A real nested fixture with duplicate .JS and .js files and a .ts copy now counts one line of JavaScript and one of TypeScript. The four live projects retained the same totals after a forced recount.
- The old rule measured 2.69 to 1 on dark paper and 2.31 to 1 on light. The current rule measures 3.66 and 3.58 against paper. A second check against the adjacent ground tile caught an initial 2.85 on light. Lightening that tile brought both themes to about 3.10. [Grid and geometry tests](../../tests/test_skyline.py) · [Project framing](../../tests/test_themes.py)

## Design decisions

The initial [54-file tree](https://github.com/hawike22405/hawike22405/tree/9a91c77e6f85a03bcf6a06c57fbf880fc8adfb5c) used a 46-column ASCII raster in a timestamped SVG. Its LOC badge counted JSON, Markdown and generated sources alongside code. The game generator could substitute a seeded waveform for sparse or unavailable activity. The checked-in HTML at that revision identified its data as sample. The old source, license and generated outputs remain in Git history. The profile now references no game files, third-party statistics widgets, tracking counters or social badges.

The [2026 design retrospective](https://www.creativebloq.com/features/what-2026-got-wrong-and-what-it-got-right-according-to-creatives) and [2027 type forecast](https://www.fontfabric.com/blog/top-10-typography-trends-for-2027-character-meets-clarity/) informed the decision to test a custom letterform against a conventional editorial masthead. Forecasts were treated as opinions. [Stefan Vitasović’s case study](https://tympanus.net/codrops/2025/03/05/case-study-stefan-vitasovic-portfolio-2025/) and [Nathan Dallaire’s project tour](https://tympanus.net/codrops/2026/01/08/from-whats-a-string-to-sites-of-the-day-nathan-dallaires-high-end-web-experiences/) prompted a test of how much a single shader frame could communicate. [Giorgia Lupi’s data work](https://giorgialupi.com/design), [Pentagram’s MIT Media Lab identity](https://www.pentagram.com/work/mit-media-lab) and [Primer](https://primer.style/) informed the choice to use a consistent mark, explicit measurement units and GitHub’s own type for navigation.

Review lenses below describe design judgments, not an external user study.

- **Designer** — the original circular emitters were too hard beside the supplied reference. A second pass used a softer squared aperture and two diffusion scales. The letter H replaced the generic four-point masthead.
- **Engineer** — actual bytes, an offscreen shader, an OpenCV mask and HTTP responses replace stock project cards. The city and the two CSVs share one daily series.
- **Maintainer** — an invalid upstream response must leave the published snapshot intact. Read-only PR checks and staging precede the only writer.
- **Recruiter** — the school line was illegible inside a shrinking cover. It now appears in the first sentence. Project titles lead directly to source.
- **Research supervisor** — the CPU/CUDA finding is qualified by pilot size, exact recovery by its recorded scope, and the prototype by an explicit security limitation.
- **Mobile visitor** — moving the biography outside the image and enlarging the panel captions reduced the need to zoom. At phone widths, the dot field blends into tone. A separate link below the cover opens the full-size studies.
- **Final copy and visual review** — removed the welcome text, fictional activity fallback, quote, trophies, terminal prompt and skill wall. Grouped the original tools by context and kept every name as text. No generated photo, synthetic project screenshot or looping effect was added. The one synthetic input is identified in the document example.

## Acceptance review

These are subjective scores on a ten-point scale. The exact tests and unverified cases above take precedence.

| Criterion | Score | Basis |
| --- | ---: | --- |
| Originality | 9.3 | The custom H and portrait share an aperture. The calendar carries the same rhythm into masonry. |
| Braille artwork fidelity | 9.1 | Five prototypes and three diffusion trials. Native avatar hues win over the reference palette. The finest points merge on small screens. |
| Typography | 9.0 | Subset Inter Tight for the cover and diagrams. GitHub controls all prose. |
| Composition | 9.1 | The first project's comparison fits early in the page, with a single reading order. |
| Premium aesthetic | 9.0 | Restrained accent and consistent caption rails. Native link colors are outside the design palette. |
| Technical credibility | 9.4 | Direct artifacts, revisions, scoped totals and no benchmark extrapolation. |
| Project presentation | 9.2 | Four matched pairs of exhibits. Only the frames and data graphics change with the theme. |
| Motion handling | 9.0 | Stable first frame and voluntary playback through the recorded demo. No inline animation to grade. |
| Dark theme | 9.2 | Cover type contrast 18.2 to 1. Shadow detail remains subtle. |
| Light theme | 9.0 | Warm substrate and ink coverage. Cover type contrast 15.8 to 1. |
| Mobile | 9.0 | Ten combinations pass, plus hosted narrow captures. Small labels are supplemented in text. |
| Accessibility | 8.8 | Fifteen image alternatives, native directories and exact daily values. Small calendar labels and no screen reader session. |
| GitHub compatibility | 9.3 | Both hosted themes resolved the expected assets. Final profile context awaits merge. |
| Loading performance | 9.4 | The larger desktop edition uses 955,841 image bytes. No network speed claim. |
| Automation reliability | 8.9 | Real read-only integration passed. Publication and future scheduled runs still need observation. |
| Maintainability | 9.0 | Two runtime dependencies, pinned actions, reproducible checks. Manual exhibit captures need more tools. |
| Absence of generic filler | 9.3 | Each featured visual has an inspectable source. Scores and design commentary stay off the public profile. |
