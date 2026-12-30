"""Set the project pairs and individually linked contact marks for both editions."""

import re
import tomllib
from html import escape
from urllib.parse import urlsplit

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from .design import ROOT, font

INDEX = tomllib.loads((ROOT / "config/directory.toml").read_text())
PAIRS = INDEX["pairs"]
PRO = INDEX["professional"]
CONTACTS = PRO | INDEX["social"]


def validate_config():
    groups = INDEX["projects"] | INDEX["exploration"]
    if not groups or any(
        not row or not all(name.strip() for name in row) for row in groups.values()
    ):
        raise ValueError("Empty technology group")
    names = {name for row in INDEX["projects"].values() for name in row}
    if not PAIRS or any({pair["name"], pair["with"]} - names for pair in PAIRS):
        raise ValueError("Each featured pair needs a text equivalent")
    if len(CONTACTS) != len(PRO) + len(INDEX["social"]) or len(
        {c["mark"] for c in CONTACTS.values()}
    ) != len(CONTACTS):
        raise ValueError("Duplicate contact")
    for title, item in CONTACTS.items():
        target = item["url"]
        url = urlsplit(target)
        if (
            not title.strip()
            or re.search(r'[\s<>"()\[\]]', target)
            or not (
                (
                    url.scheme == "https"
                    and url.hostname
                    and not url.username
                    and url.path.strip("/")
                )
                or re.fullmatch(r"mailto:[\w.+-]+@[\w.-]+\.[a-zA-Z]+", target)
            )
        ):
            raise ValueError(f"Invalid contact for {title}")


def symbol(plate, name, center, size, color, *, screen=False):
    if not re.fullmatch("[a-z0-9-]+", name):
        raise ValueError("Invalid mark name")
    with Image.open(ROOT / f"assets/marks/{name}.png") as original:
        if original.mode != "L" or original.getextrema() != (0, 255):
            raise ValueError(f"Invalid mark mask for {name}")
        mask = ImageOps.contain(original, (size, size), Image.Resampling.LANCZOS)
    if screen:
        # A fine, softly squared aperture on broad strokes only.
        y, x = np.indices((mask.height, mask.width))
        distance = ((x % 5 - 2) ** 4 + (y % 5 - 2) ** 4) ** 0.25
        coverage = np.clip(2.65 - distance, 0.30, 1)
        mask = Image.fromarray((np.asarray(mask) * coverage).astype("uint8"))
    x, y = center
    left, top = x - mask.width // 2, y - mask.height // 2
    plate.paste(color, (left, top, left + mask.width, top + mask.height), mask)


def pairs(theme):
    width = 1560
    columns = min(len(PAIRS), 4)
    rows = (len(PAIRS) + columns - 1) // columns
    plate = Image.new("RGB", (width, 386 * rows), theme["paper"])
    d = ImageDraw.Draw(plate)
    for i, item in enumerate(PAIRS):
        row, col = divmod(i, columns)
        count = min(columns, len(PAIRS) - row * columns)
        x, y = round((col + 0.5) * width / count), 386 * row
        symbol(
            plate,
            item["mark"],
            (x, y + 118),
            155,
            theme["accent"],
            screen=item["mark"] in {"rust", "python"},
        )
        for field, offset, size, weight, ink in (
            ("name", 252, 69, 650, "type"),
            ("with", 322, 56, 480, "secondary"),
        ):
            face = font(size, weight)
            if d.textlength(item[field], font=face) > width / count - 24:
                raise ValueError(f"Pair label too long for {item['name']}")
            d.text(
                (x, y + offset), item[field], font=face, anchor="mm", fill=theme[ink]
            )
    return plate


def contact(theme, title, mark):
    plate = Image.new("RGB", (520, 150), theme["paper"])
    d = ImageDraw.Draw(plate)
    # GitHub provides the Invertocat in the two official monochrome editions.
    ink = {"envelope": "accent", "github": "invertocat"}.get(mark, "type")
    symbol(plate, mark, (75, 75), 68, theme[ink])
    face = font(61, 590 if title in PRO else 485)
    if d.textlength(title, font=face) > 362:
        raise ValueError(f"Contact label too long for {title}")
    d.text((140, 75), title, font=face, anchor="lm", fill=theme["type"])
    if title in PRO:
        d.line((40, 148, 480, 148), fill=theme["rule"], width=3)
    return plate


def images(theme):
    yield "pairs.webp", pairs(theme)
    for title, item in CONTACTS.items():
        yield item["mark"] + ".webp", contact(theme, title, item["mark"])


def inventory(group):
    return "\n".join(
        f"- **{label}** · {', '.join(items)}" for label, items in INDEX[group].items()
    )


def picture(name, alt, width):
    return (
        "<picture>"
        f'<source media="(prefers-color-scheme: dark)" srcset="assets/directory/dark/{name}.webp">'
        f'<img width="{width}%" src="assets/directory/light/{name}.webp" alt="{escape(alt)}">'
        "</picture>"
    )


def technology():
    legend = ", ".join(f"{pair['name']} with {pair['with']}" for pair in PAIRS)
    return f"<p>{picture('pairs', 'In project order · ' + legend, 100)}</p>"


def links():
    anchors, text = [], []
    for label, item in CONTACTS.items():
        target = item["url"]
        address = urlsplit(target).path.rstrip("/").split("/")[-1]
        mark = picture(item["mark"], label, 33)
        anchors.append(f'<a href="{escape(target)}">{mark}</a>')
        text.append(f"- [{label}]({target}) · `{address}`")
    # Keep adjacent anchors together. A whitespace node can wrap the third image.
    return "\n".join(
        (
            "<p>" + "".join(anchors) + "</p>",
            "",
            "<details>",
            "<summary>Addresses and handles</summary>",
            "",
            *text,
            "",
            "</details>",
        )
    )
