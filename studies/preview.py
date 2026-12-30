# /// script
# requires-python = ">=3.13"
# dependencies = ["playwright==1.66.1"]
# ///
"""Render local assets under the public GitHub profile styles at five exact widths."""

import json
import re
import subprocess
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
INDEX = tomllib.loads((ROOT / "config/directory.toml").read_text())
CONTACTS = INDEX["professional"] | INDEX["social"]
OUT = ROOT / ".preview"
PROFILE = "https://github.com/hawike22405"
WIDTHS = (800, 760, 600, 390, 320)


def fetch(url):
    with urlopen(url, timeout=30) as response:
        return response.read().decode()


def article():
    payload = {
        "mode": "gfm",
        "context": "hawike22405/hawike22405",
        "text": (ROOT / "README.md").read_text(),
    }
    body = subprocess.check_output(
        ["gh", "api", "markdown", "--input", "-"],
        input=json.dumps(payload),
        text=True,
        timeout=40,
    )
    profile = fetch(PROFILE)
    styles = re.findall(
        r' href="(https://github\.githubassets\.com/assets/[^"]+\.css)"', profile
    )
    if not styles:
        raise ValueError("No profile styles found")
    with ThreadPoolExecutor(6) as pool:
        css = "\n".join(pool.map(fetch, styles))
    return f'<head><base href="https://github.com/"><style>{css}</style></head><body><main style="padding:24px"><article class="markdown-body entry-content container-lg f5">{body}</article></main></body>'


def asset(route):
    prefix = "https://github.com/assets/"
    path = (ROOT / "assets" / route.request.url.removeprefix(prefix)).resolve()
    if (
        route.request.url.startswith(prefix)
        and path.is_relative_to(ROOT / "assets")
        and path.is_file()
    ):
        route.fulfill(path=path)
    else:
        route.abort()


def render(browser, html, theme):
    page = browser.new_page(color_scheme=theme, reduced_motion="reduce")
    page.route("**/*", asset)
    for width in WIDTHS:
        page.set_viewport_size({"width": width + 48, "height": 950})
        page.set_content(
            f'<html lang="en" data-color-mode="{theme}" data-light-theme="light" data-dark-theme="dark">{html}</html>'
        )
        page.evaluate("Promise.all([...document.images].map(i=>i.decode()))")
        stats = page.locator("article").evaluate("""a => ({
           width: a.clientWidth, height: a.offsetHeight,
           excess: a.scrollWidth-a.clientWidth,
           images: [...a.querySelectorAll('img')].map(i=>i.currentSrc.split('/assets/').at(-1)),
           contacts: [...a.querySelectorAll('a picture img[width="33%"]')].map(i=>[
               i.alt, i.closest('a').getAttribute('href'), i.y, i.height]),
           guide: a.querySelector('a[href="docs/artwork.md"]')?.innerText,
           inventory: a.innerText,
           distorted: [...a.querySelectorAll('img')].some(i=>Math.abs(i.height-i.width*i.naturalHeight/i.naturalWidth)>1),
           missingAlt: [...a.querySelectorAll('img')].some(i=>!i.alt.trim()),
           clipped: [...a.querySelectorAll('img, p, pre, table')].some(i=>i.getBoundingClientRect().right>a.getBoundingClientRect().right+1),
           background: getComputedStyle(document.body).backgroundColor
        })""")
        inventory = stats.pop("inventory")
        groups = page.locator("article details")
        for group in (groups.nth(0), groups.nth(1)):
            group.locator("summary").click()
            inventory += group.inner_text()
            if page.locator("article").evaluate(
                "el => el.scrollWidth > el.clientWidth"
            ):
                raise ValueError("Inventory overflows")
            group.locator("summary").click()
        contacts = stats.pop("contacts")
        if (
            stats["width"] != width
            or stats["excess"]
            or stats["missingAlt"]
            or stats["distorted"]
            or stats["clipped"]
            or not stats["guide"]
            or any(
                name not in inventory
                for group in ("projects", "exploration")
                for row in INDEX[group].values()
                for name in row
            )
        ):
            raise ValueError(stats)
        expected = [
            f"hero/{theme}.webp",
            *(
                f"projects/{theme}/{file}"
                for file in (
                    "lorenz.webp",
                    "panorama.webp",
                    "dockavach.webp",
                    "redis.png",
                )
            ),
            f"directory/{theme}/pairs.webp",
            *(
                f"directory/{theme}/{group}{'-compact' if width + 48 <= 640 else ''}.webp"
                for group in ("projects", "exploration")
            ),
            f"telemetry/{theme}.webp",
            *(f"directory/{theme}/{link['mark']}.webp" for link in CONTACTS.values()),
        ]
        if stats.pop("images") != expected:
            raise ValueError("Theme selection failed")
        if (
            [c[:2] for c in contacts]
            != [[title, entry["url"]] for title, entry in CONTACTS.items()]
            or any(c[3] < 24 for c in contacts)
            or len({c[2] for c in contacts}) != (len(contacts) + 2) // 3
        ):
            raise ValueError(contacts)
        fallback = groups.last
        fallback.locator("summary").click()
        if fallback.locator("a").evaluate_all(
            "nodes => nodes.map(n => n.getAttribute('href'))"
        ) != [item["url"] for item in CONTACTS.values()] or page.locator(
            "article"
        ).evaluate("el => el.scrollWidth > el.clientWidth"):
            raise ValueError("Text directory failed")
        fallback.locator("summary").click()
        page.evaluate("window.scrollTo(0, 0)")
        print(theme, stats)
        page.screenshot(path=OUT / f"{theme}-{width}.png", full_page=True)
    page.close()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    html = article()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for theme in ("light", "dark"):
            render(browser, html, theme)
        browser.close()
