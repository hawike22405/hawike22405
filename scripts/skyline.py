"""Orthographic city. One plot per calendar day, projected from an equal-axis grid."""

import colorsys
from datetime import date
from math import ceil, sqrt

from PIL import Image, ImageColor, ImageDraw

from .brand import COLORS, accessible, swatches
from .design import THEMES, font

MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)
WIDTH, MARGIN, SCALE = 1980, 66, 2
OUTPUT = 1720
BLACK = (8, 10, 16)
DARK_TILE, LIGHT_TILE = "#1B1D23", "#E7E2D5"


def rise(count, peak, *, linear=False):
    """A common plinth plus a count-dependent rise. Very high peaks scale the whole city."""
    if not count:
        return 0
    share = count / max(64, peak)
    return 30 + 318 * (share if linear else sqrt(share))


def mix(a, b, t):
    return tuple(round(x + t * (y - x)) for x, y in zip(a, b, strict=True))


def visible(color, backing):
    ink = "#{:02X}{:02X}{:02X}".format(*color)
    return ImageColor.getrgb(accessible(ink, backing, 3.2))


def pigments(language, variant, intensity):
    if variant == "languages":
        colors = swatches(language)
    elif variant == "crimson":
        colors = ["#DC263D"]
    elif variant == "green":
        colors = ["#26A641"]
    else:
        raise ValueError("Unknown skyline palette")
    base = ImageColor.getrgb(colors[0])
    # Use warm yellow ochre in shade. Separate the two blue
    # facades by moving TypeScript toward ultramarine and Python toward steel.
    hue, tone, saturation = colorsys.rgb_to_hls(*(x / 255 for x in base))
    if variant == "languages":
        hue += {"TypeScript": 0.039, "Python": -0.020, "JavaScript": -0.054}.get(
            language, 0
        )

    def paint(lightness, chroma):
        rgb = colorsys.hls_to_rgb(hue, lightness, min(chroma, 1))
        return tuple(round(channel * 255) for channel in rgb)

    # Light paper needs a dark wall silhouette. Dark paper needs a bright roof.
    brick = visible(
        paint(min(0.36, max(0.29, tone * 0.72)), saturation * 0.78), LIGHT_TILE
    )
    shadow = paint(0.18, saturation * 0.71)
    roof = visible(paint(0.53 + 0.14 * intensity, saturation), DARK_TILE)
    windows = paint(0.82 if tone < 0.5 else 0.70, saturation * 1.56)
    if language == "JavaScript" and variant == "languages":
        windows = base
    accent = ImageColor.getrgb(colors[1]) if len(colors) > 1 else windows
    facade = "#{:02X}{:02X}{:02X}".format(*brick)
    return brick, shadow, roof, visible(windows, facade), visible(accent, facade)


def tower(draw, point, week, day, height, palette):
    """Project masonry, window openings and a parapet directly into each facade."""
    left, right, sky, window, accent = palette
    x0, x1, y0, y1 = week + 0.12, week + 0.88, day + 0.12, day + 0.88
    floors = max(1, int((height - 10) / 18))
    for front, wall in ((True, left), (False, right)):

        def face(x, z, front=front):
            return point(x0 + 0.76 * x, y1, z) if front else point(x1, y0 + 0.76 * x, z)

        def panel(x, z, width, h, color):
            draw.polygon(
                [
                    face(x, z),
                    face(x + width, z),
                    face(x + width, z + h),
                    face(x, z + h),
                ],
                color,
            )

        panel(0, 0, 1, height, wall)
        # A stone footing ties the two walls to their plot.
        panel(0, 0, 1, 8, mix(wall, BLACK, 0.56))
        panel(0, 7, 1, 2, mix(wall, sky, 0.49))
        if front:
            panel(0.37, 0, 0.26, 9, mix(wall, BLACK, 0.85))
        joint = mix(wall, BLACK, 0.40)
        for floor in range(floors):
            z = height - 10 - floor * 18
            for row in range(2):
                line = z - row * 9
                panel(0, line, 1, 1, joint)
                for i in range(2):
                    panel(0.12 + 0.5 * i + 0.23 * row, line - 8, 0.025, 8, joint)
            for i in range(3):
                x = 0.09 + 0.30 * i
                pane = accent if (i + floor + front) % 4 == 1 else window
                if (floor + i * 2 + front) % 5 < 2:
                    pane = mix(wall, BLACK, 0.56)
                panel(x, z - 9, 0.20, 10, mix(wall, BLACK, 0.75))
                panel(x, z - 8, 0.185, 7, pane)
        panel(0, height - 6, 1, 4, mix(wall, BLACK, 0.42))
        panel(0, height - 2, 1, 2, mix(wall, sky, 0.6))
    for inset, color in (
        (0, sky),
        (0.06, mix(sky, right, 0.63)),
        (0.10, mix(sky, left, 0.18)),
    ):
        draw.polygon(
            [
                point(x, y, height)
                for x, y in (
                    (x0 + inset, y0 + inset),
                    (x1 - inset, y0 + inset),
                    (x1 - inset, y1 - inset),
                    (x0 + inset, y1 - inset),
                )
            ],
            color,
        )


def month_ticks(daily):
    """Mark month starts along the week axis. Omit very short partial months."""
    previous = -3
    for index, row in enumerate(daily):
        day = date.fromisoformat(row["date"])
        if index and day.day != 1:
            continue
        if not index and day.day > 4:
            continue
        week = max(index / 7, 0.82)
        if week - previous >= 2.5 and (len(daily) - index) >= 14:
            yield week, MONTHS[day.month - 1]
            previous = week


