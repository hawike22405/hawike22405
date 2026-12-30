import colorsys
import unittest

from PIL import Image, ImageColor

from scripts import brand, directory
from scripts.design import THEMES


def hue(color):
    return colorsys.rgb_to_hls(*(v / 255 for v in ImageColor.getrgb(color)))[0]


class Brand(unittest.TestCase):
    def test_missing_and_malformed_palettes(self):
        with self.assertRaisesRegex(ValueError, "Missing palette"):
            brand.validate({"Python"}, {})
        for bad in ([], None, "#3776AB", [123], ["#ABC"], ["#3776AB", "#FFFFFG"]):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Invalid"):
                brand.validate({"Python"}, {"Python": bad})

    def test_all_quantized_inks_meet_text_contrast(self):
        self.assertEqual(brand.contrast("#000000", "#FFFFFF"), 21)
        for mode, theme in THEMES.items():
            paper = theme["paper"]
            for name, palette in brand.COLORS.items():
                for base, ink in zip(palette, brand.inks(name, theme), strict=True):
                    with self.subTest(mode=mode, name=name, ink=ink):
                        self.assertGreaterEqual(brand.contrast(ink, paper), 4.5)
                        if brand.contrast(base, paper) >= 4.5:
                            self.assertEqual(ink, base)

    def test_color_correction_preserves_hue(self):
        for mode, name in (("light", "JavaScript"), ("light", "QML"), ("dark", "Lua")):
            with self.subTest(mode=mode, name=name):
                base = brand.swatches(name)[0]
                ink = brand.inks(name, THEMES[mode])[0]
                self.assertNotEqual(ink, base)
                self.assertAlmostEqual(hue(ink), hue(base), delta=1 / 360)

    def test_monochrome_handles_both_papers(self):
        for mode, ink in (("dark", "#FFFFFF"), ("light", "#000000")):
            for name in ("Next.js", "GitHub"):
                self.assertEqual(set(brand.inks(name, THEMES[mode])), {ink})

    def test_small_glyphs_retain_full_coverage_pixels(self):
        # Test solid interiors separately from antialiased boundaries.
        for mode, theme in THEMES.items():
            for name, mark in brand.MARKS.items():
                with self.subTest(mode=mode, name=name):
                    tile = Image.new("RGB", (36, 36), theme["paper"])
                    inks = brand.inks(name, theme)
                    directory.draw_mark(tile, mark, (18, 18), 36, inks)
                    expected = inks if name in {"Python", "Figma"} else inks[:1]
                    for ink in expected:
                        self.assertIn(ImageColor.getrgb(ink), tile.get_flattened_data())

    def test_instagram_interpolated_inks(self):
        # Only compare fully covered pixels of the camera silhouette.
        mask = Image.new("L", (68, 68))
        directory.symbol(mask, "instagram", (34, 34), 68, 255)
        for theme in THEMES.values():
            tile = directory.contact(theme, "Instagram", "instagram")
            mark = tile.crop((41, 41, 109, 109))
            pixels = zip(
                mark.get_flattened_data(), mask.get_flattened_data(), strict=True
            )
            ratios = [
                brand.contrast("#{:02X}{:02X}{:02X}".format(*rgb), theme["paper"])
                for rgb, coverage in pixels
                if coverage == 255
            ]
            self.assertGreaterEqual(min(ratios), 3)
