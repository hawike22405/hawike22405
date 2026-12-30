# HAWIKE profile review

Updated on 30 December 2026. [Open the branch on GitHub](https://github.com/hawike22405/hawike22405/tree/redesign/premium-engineering-profile#readme) · [Artwork and experiments](../artwork.md) · [Evidence](../evidence.md) · [Maintenance](../maintenance.md)

## Hosted screenshots

These are article captures in an isolated Chromium 161 session. Before preserves the 29 December public profile. After shows [the updated branch](https://github.com/hawike22405/hawike22405/tree/ee5e6a4250f7508f4182ddc91193666fe27fde2f#readme) served by GitHub on 30 December. The branch uses GitHub's repository typography. The public profile still uses the default branch.

| Browser width | Before | After |
| --- | --- | --- |
| 1,376 px | [Dark](before-dark.webp) · [Light](before-light.webp) | [Dark](after-dark.webp) · [Light](after-light.webp) |
| 390 px | [Dark](before-mobile-dark.webp) · [Light](before-mobile-light.webp) | [Dark](after-mobile-dark.webp) · [Light](after-mobile-light.webp) |

The new hosted article measured 838 and 324 CSS px across. Both had zero excess scroll width. All 13 images decoded and selected the expected theme. The six anchor destinations survived GitHub’s sanitizer, as did the separate link to the portrait guide. At the narrower width, each contact link measured 107 × 31 px. Opening the text directory caused no overflow. With all image requests blocked at 324 px, every inventory name and all six text links remained readable in both themes. The old article measured 846 and 308 px. Some old external widgets returned errors or were still animating at capture. Screenshots are compressed for review.

## Technology and contact studies

| Section | Rendered concepts | Hosted result |
| --- | --- | --- |
| Technology | [Dark](technology-dark.webp) · [Light](technology-light.webp) | [Dark](stack-dark.webp) · [Light](stack-light.webp) |
| Contact | [Dark](contact-dark.webp) · [Light](contact-light.webp) | [Dark](links-dark.webp) · [Light](links-light.webp) |

The studies show the graphical part of each option at 780 and 320 px, top to bottom. The hosted results are crops of the actual branch article.

- **Technology** — The two-column index tied each mark to an application, but its captions were hard to scan on mobile. The screened row gave the names more room. The four-line table made the pairings explicit but the 320 px version reduced the labels to about 10 px. The final row pairs each technology with a tool from the corresponding project in reading order. Rust and Python have enough solid area for a dot screen. The fine contours of Tux and React stay solid. All 68 directory entries remain searchable outside the image, with coursework and other tools separated from project use.
- **Contact** — The six-across strip reduced the names to about 8 px. The handle directory made long URLs dominate and required small text. The two-row version preserves a separate tap target for each address, with professional links first. The final version keeps brand marks monochrome, reserves crimson for email, and moves copyable addresses into a native disclosure. [Sources and licenses](../../assets/marks/README.md)
- **Rendering cost** — Both sections use the existing font and local masks. The final lossless WebP graphics add about 50 kB per theme. The provisional PNGs were over 120 kB per theme. All options were evaluated as static compositions. No remote logo service or web font is requested.

## Profile width checks

The second pass uses the profile's 14 px Markdown context with CSS fetched from the public profile, [GitHub-rendered Markdown](https://docs.github.com/en/rest/markdown/markdown) and the branch's files. It isolates exact content widths independently of GitHub’s sidebars. Links below open full-page captures.

| Content width | Dark | Light | Height | Overflow |
| ---: | --- | --- | ---: | ---: |
| 800 px | [View](dark-800.webp) | [View](light-800.webp) | 3,351 px | 0 |
| 760 px | [View](dark-760.webp) | [View](light-760.webp) | 3,306 px | 0 |
| 600 px | [View](dark-600.webp) | [View](light-600.webp) | 3,148 px | 0 |
| 390 px | [View](dark-390.webp) | [View](light-390.webp) | 3,112 px | 0 |
| 320 px | [View](dark-320.webp) | [View](light-320.webp) | 3,212 px | 0 |

To repeat, install the optional [Playwright](../../studies/preview.py) test dependency with `uv run --with playwright==1.66.1 playwright install chromium --only-shell`. Run `uv run studies/preview.py` with an authenticated GitHub CLI. The harness checks theme selection, decoding, aspect ratios within one pixel, image alternatives, native inventory, contact targets, expanded text links and horizontal bounds. It saves PNGs under .preview. No test code runs in the README.

GitHub documents [theme-aware pictures](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github) and [relative paths](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-the-repository-readme). [GitHub Markup](https://github.com/github/markup#github-markup) explains the sanitizer. Native headings and links carry the navigation. Static img elements provide the fallbacks. Chromium testing included reduced motion. Physical iOS and Android devices, screen readers and GitHub's native mobile apps remain untested.

### Image dimensions and fallbacks

All 13 images use the light edition as the static fallback. With GitHub-rendered markup and profile CSS in Chromium, explicit intrinsic sizes on the img or matched source distorted the artwork. A 2,160 × 810 cover rendered at 320 × 810 and 800 × 810. The 520 × 150 contact source overrode the tile width and filled 320 × 150. With percentage widths alone the same elements measured 320 × 120, 800 × 300 and 106 × 30 respectively. The README keeps proportional scaling. Content can shift while images load. [Design re-review](https://github.com/hawike22405/hawike22405/pull/1#issuecomment-8208733245)

## Payload and verification

| Image bytes | Dark | Light |
| --- | ---: | ---: |
| Cover | 117,820 | 255,498 |
| Cover plus first project | 285,034 | 422,596 |
| Four exhibits | 310,915 | 310,323 |
| Project pairs | 32,572 | 31,158 |
| Six linked contact images | 18,184 | 18,596 |
| Calendar | 22,235 | 22,119 |
| All 13 README images | 501,726 | 637,694 |
| Separate 1,728 px field, on demand | 481,842 | 1,342,272 |

These are file sizes, excluding GitHub chrome, network headers, browser cache and review files. The covers differ in transfer cost because the ink field covers more of the light plate. The cover and first project fit the 500 kB target even with the ciphertext preview. The entire set of README images stays under 640 kB per theme. The full-resolution fields, typeface and comparison studies are never requested by the README.

- Of 23 distinct HTTPS destinations in the profile, all 19 GitHub links and Instagram returned the expected pages. LinkedIn, X and Reddit limited automated access. See the [contact checks](../evidence.md#public-contacts) for the evidence and limitations.
- [PR verification](https://github.com/hawike22405/hawike22405/actions/runs/52671643444) passed 34 tests, offline snapshot validation and a live read-only build. The main-only publishing job was skipped. A local forced live recount returned 9,856 source lines. The next live refresh advanced the calendar to 29 December. Its repeat wrote no changes. The read-only offline dry run, Ruff and actionlint 1.7.12 also passed.
- A normal merge of main at `5d9ab65` kept the two retired outputs deleted. Their only incoming changes were timestamps. The merge tree matched the pre-merge redesign. The [cache fix](https://github.com/hawike22405/hawike22405/pull/1#discussion_r5093903706) and [six further findings](https://github.com/hawike22405/hawike22405/pull/1#issuecomment-8208554256) have test evidence.
- A second review questioned [recursive traversal](https://github.com/hawike22405/hawike22405/pull/1#discussion_r5093955129) and [language attribution](https://github.com/hawike22405/hawike22405/pull/1#discussion_r5093955343). Git returned identical trees for the combined and separated flags. A real nested fixture with duplicate .JS and .js files and a .ts copy now counts one line of JavaScript and one of TypeScript. The four live projects retained the same totals after a forced recount.
- The weekly rule was 2.69:1 on dark paper and 2.31:1 on light paper. It now measures 3.66:1 and 3.58:1 respectively. The accent dots remain stronger at 5.95:1 and 6.05:1. The same rule frames the shader capture and carries the Redis request sequence. [Contrast and pixel checks](../../tests/test_themes.py)
- The 26 weeks ending 29 December contain 600 contributions on 47 active days. [Measurement notes](../maintenance.md#measurements) preserve the previous calendar comparison. The [evidence log](../evidence.md) distinguishes the recorded research run, historical archive and 22-input pilot.

## Design decisions

The initial [54-file tree](https://github.com/hawike22405/hawike22405/tree/9a91c77e6f85a03bcf6a06c57fbf880fc8adfb5c) used a 46-column ASCII raster in a timestamped SVG. Its LOC badge counted JSON, Markdown and generated sources alongside code. The game generator could substitute a seeded waveform for sparse or unavailable activity. The checked-in HTML at that revision identified its data as sample. The old source, license and generated outputs remain in Git history. The profile now references no game files, third-party statistics widgets, tracking counters or social badges.

The [2026 design retrospective](https://www.creativebloq.com/features/what-2026-got-wrong-and-what-it-got-right-according-to-creatives) and [2027 type forecast](https://www.fontfabric.com/blog/top-10-typography-trends-for-2027-character-meets-clarity/) informed the decision to test a custom letterform against a conventional editorial masthead. Forecasts were treated as opinions. [Stefan Vitasović’s case study](https://tympanus.net/codrops/2025/03/05/case-study-stefan-vitasovic-portfolio-2025/) and [Nathan Dallaire’s project tour](https://tympanus.net/codrops/2026/01/08/from-whats-a-string-to-sites-of-the-day-nathan-dallaires-high-end-web-experiences/) prompted a test of how much a single shader frame could communicate. [Giorgia Lupi’s data work](https://giorgialupi.com/design), [Pentagram’s MIT Media Lab identity](https://www.pentagram.com/work/mit-media-lab) and [Primer](https://primer.style/) informed the choice to use a consistent mark, explicit measurement units and GitHub’s own type for navigation.

Review lenses below describe design judgments, not an external user study.

- **Designer** — the original circular emitters were too hard beside the supplied reference. A second pass used a softer squared aperture and two diffusion scales. The letter H replaced the generic four-point masthead.
- **Engineer** — actual bytes, an offscreen shader, an OpenCV mask and HTTP responses replace stock project cards. The chart is backed by a CSV.
- **Maintainer** — an invalid upstream response must leave the published snapshot intact. Read-only PR checks and staging precede the only writer.
- **Recruiter** — the school line was illegible inside a shrinking cover. It now appears in the first sentence. Project titles lead directly to source.
- **Research supervisor** — the CPU/CUDA finding is qualified by pilot size, exact recovery by its recorded scope, and the prototype by an explicit security limitation.
- **Mobile visitor** — moving the biography outside the image and enlarging the panel captions reduced the need to zoom. At phone widths, the dot field blends into tone. A separate link below the cover opens the full-size studies.
- **Final copy and visual review** — removed the welcome text, fictional activity fallback, quote, trophies, terminal prompt and skill wall. Grouped the original tools by context and kept every name as text. No generated photo, synthetic project screenshot or looping effect was added. The one synthetic input is identified in the document example.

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
| Project presentation | 9.2 | Four matched pairs of exhibits. Only the frames and data graphics change with the theme. |
| Motion handling | 9.0 | Stable first frame and voluntary playback through the recorded demo. No inline animation to grade. |
| Dark theme | 9.2 | Cover type contrast 18.2 to 1. Shadow detail remains subtle. |
| Light theme | 9.0 | Warm substrate and ink coverage. Cover type contrast 15.8 to 1. |
| Mobile | 9.0 | Ten combinations pass, plus hosted narrow captures. Small labels are supplemented in text. |
| Accessibility | 8.8 | Thirteen image alternatives, six text fallbacks and measured baseline contrast. No screen reader session. |
| GitHub compatibility | 9.3 | Both hosted themes resolved the expected assets. Final profile context awaits merge. |
| Loading performance | 9.4 | The larger theme uses 637,694 image bytes. No network speed claim. |
| Automation reliability | 8.9 | Real read-only integration passed. Publication and future scheduled runs still need observation. |
| Maintainability | 9.0 | Two runtime dependencies, pinned actions, reproducible checks. Manual exhibit captures need more tools. |
| Absence of generic filler | 9.3 | Each featured visual has an inspectable source. Scores and design commentary stay off the public profile. |
