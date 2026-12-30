"""Set the project pairs and individually linked contact marks for both editions."""

import re
import tomllib
from html import escape
from urllib.parse import urlsplit

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageOps

from . import brand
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
    brand.validate({name for row in groups.values() for name in row} | CONTACTS.keys())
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
    if isinstance(color, Image.Image) and color.size != mask.size:
        color = color.resize(mask.size, Image.Resampling.LANCZOS)
    plate.paste(color, (left, top, left + mask.width, top + mask.height), mask)


def draw_mark(plate, logo, center, size, inks):
    """Use the original silhouette as a mask; never stretch it to a square."""
    if logo == "python":
        for part, ink in zip(("python-blue", "python-yellow"), inks, strict=True):
            symbol(plate, part, center, size, ink)
        return
    color = inks[0]
    if logo == "figma":
        # The five lobes of the Figma mark, read left to right.
        color = Image.new("RGB", (2, 3), inks[4])
        for i, ink in enumerate(inks[:4]):
            color.putpixel((i % 2, i // 2), ImageColor.getrgb(ink))
        color = color.resize((size, size), Image.Resampling.NEAREST)
    if logo == "instagram" and len(inks) > 1:
        inks = (inks[1], inks[0], *inks[2:])
        # Follow the camera glyph's warm lower corner through to violet.
        y, x = np.indices((size, size))
        position = ((size - 1 - y) * 0.75 + x * 0.25) / (size - 1)
        stops = np.linspace(0, 1, len(inks))
        palette = np.array([ImageColor.getrgb(hex_value) for hex_value in inks])
        field = np.stack([np.interp(position, stops, c) for c in palette.T], axis=-1)
        color = Image.fromarray(field.round().astype("uint8"))
    symbol(plate, logo, center, size, color, screen=logo == "rust" and size > 100)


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
        draw_mark(
            plate, item["mark"], (x, y + 118), 155, brand.inks(item["name"], theme)
        )
        for field, offset, size, weight in (
            ("name", 252, 69, 650),
            ("with", 322, 56, 485),
        ):
            face = font(size, weight)
            if d.textlength(item[field], font=face) > width / count - 24:
                raise ValueError(f"Pair label too long for {item['name']}")
            d.text(
                (x, y + offset),
                item[field],
                font=face,
                anchor="mm",
                fill=brand.inks(item[field], theme)[0],
            )
    return plate


def contact(theme, title, mark):
    plate = Image.new("RGB", (520, 150), theme["paper"])
    d = ImageDraw.Draw(plate)
    inks = brand.inks(title, theme)
    mark_color = (theme["invertocat"],) if mark == "github" else inks
    draw_mark(plate, mark, (75, 75), 68, mark_color)
    face = font(61, 590 if title in PRO else 485)
    if d.textlength(title, font=face) > 362:
        raise ValueError(f"Contact label too long for {title}")
    d.text((140, 75), title, font=face, anchor="lm", fill=inks[0])
    if title in PRO:
        d.line((40, 148, 480, 148), fill=theme["rule"], width=3)
    return plate


def balanced_lines(items, width, gap):
    """Wrap whole names, minimizing ragged space across the category."""
    best = {len(items): (0, [])}
    for i in reversed(range(len(items))):
        used = -gap
        choices = []
        for j in range(i, len(items)):
            used += gap + items[j][2]
            if used > width:
                break
            cost, following = best[j + 1]
            choices.append(((width - used) ** 2 + cost, [items[i : j + 1], *following]))
        if not choices:
            raise ValueError(f"Entry too long: {items[i][0]}")
        best[i] = min(choices, key=lambda candidate: candidate[0])
    return best[0][1]


def index_plate(group, theme, *, compact):
    """An inset category column on desktop, stacked headings on phones."""
    width, inset, size = (900, 36, 39) if compact else (1680, 52, 41)
    heading = font(size - 2, 660)
    face = font(size, 525)
    lead = round(size * 1.49)
    first = inset if compact else 446
    gap, icon = 49, size - 3
    rows = []
    y = 20
    for title, names in INDEX[group].items():
        if heading.getlength(title) > (
            width - 2 * inset if compact else first - inset - 24
        ):
            raise ValueError(f"Heading too long: {title}")
        label_y = y + lead // 2
        if compact:
            y += lead
        items, tokens = [], []
        for name in names:
            logo = brand.MARKS.get(name)
            length = round(face.getlength(name)) + (icon + 12 if logo else 0)
            items.append((name, logo, length))
        for line in balanced_lines(items, width - first - inset, gap):
            x = first
            for name, logo, length in line:
                tokens.append((name, logo, x, y + lead // 2))
                x += length + gap
            y += lead
        y += 26
        rows.append((title, label_y, tokens, y - 13))
    plate = Image.new("RGB", (width, y - 1), theme["paper"])
    d = ImageDraw.Draw(plate)
    for title, label_y, tokens, bottom in rows:
        d.text((inset, label_y), title, font=heading, anchor="lm", fill=theme["type"])
        if bottom != rows[-1][-1]:
            d.line((inset, bottom, width - inset, bottom), fill=theme["rule"], width=2)
        for name, logo, x, cy in tokens:
            if x != first:
                mid = x - gap // 2
                d.ellipse((mid - 3, cy - 3, mid + 3, cy + 3), fill=theme["rule"])
            palette = brand.inks(name, theme)
            if logo:
                draw_mark(plate, logo, (x + icon // 2, cy), icon, palette)
                x += icon + 12
            if name == "MySQL":
                d.text((x, cy), "My", font=face, anchor="lm", fill=palette[0])
                d.text(
                    (x + face.getlength("My"), cy),
                    "SQL",
                    font=face,
                    anchor="lm",
                    fill=palette[1],
                )
            else:
                d.text((x, cy), name, font=face, anchor="lm", fill=palette[0])
    return plate


def images(theme):
    yield "pairs.webp", pairs(theme)
    for group in ("projects", "exploration"):
        yield group + ".webp", index_plate(group, theme, compact=False)
        yield group + "-compact.webp", index_plate(group, theme, compact=True)
    for title, item in CONTACTS.items():
        yield item["mark"] + ".webp", contact(theme, title, item["mark"])


def inventory(group):
    return "\n".join(
        f"- **{label}** · {', '.join(items)}" for label, items in INDEX[group].items()
    )


def section(group):
    alt = ". ".join(
        f"{key} · {', '.join(items)}" for key, items in INDEX[group].items()
    )
    label = "Project technologies" if group == "projects" else "Coursework and tools"
    return (
        f"<p>{picture(group, alt, 100, compact=True)}</p>\n\n"
        f"<details>\n<summary>{label} as text</summary>\n\n"
        f"{inventory(group)}\n\n</details>"
    )


def picture(name, alt, width, *, compact=False):
    narrow = ""
    if compact:
        narrow = "".join(
            f'<source media="(max-width: 640px) and (prefers-color-scheme: {mode})" srcset="assets/directory/{mode}/{name}-compact.webp">'
            for mode in ("dark", "light")
        )
    return (
        f"<picture>{narrow}"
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
