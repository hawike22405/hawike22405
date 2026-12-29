import unittest
from io import BytesIO
from unittest.mock import patch

import numpy as np
from PIL import Image

from scripts.artwork import avatar, matrix


class Artwork(unittest.TestCase):
    def test_deterministic_colored_dots(self):
        for primary in range(3):
            rgb = [35, 35, 35]
            rgb[primary] = 244
            sample = Image.new("RGB", (128, 128), tuple(rgb))
            for light in (True, False):
                a = np.asarray(matrix(sample, light=light, grid=16))
                self.assertEqual(a.shape, (96, 96, 3))
                self.assertEqual(a.mean(axis=(0, 1)).argmax(), primary)
                self.assertGreater(a.std(axis=(0, 1)).max(), 50)
                np.testing.assert_array_equal(
                    a, np.asarray(matrix(sample, light=light, grid=16))
                )

    def test_shadow_gaps(self):
        a = matrix(Image.new("RGB", (128, 128), "black"), grid=16)
        self.assertEqual(a.getcolors(), [(96 * 96, (9, 9, 11))])

    def test_placeholder_rejected(self):
        raw = BytesIO()
        Image.new("RGB", (24, 24)).save(raw, "PNG")
        raw.seek(0)
        with (
            patch("scripts.artwork.urlopen", return_value=raw),
            self.assertRaises(ValueError),
        ):
            avatar()