def legend(daily):
    """Lay out only observed color keys, with one shared key for neutral plots."""
    active = {row["language"] for row in daily if row["count"]}
    names = sorted(active.intersection(COLORS))
    if active.difference(COLORS):
        names.append(None)
    x, row = MARGIN, 0
    face = font(54 * SCALE, 520)
    for name in names:
        label = name or "Other"
        width = 86 + min(face.getlength(label) / SCALE, 408)
        if x + width > WIDTH - MARGIN:
            x, row = MARGIN, row + 1
        yield x, row, name, label
        x += width + 68


def key_cube(draw, x, y, name):
    """Sample the two wall colors and rooftop without adding a calendar plot."""
    wall, shade, roof, _, _ = pigments(name, "languages", 0.72)

    def face(color, *points):
        draw.polygon([((x + a) * SCALE, (y + b) * SCALE) for a, b in points], color)

    face(wall, (0, -18), (31, 0), (31, 36), (0, 18))
    face(shade, (31, 0), (62, -18), (62, 18), (31, 36))
    face(roof, (0, -18), (31, -36), (62, -18), (31, 0))


def render(activity, theme, *, variant="languages", linear=False):
    """Weeks progress down-right. Days in each week run down-left."""
    daily = activity["daily"]
    if not daily or len(daily) % 7:
        raise ValueError("Expected complete weeks")
    peak = max(row["count"] for row in daily)
    weeks = len(daily) // 7
    # Equal projected axes, both 30 degrees from horizontal.
    dx = (WIDTH - 2 * MARGIN) / (weeks + 7)
    dy = dx / sqrt(3)
    plots = [
        (*divmod(i, 7), rise(row["count"], peak, linear=linear), row)
        for i, row in enumerate(daily)
    ]
    top = MARGIN + max(height - (x + y) * dy for x, y, height, row in plots)
    h = ceil(top + (weeks + 7) * dy + 74)
    keys = list(legend(daily)) if variant == "languages" else []
    total_h = h + (110 * (keys[-1][1] + 1) + 30 if keys else 0)
    image = Image.new("RGB", (WIDTH * SCALE, total_h * SCALE), theme["paper"])
    draw = ImageDraw.Draw(image)

    def point(x, y, z=0):
        return round(SCALE * (MARGIN + (7 + x - y) * dx)), round(
            SCALE * (top + (x + y) * dy - z)
        )

    ground = DARK_TILE if theme == THEMES["dark"] else LIGHT_TILE
    # The calendar deck has an opaque front edge under the footprint.
    for start, end, color in (
        ((0, 7), (weeks, 7), theme["rule"]),
        ((weeks, 7), (weeks, 0), theme["secondary"]),
    ):
        draw.polygon(
            [point(*start), point(*end), point(*end, -15), point(*start, -15)], color
        )
    draw.polygon(
        [point(0, 0), point(weeks, 0), point(weeks, 7), point(0, 7)], theme["paper"]
    )
    for x, y, _, _ in plots:
        corners = [
            point(x + i, y + j)
            for i, j in ((0.04, 0.04), (0.96, 0.04), (0.96, 0.96), (0.04, 0.96))
        ]
        draw.polygon(corners, ground, outline=theme["rule"], width=2 * SCALE)
    # The sum of calendar coordinates is depth. Equal-depth plots cannot overlap.
    for x, y, height, row in sorted(plots, key=lambda p: p[0] + p[1]):
        if height:
            tower(
                draw,
                point,
                x,
                y,
                height,
                pigments(row["language"], variant, sqrt(row["count"] / peak)),
            )

    def text(x, y, label, size, weight, color, anchor="lm"):
        face = font(size * SCALE, weight)
        length = draw.textlength(label, font=face)
        if length > 408 * SCALE:
            face = font(int(size * SCALE * 408 * SCALE / length), weight)
        draw.text(
            (x * SCALE, y * SCALE), label, font=face, anchor=anchor, fill=theme[color]
        )

    # Leave short partial months to the full date range in the caption.
    for offset, month in month_ticks(daily):
        x, y = point(offset, 7)
        draw.line(
            (x, y + 22 * SCALE, x, y + 48 * SCALE), fill=theme["rule"], width=4 * SCALE
        )
        text(
            x / SCALE,
            y / SCALE + 92,
            month,
            62,
            520,
            "secondary",
            "mm",
        )
    for x, y, value, label, anchor in (
        (
            WIDTH - MARGIN,
            115,
            sum(day["count"] for day in daily),
            "contributions",
            "rm",
        ),
        (MARGIN, h - 210, sum(day["count"] > 0 for day in daily), "active days", "lm"),
        (MARGIN + 385, h - 210, peak, "daily peak", "lm"),
    ):
        text(x, y, f"{value:,}", 122, 660, "type", anchor)
        text(x, y + 103, label, 58, 470, "secondary", anchor)
    for x, row, language, label in keys:
        y = h + 54 + row * 110
        key_cube(draw, x, y, language)
        text(x + 86, y, label, 54, 520, "secondary")
    return image.resize(
        (OUTPUT, round(OUTPUT * total_h / WIDTH)), Image.Resampling.LANCZOS
    )
