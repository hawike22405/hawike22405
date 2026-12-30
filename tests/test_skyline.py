import unittest
from datetime import date, timedelta
from itertools import pairwise
from math import sqrt
from unittest.mock import patch

from PIL import Image, ImageChops

from scripts import brand, skyline
from scripts.design import THEMES


def plots(start=date(2026, 7, 1)):
    return [
        {"date": str(start + timedelta(days=i)), "count": 0, "language": None}
        for i in range(26 * 7)
    ]


class Skyline(unittest.TestCase):
    def test_height_scale(self):
        self.assertEqual(skyline.rise(0, 0), 0)
        self.assertEqual(skyline.rise(1, 64), 30 + 318 / 8)
        self.assertEqual(skyline.rise(16, 64), 30 + 318 / 2)
        self.assertEqual(skyline.rise(16, 64, linear=True), 30 + 318 / 4)
        peak = 10**9
        rises = [skyline.rise(n, peak) for n in (0, 1, 27, peak - 1, peak)]
        self.assertEqual(sorted(set(rises)), rises)
        self.assertGreaterEqual(rises[1], 30)
        self.assertEqual(rises[-1], 348)

    def test_daily_grid_and_paint_order(self):
        days = plots()
        with patch("scripts.skyline.tower") as tower:
            skyline.render({"daily": days}, THEMES["light"])
            tower.assert_not_called()
            for index in (0, 6, 7, 181):
                days[index].update(count=index + 1, language="Python")
            skyline.render({"daily": days}, THEMES["light"])
        calls = [call.args for call in tower.call_args_list]
        self.assertEqual([c[2:4] for c in calls], [(0, 0), (1, 0), (0, 6), (25, 6)])
        for _, _, week, day, height, _ in calls:
            self.assertEqual(height, skyline.rise(week * 7 + day + 1, 182))
        point = calls[0][1]
        x, y = point(0, 0)
        dx, dy = point(1, 0)[0] - x, point(1, 0)[1] - y
        self.assertEqual(point(0, 1), (x - dx, y + dy))
        self.assertAlmostEqual(dy, dx / sqrt(3), delta=1)

    def test_deterministic_opaque_render(self):
        days = plots()
        days[0].update(count=10**9, language="Rust")
        days[80].update(count=1, language="Python")

        def draw(theme="dark"):
            im = skyline.render({"daily": days}, THEMES[theme])
            self.assertEqual(im.mode, "RGB")
            blank = Image.new("RGB", im.size, THEMES[theme]["paper"])
            x0, y0, x1, y1 = ImageChops.difference(im, blank).getbbox()
            self.assertGreater(min(x0, y0, im.width - x1, im.height - y1), 3)
            return im.tobytes()

        original = draw()
        self.assertTrue(original == draw())
        self.assertTrue(original != draw("light"))
        days[80]["language"] = "TypeScript"
        self.assertTrue(original != draw())
        days[80]["language"] = "Python"
        days[80]["count"] = 10**8
        self.assertTrue(original != draw())

    def test_month_ticks_across_rolling_boundaries(self):
        for i in range(366):
            days = plots(date(2027, 11, 1) + timedelta(days=i))
            ticks = list(skyline.month_ticks(days))
            self.assertGreaterEqual(len(ticks), 5)
            self.assertGreaterEqual(ticks[0][0], 0.82)
            self.assertLessEqual(ticks[-1][0], 24)
            for a, b in pairwise(ticks):
                self.assertGreaterEqual(b[0] - a[0], 2.5)

    def test_legend_tracks_active_languages_and_wraps(self):
        daily = plots()
        self.assertEqual(list(skyline.legend(daily)), [])
        for i, name in enumerate(["Python", "Python", "NewLanguage", None]):
            daily[i].update(language=name, count=1)
        self.assertEqual([key[3] for key in skyline.legend(daily)], ["Python", "Other"])
        for i, name in enumerate(brand.COLORS):
            daily[i].update(language=name, count=1)
        keys = list(skyline.legend(daily))
        self.assertGreater(keys[-1][1], 0)
        for x, _, _, label in keys:
            self.assertLessEqual(
                x + 86 + min(skyline.font(54, 520).getlength(label), 408),
                skyline.WIDTH - skyline.MARGIN + 1,
            )

    def test_gridlines_contrast_with_tile_and_paper(self):
        for mode, tile in (("dark", skyline.DARK_TILE), ("light", skyline.LIGHT_TILE)):
            theme = THEMES[mode]
            for background in (tile, theme["paper"]):
                self.assertGreaterEqual(brand.contrast(theme["rule"], background), 3)

    def test_wall_roof_and_window_contrast(self):
        for language in (
            "Rust",
            "Java",
            "JavaScript",
            "Python",
            "TypeScript",
            "QML",
            None,
        ):
            for amount in (0.0, 1.0):
                pigments = skyline.pigments(language, "languages", amount)
                self.assertTrue(all(len(rgb) == 3 for rgb in pigments))
                wall, shade, roof, pane, accent = [
                    "#{:02X}{:02X}{:02X}".format(*color) for color in pigments
                ]
                self.assertEqual(len({wall, shade, roof}), 3)
                self.assertGreater(brand.luminance(wall), brand.luminance(shade))
                self.assertGreaterEqual(brand.contrast(roof, skyline.DARK_TILE), 3)
                self.assertGreaterEqual(brand.contrast(wall, skyline.LIGHT_TILE), 3)
                for color in (pane, accent):
                    self.assertGreaterEqual(brand.contrast(color, wall), 3)
