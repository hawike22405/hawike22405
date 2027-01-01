<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero/light.webp">
  <img width="100%" src="assets/hero/light.webp" alt="Sayan Pal · HAWIKE · A full-color dot-matrix rendering of my GitHub avatar">
</picture>
</p>

I’m a computer science student at Adamas University. I build tools for the Linux desktop and use Rust and Python to study how images change during encryption and recovery. [How I made the dot portrait](docs/artwork.md)

## Selected work

### [Lorenz–BLAKE3 Image Cipher](https://github.com/hawike22405/lorenz-blake3-cipher)

<p>
<a href="https://github.com/hawike22405/lorenz-blake3-cipher/tree/master/demo">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/dark/lorenz.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/light/lorenz.webp">
  <img width="100%" src="assets/projects/light/lorenz.webp" alt="Open the recorded demo · The same tabby cat before encryption and after recovery, with the actual RGB ciphertext payload between them">
</picture>
</a>
</p>

Sanju Ghorai and I built a Rust research prototype that combines a fixed-point Lorenz map with keyed BLAKE3. In the [recorded run](https://github.com/hawike22405/lorenz-blake3-cipher/releases/tag/demo-remaster-b3f3ae8), all **405,900 RGB bytes** came back unchanged.

The [historical evaluation](https://github.com/hawike22405/lorenz-blake3-cipher/blob/master/research/archive/coverage.csv) reports exact recovery for 10,476 images. In a separate [22-image pilot](https://github.com/hawike22405/lorenz-blake3-cipher/blob/master/docs/hybrid-evaluation-progress.md), the optimized CPU run finished ahead of the CUDA-assisted run. Recovery tests don’t prove security. This unaudited prototype is for research only.

### [Panorama Workspace Switcher](https://github.com/hawike22405/Panaroma-Workspace-Switcher)

<p>
<a href="https://github.com/hawike22405/Panaroma-Workspace-Switcher/blob/main/src/panorama.frag">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/dark/panorama.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/light/panorama.webp">
  <img width="100%" src="assets/projects/light/panorama.webp" alt="Read the shader · Three Hyprland desktop captures projected around a cylinder by the Panorama fragment shader">
</picture>
</a>
</p>

A three-finger swipe previews adjacent Hyprland workspaces. My Python helper caches snapshots with grim. Quickshell tracks the gesture in QML while a [GLSL shader](https://github.com/hawike22405/Panaroma-Workspace-Switcher/blob/main/src/panorama.frag) bends the snapshots around a cylinder.

I rendered the shader offscreen with [my Ryoku desktop captures](https://github.com/hawike22405/SP_Ryoku_Config/tree/main/demos).

### [DocKavach v2](https://github.com/hawike22405/DocKavach_v2)

<p>
<a href="https://github.com/hawike22405/DocKavach_v2/blob/peddle-ocr-working/services/ocr_service.py">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/dark/dockavach.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/light/dockavach.webp">
  <img width="100%" src="assets/projects/light/dockavach.webp" alt="Read the OCR pipeline · Synthetic type under uneven lighting, then the black and white output of the project’s OpenCV preprocessing function">
</picture>
</a>
</p>

Our [team](docs/evidence.md#dockavach-v2) built a Next.js and Flask document screening prototype. OpenCV cleans up the scan before PaddleOCR reads it. For passports, the [pipeline](https://github.com/hawike22405/DocKavach_v2/blob/peddle-ocr-working/services/ocr_service.py) also reads the machine-readable zone separately. The example shows preprocessing on synthetic text.

### [Redis Rate Limiter](https://github.com/hawike22405/Redis_Rate_Limiter)

<p>
<a href="https://github.com/hawike22405/Redis_Rate_Limiter/blob/main/tests/test_api.py">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/dark/redis.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/light/redis.png">
  <img width="100%" src="assets/projects/light/redis.png" alt="View the API tests · One client, ten seconds between requests. Five HTTP 200s, a 429 at 50 seconds, then a 200 at the next minute boundary">
</picture>
</a>
</p>

My FastAPI coursework limits each client to five requests per UTC minute. A Redis Lua script increments the counter and sets its expiry atomically. In the [test trace](docs/evidence.md#redis-rate-limiter), request six returned HTTP 429. Ten seconds later the next window opened.

## Technology in my projects

<p><picture><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/pairs.webp"><img width="100%" src="assets/directory/light/pairs.webp" alt="In project order · Rust with BLAKE3, Linux with Quickshell, React with Next.js, Python with FastAPI"></picture></p>

<p><picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/directory/dark/projects-compact.webp"><source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/directory/light/projects-compact.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/projects.webp"><img width="100%" src="assets/directory/light/projects.webp" alt="Desktop · Linux, Hyprland, Wayland, Quickshell, QML, GLSL, Lua. Image processing · Rust, BLAKE3, CUDA experiments, NumPy, Pillow, OpenCV, PaddleOCR. Web · TypeScript, JavaScript, React, Next.js, Tailwind CSS, Three.js, Vite. APIs and storage · Python, FastAPI, Flask, Node.js, Express, Socket.IO, Redis, MongoDB. Automation · Bash and shell scripting, PowerShell, systemd, Git, GitHub, GitHub Actions, Docker, npm"></picture></p>

<details>
<summary>Project technologies as text</summary>

- **Desktop** · Linux, Hyprland, Wayland, Quickshell, QML, GLSL, Lua
- **Image processing** · Rust, BLAKE3, CUDA experiments, NumPy, Pillow, OpenCV, PaddleOCR
- **Web** · TypeScript, JavaScript, React, Next.js, Tailwind CSS, Three.js, Vite
- **APIs and storage** · Python, FastAPI, Flask, Node.js, Express, Socket.IO, Redis, MongoDB
- **Automation** · Bash and shell scripting, PowerShell, systemd, Git, GitHub, GitHub Actions, Docker, npm

</details>

### Coursework and tools I’ve explored

<p><picture><source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/directory/dark/exploration-compact.webp"><source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/directory/light/exploration-compact.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/exploration.webp"><img width="100%" src="assets/directory/light/exploration.webp" alt="Languages and data · C, C++, Java, HTML5, CSS3, MySQL, PostgreSQL, LaTeX. Simulation · Cisco Packet Tracer, SIM8085, VHDL simulation. Linux setups · CachyOS, Ryoku Linux, Arch Linux, Linux Mint, Kali Linux, Omarchy, KDE Plasma, GNOME. Environments · Windows, macOS, VS Code, Windows Terminal, Zsh, TTY. Platforms · Vercel, Railway. Design · Adobe Photoshop, Blender, Figma, Canva"></picture></p>

<details>
<summary>Coursework and tools as text</summary>

- **Languages and data** · C, C++, Java, HTML5, CSS3, MySQL, PostgreSQL, LaTeX
- **Simulation** · Cisco Packet Tracer, SIM8085, VHDL simulation
- **Linux setups** · CachyOS, Ryoku Linux, Arch Linux, Linux Mint, Kali Linux, Omarchy, KDE Plasma, GNOME
- **Environments** · Windows, macOS, VS Code, Windows Terminal, Zsh, TTY
- **Platforms** · Vercel, Railway
- **Design** · Adobe Photoshop, Blender, Figma, Canva

</details>

## Open source

- **Merged** · [ryostore #287](https://github.com/Ryoku-dev/ryostore/pull/287) — Made the Shima Wi-Fi list scroll past the first eight networks.
- **Merged** · [ryoku #1344](https://github.com/Ryoku-dev/ryoku/pull/1344) — Added an opt-in audio setting for custom shell reload videos.
- **Merged** · [Competitive Programming #9](https://github.com/ankan-web/Competitive_Programming/pull/9) — Repaired pull request validation and retry handling for a course repository.
- **Closed without merge** · [ryofiles #1](https://github.com/Ryoku-dev/ryofiles/pull/1) — Proposed reading localized folder names from XDG. The maintainer [confirmed an independent fix](https://github.com/Ryoku-dev/ryofiles/pull/1#issuecomment-8161221204).

## GitHub activity

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/telemetry/dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/telemetry/light.webp">
  <img width="100%" src="assets/telemetry/light.webp" alt="Isometric calendar of 651 GitHub contributions on 50 active days. The busiest day had 56 contributions.">
</picture>
</p>

**3 Jul 2026 – 31 Dec 2026** · 651 contributions on 50 days · Daily peak **56**

Each tile is a day. Building height follows the square root of the contribution count. Color shows the [leading repository language](docs/maintenance.md#contribution-city) by commit count. Gray covers ties and unclassified days.

**Consecutive active days** · At period end **6** · Longest run **8**

[Daily counts and languages](data/days.csv) · [Weekly totals](data/weeks.csv)

[13 public repositories](https://github.com/hawike22405?tab=repositories) with 20 stars, excluding forks and archives. The four featured projects contain [10,112 source lines](data/source.json), including tests, tools and collaborators’ code. [Counting rules](docs/maintenance.md#measurements)

## Contact

<p><a href="mailto:gamesrfun22405@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/envelope.webp"><img width="33%" src="assets/directory/light/envelope.webp" alt="Email"></picture></a><a href="https://www.linkedin.com/in/sayan-pal-446b9a238/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/linkedin.webp"><img width="33%" src="assets/directory/light/linkedin.webp" alt="LinkedIn"></picture></a><a href="https://github.com/hawike22405"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/github.webp"><img width="33%" src="assets/directory/light/github.webp" alt="GitHub"></picture></a><a href="https://www.instagram.com/hawike22405/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/instagram.webp"><img width="33%" src="assets/directory/light/instagram.webp" alt="Instagram"></picture></a><a href="https://x.com/Sayanpal22405"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/x-twitter.webp"><img width="33%" src="assets/directory/light/x-twitter.webp" alt="X (Twitter)"></picture></a><a href="https://www.reddit.com/user/Tipsy_spirit_5002/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/reddit.webp"><img width="33%" src="assets/directory/light/reddit.webp" alt="Reddit"></picture></a></p>

<details>
<summary>Addresses and handles</summary>

- [Email](mailto:gamesrfun22405@gmail.com) · `gamesrfun22405@gmail.com`
- [LinkedIn](https://www.linkedin.com/in/sayan-pal-446b9a238/) · `sayan-pal-446b9a238`
- [GitHub](https://github.com/hawike22405) · `hawike22405`
- [Instagram](https://www.instagram.com/hawike22405/) · `hawike22405`
- [X (Twitter)](https://x.com/Sayanpal22405) · `Sayanpal22405`
- [Reddit](https://www.reddit.com/user/Tipsy_spirit_5002/) · `Tipsy_spirit_5002`

</details>
