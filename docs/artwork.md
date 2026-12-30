# How the cover is made

[Dark field at 1,728 px](../assets/artwork/dark.webp) · [Light field at 1,728 px](../assets/artwork/light.webp) · [Generator](../scripts/artwork.py)

The H in HAWIKE is drawn from two columns of paired lights and a double crossbar. Those same softly squared apertures appear in the avatar. The city repeats the grid in its masonry and windows. Each building represents one active day. Its height encodes contributions.

## Three directions

![Three studies with actual project imagery. A compact nameplate on black, a warm typographic catalogue, and a red split poster.](studies/directions.webp)

The first study gave the name and the artwork room at 320 px while keeping the research example near the top. The catalogue in the middle needed a second column too narrow for captions on phones. The red poster made the name compete with the actual work. The final cover uses the compact structure, warm paper in light mode and a custom dotted H in place of the early star. School and field of study moved into selectable prose.

## Five experiments with the live avatar

![At left, a sparse two-by-four cell rendering. In the middle, SVG circles. At right, the adaptive LED approach. Below, stochastic stippling and a hybrid halftone. Each has a small-scale check.](studies/prototypes.webp)

The source at review time was a nearly black silhouette with a bright star and a question mark. The RGB channels are close together. No red tint was imposed on it. These are the actual first studies, archived separately from the automatically updated covers.

| Study | WebP bytes | Render ms | RGB error ↓ | Visual inspection |
| --- | ---: | ---: | ---: | --- |
| [Braille cells](studies/braille.webp) | 166,634 | 96 | 19.29 | Strong shape, but the shared color per two-by-four cell creates visible horizontal bands. |
| [SVG circles](studies/svg.webp) | 154,358 | 765 | 17.70 | Regular dots resolve the question mark. Dense shadows compress at small sizes. The [original vector](studies/dots.svg.gz) is 401,385 bytes uncompressed. |
| [Adaptive LED](studies/led.webp) | 165,542 | 43 | 12.24 | Distinct punctuation at 114 px and uninterrupted silhouette edges. Kept for refinement. |
| [Edge stipple](studies/stipple.webp) | 166,390 | 51 | 18.52 | Lively at full size. Jitter softens the narrow star points and makes small shadows gritty. |
| [Braille halftone](studies/hybrid.webp) | 217,432 | 123 | 15.37 | Error diffusion keeps detail, but isolated dots appear in the empty field. |

Timing is a single local generation pass per 864 px image before WebP encoding, including vector rasterization for the second sample. It is not browser load time. Error is mean absolute channel difference on a 0–255 scale after resizing the decoded output and the source to 96 px. It rewards tone preservation, so the comparison also used human inspection of contours, dot placement and thumbnail legibility.

The Braille test packed the eight standard bits into U+2800–U+28FF and drew the corresponding subdots directly to avoid a dependency on system glyph metrics. The SVG study used one circle per retained sample. The stipple used seeded, edge-damped displacement. The hybrid diffused residuals with Floyd–Steinberg weights and a repeating ordered threshold. A fixed palette loses weak color variation. Global contrast expansion or tile equalization risks lifting dark compression noise in this particular source. The chosen method keeps independent RGB channels and boosts local edge contrast instead.

## After comparing the supplied style reference

![Three close views show how the gaps between emitters narrow as diffusion and grid density increase, with detail crops and thumbnails.](studies/diffusion.webp)

The 3,670 px reference has miniature, softly squared lights, deep gaps and luminous clusters. Only the rendering principle carries over. The middle study kept the fine tips distinct. The right one filled in too much of the highlight at small sizes. The final diffusion coefficient is 0.58, between the first two tests, to keep saturated RGB test patches visibly dotted too.

The engine samples a 144 × 144 field for the cover and 288 × 288 for the standalone artwork. Each sample has its own color, intensity and aperture. A two-by-four ordered mask and a local luminance residual preserve edges. A fourth-power distance function rounds the aperture shoulders. Two Gaussian kernels scatter only emitted light. The light edition deposits pigment on warm stock, using complementary channel coverage. Both editions are static. A formation sequence would repeatedly delay the two details that identify this avatar. On narrow or low-density screens the points integrate into tone. Open the full-size fields to inspect them.

The title uses an ASCII and punctuation subset of [Inter Tight](https://github.com/google/fonts/tree/main/ofl/intertight), distributed with its [SIL Open Font License](../assets/type/OFL.txt). The public README loads no fonts or scripts.
