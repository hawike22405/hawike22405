import re
import unittest

from PIL import Image, ImageColor

from scripts import build, telemetry
from scripts.design import ROOT, THEMES
from studies.plates import timeline


def luminance(color):
    def linear(channel):
        x = channel / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, ImageColor.getrgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


class Themes(unittest.TestCase):
    def test_calendar_baseline_and_text_contrast(self):
        activity, _ = build.load(ROOT)
        for mode, theme in THEMES.items():
            chart = telemetry.timeline(activity, theme)
            paper = chart.getpixel((0, 0))
            rule = chart.getpixel((65, chart.height - 49))
            self.assertEqual(paper, ImageColor.getrgb(theme["paper"]))
            self.assertEqual(rule, ImageColor.getrgb(theme["rule"]))
            for name in ("rule", "type", "accent", "secondary", "invertocat"):
                with self.subTest(mode=mode, ink=name):
                    low, high = sorted(
                        (luminance(theme["paper"]), luminance(theme[name]))
                    )
                    self.assertGreaterEqual(
                        (high + 0.05) / (low + 0.05), 3 if name == "rule" else 4.5
                    )

    def test_project_framing(self):
        for mode, theme in THEMES.items():
            for file, size in build.EXHIBITS.items():
                with (
                    self.subTest(theme=mode, name=file),
                    Image.open(ROOT / "assets/projects" / mode / file) as image,
                ):
                    self.assertEqual(image.size, size)
                    if file == "redis.png":
                        self.assertEqual(image.tobytes(), timeline(theme).tobytes())
                    else:
                        # Sample empty mat or caption paper, allowing for WebP compression.
                        pixel = image.getpixel((9, image.height - 10))
                        expected = ImageColor.getrgb(theme["paper"])
                        self.assertLess(
                            max(
                                abs(x - y) for x, y in zip(pixel, expected, strict=True)
                            ),
                            12,
                        )

    def test_light_fallback_without_media_queries(self):
        html = (ROOT / "README.md").read_text()
        images = re.findall(r'<img [^>]*src="([^"]+)"', html)
        self.assertEqual(len(images), html.count("<picture>"))
        for src in images:
            self.assertIn("light", src)
            self.assertTrue((ROOT / src).is_file())

    def test_portrait_has_a_separate_text_link(self):
        header = (ROOT / "README.md").read_text().split("## Selected work")[0]
        self.assertNotIn("<a ", header)
        self.assertIn("dot-matrix rendering", header)
        self.assertIn("[How I made the dot portrait](docs/artwork.md)", header)
