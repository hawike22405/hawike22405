"""Theme-specific inks derived from the reviewed brand swatches."""

import colorsys
import re
import tomllib
from functools import lru_cache

from PIL import ImageColor

from .design import ROOT

PALETTES = tomllib.loads((ROOT / "config/brands.toml").read_text())
COLORS = PALETTES["colors"]
MARKS = PALETTES.get("marks", {})
NEUTRAL = "#69768A"


def validate(names, colors=COLORS):
    missing = set(names) - colors.keys()
    if missing:
        raise ValueError(f"Missing palette for {sorted(missing)}")
    for name, palette in colors.items():
        if (
            not name.strip()
            or not isinstance(palette, list)
            or not palette
            or any(
                not isinstance(c, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", c)
                for c in palette
            )
        ):
            raise ValueError(f"Invalid palette for {name}")


def swatches(name):
    """New repository languages use slate until their identity is reviewed."""
    return tuple(COLORS.get(name, [NEUTRAL]))


@lru_cache(maxsize=1024)
def luminance(color):
    def linear(byte):
        s = byte / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, ImageColor.getrgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


@lru_cache(maxsize=512)
def accessible(color, paper, minimum=4.5):
    """Move only HSL lightness. Check the quantized sRGB value at every step."""
    if contrast(color, paper) >= minimum:
        return color
    hue, light, saturation = colorsys.rgb_to_hls(
        *(v / 255 for v in ImageColor.getrgb(color))
    )
    extreme = max(("#000000", "#FFFFFF"), key=lambda c: contrast(c, paper))
    if contrast(extreme, paper) < minimum:
        raise ValueError("Contrast target cannot be reached")
    if saturation == 0:
        return extreme
    # Every channel is monotonic along a fixed hue/saturation line.
    low, high = light, float(extreme == "#FFFFFF")
    best = extreme
    for _ in range(14):
        middle = (low + high) / 2
        rgb = colorsys.hls_to_rgb(hue, middle, saturation)
        candidate = "#" + "".join(f"{round(255 * c):02X}" for c in rgb)
        if contrast(candidate, paper) >= minimum:
            best = candidate
            high = middle
        else:
            low = middle
    return best


def inks(name, theme, minimum=4.5):
    return tuple(accessible(color, theme["paper"], minimum) for color in swatches(name))
