"""Build the cover from sampled RGB dots. Never save a source pixel plane."""

import io
from urllib.request import urlopen

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageOps

from .design import CONFIG, IDENTITY, THEMES, font

ART = CONFIG["artwork"]


def avatar():
    url = f"https://avatars.githubusercontent.com/u/{IDENTITY['github_id']}?v=4"
    with urlopen(url, timeout=20) as response:
        raw = response.read(8 * 1024**2)
    with Image.open(io.BytesIO(raw)) as image:
        if min(image.size) < 96 or max(image.size) > 4096:
            raise ValueError("Unexpected avatar size")
        return ImageOps.exif_transpose(image).convert("RGB")


def matrix(source, *, light=False, grid=None, spread=ART["diffusion"]):
    """Sample every subdot, allowing 2 by 4 cell spacing without sharing ink."""
    n, pitch = grid or ART["grid"], ART["pitch"]
    im = ImageOps.fit(source, (n, n), method=Image.Resampling.LANCZOS)
    rgb = np.asarray(im, dtype=float) / 255
    weights = [0.2126, 0.7152, 0.0722]
    luma = rgb @ weights
    local = np.asarray(im.filter(ImageFilter.GaussianBlur(2.4))) @ weights / 255
    edge = np.clip(4 * abs(luma - local), 0, 1)
    y, x = np.indices(luma.shape)
    threshold = (np.array([[0, 4], [6, 2], [1, 5], [7, 3]])[y % 4, x % 2] + 0.5) / 8
    # In daylight use pigment on paper. Keep chroma in the original channel order.
    level = np.clip(luma + 0.52 * (luma - local), 0, 1)
    if light:
        level = 1 - level
        ink = 1 - (1 - rgb) ** 0.73 * 1.12
    else:
        ink = rgb**0.69 * 1.18
    visible = (level**0.60 * 3.35 + edge * 0.8 > threshold) & (level > 0.030)
    # A fourth-power aperture gives the emitters softly squared shoulders.
    radius = visible * (1.35 + 0.86 * level**0.36) * (pitch / 6)
    axis = np.arange(pitch) - (pitch - 1) / 2
    dx = axis[None, None, None, :] + 0.11 * (x % 2 * 2 - 1)[:, :, None, None]
    dy = axis[None, None, :, None] + 0.07 * (y % 4 - 1.5)[:, :, None, None]
    distance = (dx**4 + dy**4) ** 0.25
    coverage = np.clip(radius[:, :, None, None] - distance + 0.5, 0, 1)
    paper = np.asarray(ImageColor.getrgb(THEMES["light" if light else "dark"]["paper"]))
    # Only active subdots contribute to the diffusion field. An unlit region
    # stays blank even if its source samples have nonzero channel values.
    amount = (1 - ink if light else ink).clip(0, 1)
    emission = amount * visible[..., None] * (0.45 + 0.55 * level[..., None])
    mask = Image.fromarray((emission * 255).astype("uint8"))
    blur = Image.blend(
        mask.filter(ImageFilter.GaussianBlur(0.85)),
        mask.filter(ImageFilter.GaussianBlur(2.25)),
        0.26,
    )
    haze = (
        np.asarray(
            blur.resize((n * pitch, n * pitch), Image.Resampling.BICUBIC),
            dtype=np.float32,
        )
        / 255
    )
    cores = amount[:, :, None, None, :] * coverage[..., None]
    cores = cores.transpose(0, 2, 1, 3, 4).reshape(n * pitch, n * pitch, 3)
    field = np.clip(cores + spread * haze * (1 - cores), 0, 1)
    rgb_out = paper + ((0 if light else 255) - paper) * field
    return Image.fromarray(rgb_out.astype("uint8"))


def signature(draw, x, y, accent):
    """A six-by-six H with a double crossbar to match the dot field."""
    for row, cols in enumerate(
        ((0, 1, 4, 5), (0, 1, 4, 5), range(6), range(6), (0, 1, 4, 5), (0, 1, 4, 5))
    ):
        for col in cols:
            u, v = x + 21 * col, y + 21 * row
            draw.rounded_rectangle((u, v, u + 16, v + 16), radius=4, fill=accent)


def cover(art, theme):
    plate = Image.new("RGB", (2160, 810), theme["paper"])
    plate.paste(art.resize((810, 810), Image.Resampling.LANCZOS), (1350, 0))
    d = ImageDraw.Draw(plate)
    signature(d, 94, 156, theme["accent"])
    d.text(
        (264, 217),
        " ".join(IDENTITY["mark"]),
        font=font(88, 680),
        anchor="lm",
        fill=theme["type"],
    )
    d.text(
        (77, 473),
        IDENTITY["name"],
        font=font(269, 675),
        anchor="lm",
        fill=theme["type"],
    )
    return plate


def render(source, root):
    for name, theme in THEMES.items():
        art = matrix(source, light=name == "light")
        for directory, result in [
            ("artwork", art),
            (
                "hero",
                cover(
                    matrix(source, light=name == "light", grid=ART["cover_grid"]), theme
                ),
            ),
        ]:
            dest = root / "assets" / directory / f"{name}.webp"
            dest.parent.mkdir(parents=True, exist_ok=True)
            quality = ART["cover_quality"] if directory == "hero" else ART["quality"]
            result.save(dest, quality=quality, method=6)
