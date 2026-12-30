"""Draw a weekly histogram with a countable mark for every contribution."""

from datetime import date, timedelta

from PIL import Image, ImageDraw

from . import directory
from .design import IDENTITY, PROJECTS, ROOT, font
from .github import PRS, WEEKS, upstream_url


def timeline(data, theme):
    weekly = data["weekly"]
    width, stride = 1560, 1440 / WEEKS
    columns = 5
    pitch = stride / (columns + 1)
    rows = max(10, (max(weekly) + columns - 1) // columns)
    height = min(680, 250 + round(rows * pitch))
    base = height - 64
    chart = Image.new("RGB", (width, height), theme["paper"])
    d = ImageDraw.Draw(chart)
    for x, value, label in [
        (60, sum(weekly), "contributions"),
        (911, data["active_days"], "active days"),
    ]:
        number = f"{value:,}"
        face = font(86, 680)
        d.text((x, 91), number, font=face, anchor="lm", fill=theme["type"])
        d.text(
            (x + d.textlength(number, font=face) + 24, 101),
            label,
            font=font(54, 480),
            anchor="lm",
            fill=theme["secondary"],
        )
    # Preserve one dot per event and avoid clipping on a taller future peak.
    dy = min(pitch, (base - 165) / rows)
    if dy < 3:
        raise ValueError("Chart needs more room for this peak")
    r = min(pitch, dy) * 0.39
    for i, count in enumerate(weekly):
        left = 60 + i * stride
        d.line(
            (left, base + 15, left + stride - pitch, base + 15),
            fill=theme["rule"],
            width=4,
        )
        for j in range(count):
            x = left + pitch * (0.5 + j % columns)
            y = base - (j // columns) * dy
            d.ellipse((x - r, y - r, x + r, y + r), fill=theme["accent"])
    return chart


def table(data):
    start = date.fromisoformat(data["start"])
    lines = ["week_start,week_end,contributions"]
    for count in data["weekly"]:
        lines.append(f"{start},{start + timedelta(days=6)},{count}")
        start += timedelta(weeks=1)
    return "\n".join(lines) + "\n"


def readme(activity, source):
    labels = {
        "MERGED": "Merged",
        "OPEN": "Open",
        "CLOSED": "Closed without merge",
        "DRAFT": "Draft",
    }
    items = []
    for item in PRS:
        link = upstream_url(item)
        title = item["repo"].split("/")[1].replace("_", " ") + f" #{item['number']}"
        state = labels[activity["pull_requests"][link]]
        items.append(f"- **{state}** · [{title}]({link}) — {item['summary']}")
    repos = activity["repositories"]
    weekly = activity["weekly"]
    cipher, panorama, ocr, redis = [f"https://github.com/{name}" for name in PROJECTS]
    template = (ROOT / "config/README.md.in").read_text()
    return template.format(
        **{**IDENTITY, "subject": IDENTITY["subject"].lower()},
        cipher=cipher,
        panorama=panorama,
        ocr=ocr,
        redis=redis,
        technology=directory.technology(),
        projects=directory.inventory("projects"),
        exploration=directory.inventory("exploration"),
        links=directory.links(),
        upstream="\n".join(items),
        repos=len(repos),
        stars=sum(repos.values()),
        total=sum(weekly),
        days=activity["active_days"],
        peak=max(weekly),
        start=date.fromisoformat(activity["start"]).strftime("%d %b %Y").lstrip("0"),
        end=date.fromisoformat(activity["end"]).strftime("%d %b %Y").lstrip("0"),
        loc=f"{sum(p['code'] for p in source.values()):,}",
    )
