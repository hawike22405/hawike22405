# Project verification for HAWIKE

Read 2026-12-29 from public default-branch trees and GitHub contributor and release endpoints. Panorama, DocKavach v2 and Redis Rate Limiter had no published releases or checked-in screencasts. No public Panorama recording found in the checked Ryostore issues and pull requests.

## Lorenz–BLAKE3 Image Cipher

Sayan Pal and Sanju Ghorai are the [credited authors](https://github.com/hawike22405/lorenz-blake3-cipher/blob/master/LICENSE). The [Rust implementation](https://github.com/hawike22405/lorenz-blake3-cipher/blob/4aad46d02011d79f6b8d426109a7c13ae3241e6d/code/src/cipher.rs) uses fixed-point Lorenz iteration and keyed BLAKE3. This is an unaudited research prototype. Do not use it for sensitive data.

The triptych comes from the [published capture archive](https://github.com/hawike22405/lorenz-blake3-cipher/releases/download/demo-remaster-b3f3ae8/lorenz_blake3_capture.zip) for the [85-second demonstration](https://github.com/hawike22405/lorenz-blake3-cipher/releases/tag/demo-remaster-b3f3ae8), recorded with CPU revision b3f3ae8. [Chelsea by Stefan van der Walt](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.chelsea) is CC0. Input and recovery match byte for byte at 451 × 300 × 3. The center frame contains the actual row-major RGB payload after removing the 81-byte header and 32-byte tag. The README is a compressed preview. Use the archived PNGs and [recovery record](https://github.com/hawike22405/lorenz-blake3-cipher/blob/master/demo/verification/recovery_results.json) for comparisons.

The six collection totals in [coverage.csv](https://github.com/hawike22405/lorenz-blake3-cipher/blob/master/research/archive/coverage.csv) add up to 10,476 historical exact recoveries. These are archived observations. The corpus was not rerun for this profile. In a [separate pilot](https://github.com/hawike22405/lorenz-blake3-cipher/blob/master/docs/hybrid-evaluation-progress.md) the two-image concurrent CPU backend took 7.793 s and the CPU plus CUDA backend took 11.036 s for 22 inputs. The result is specific to those sessions. Full-run GPU dispatch is undocumented. Recovery checks and image statistics cannot establish security.

## Panorama Workspace Switcher

The GitHub slug is `Panaroma-Workspace-Switcher`. Only @hawike22405 appears in contributors. The [Lua bridge](https://github.com/hawike22405/Panaroma-Workspace-Switcher/blob/677da7cb8f99d7af8dec54897172a9d9a817bf18/src/panorama-gestures.lua) feeds horizontal three-finger gestures to a [Quickshell overlay](https://github.com/hawike22405/Panaroma-Workspace-Switcher/blob/677da7cb8f99d7af8dec54897172a9d9a817bf18/src/Overlay.qml#L499-L533). A [Python helper](https://github.com/hawike22405/Panaroma-Workspace-Switcher/blob/677da7cb8f99d7af8dec54897172a9d9a817bf18/src/capture.py#L179-L218) captures and caches workspace snapshots with grim. The [fragment shader](https://github.com/hawike22405/Panaroma-Workspace-Switcher/blob/677da7cb8f99d7af8dec54897172a9d9a817bf18/src/panorama.frag) computes ray–cylinder intersections and interpolates toward a flat view.

The Panorama exhibit ([dark](../assets/projects/dark/panorama.webp), [light](../assets/projects/light/panorama.webp)) is an offscreen OpenGL render of that exact shader using three real published desktop frames. The [desktop](https://github.com/hawike22405/SP_Ryoku_Config/blob/46ed67cba1fcafdf1695198c7fdf988f31d5fbff/demos/desktop.png) is left, the [walkthrough](https://github.com/hawike22405/SP_Ryoku_Config/blob/46ed67cba1fcafdf1695198c7fdf988f31d5fbff/demos/walkthrough.mp4) at 5 s and 21 s supplies center and right. The recording documents Sayan’s Ryoku desktop. The [separate render](../studies/panorama.py) applies Panorama’s shader. No private desktop was captured. The `zoomOut` setting here is 0.60, position 1 and expansion 1. Reproduce with `uv run panorama.py output.png` on an EGL/OpenGL 4.4 host with ffmpeg. The repeat render matched exactly on this host. Hardware and decoder differences may alter pixels.

## DocKavach v2

[Contributors](https://github.com/hawike22405/DocKavach_v2/graphs/contributors) include @hawike22405, @Aditya0850, @SoumyadipDatta and @Aritra-Sudo. The [Next.js client](https://github.com/hawike22405/DocKavach_v2/blob/91513b84981175e70f1318fb0e7590f8c2ae7d49/frontend/src/lib/api.ts#L127-L149) sends documents to a [Flask route](https://github.com/hawike22405/DocKavach_v2/blob/91513b84981175e70f1318fb0e7590f8c2ae7d49/routes/screening.py). The [OCR pipeline](https://github.com/hawike22405/DocKavach_v2/blob/91513b84981175e70f1318fb0e7590f8c2ae7d49/services/ocr_service.py#L21-L88) preprocesses with OpenCV and reads via PaddleOCR. Passport handling crops the lower 28% for MRZ parsing and falls back to full-page text. MongoDB stores screening results. The prototype includes heuristic checks, with no accuracy or deployment inference.

`DocKavach_v2/scan.png` and `DocKavach_v2/mask.png` show synthetic test text and actual output of `_preprocess_for_ocr`. Rebuild from that project revision with `uv run /path/to/dockavach.py` and Liberation Mono Regular. Font path may differ. Tested on Python 3.11, Pillow 10.4.0, NumPy 1.26.4, opencv-contrib-python 4.6.0.66. Only the preprocessing step ran. No Paddle model, person, identity record, or accuracy score was used.

## Redis Rate Limiter

The [README](https://github.com/hawike22405/Redis_Rate_Limiter/blob/900ae7f8892d6b2ad192c5e6c03c5f02876451a0/README.md) identifies this as coursework. Only @hawike22405 appears in contributors. [FastAPI](https://github.com/hawike22405/Redis_Rate_Limiter/blob/900ae7f8892d6b2ad192c5e6c03c5f02876451a0/rate_limiter/app.py) applies [fixed windows](https://github.com/hawike22405/Redis_Rate_Limiter/blob/900ae7f8892d6b2ad192c5e6c03c5f02876451a0/rate_limiter/limiter.py) per client ID and uses [Redis Lua](https://github.com/hawike22405/Redis_Rate_Limiter/blob/900ae7f8892d6b2ad192c5e6c03c5f02876451a0/rate_limiter/store.py) to increment and set first-use expiry atomically. The new minute uses a new key, regardless of when the prior key is deleted.

All nine [upstream tests](https://github.com/hawike22405/Redis_Rate_Limiter/blob/900ae7f8892d6b2ad192c5e6c03c5f02876451a0/tests/test_api.py) passed locally against isolated Redis 7.4.2 over a Unix socket on Python 3.13.18 with the pinned development dependencies. The extra TestClient trace in [the trace script](../studies/redis_trace.py) used a fixed client ID and injected clock. These are observations of quota behavior, not performance measurements.

| Offset from minute start | 0 s | 10 s | 20 s | 30 s | 40 s | 50 s | 60 s |
|---|---|---|---|---|---|---|---|
| HTTP status | 200 | 200 | 200 | 200 | 200 | 429 | 200 |
| Remaining | 4 | 3 | 2 | 1 | 0 | 0 | 4 |
| Retry-After | — | — | — | — | — | 10 | — |

## Selection and attribution

[SP_Ryoku_Config](https://github.com/hawike22405/SP_Ryoku_Config/blob/main/src/bin/install.rs) is a personal setup with a Rust installer. It supplies the desktop captures. [RideKolkata](https://github.com/hawike22405/ridekolkata/tree/main/src/integration) is collaborative React and Three.js work. [SysOps](https://github.com/hawike22405/sysops/releases/tag/v0.1.3) is a Python monitoring utility with multiple contributors. [Zen Orbit Wheel](https://github.com/hawike22405/zen-orbit-wheel) is an experimental tab switcher. These were reviewed, then left out of the four-project selection to keep the page short. Ryoku, Ryofiles, Ryostore, Zen desktop and the feedback extension are forks. The upstream section credits specific pull requests and links to their individual review histories.

School and student status follow the [existing public profile](https://github.com/hawike22405/hawike22405/blob/9a91c77e6f85a03bcf6a06c57fbf880fc8adfb5c/generate_card.py). The prior README published both the email address and LinkedIn URL. LinkedIn returned HTTP 999 to the automated check, so ownership and current reachability could not be confirmed independently. The malformed X URL and unrelated badge links were dropped.
