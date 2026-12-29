# /// script
# requires-python = "==3.11.*"
# dependencies = ["numpy==1.26.4", "opencv-contrib-python==4.6.0.66", "pillow==10.4.0"]
# ///
"""Use the DocKavach v2 OpenCV preprocessing function on synthetic text only."""

import hashlib
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Run from the checked-out, reviewed DocKavach_v2 project root.
source = Path("services/ocr_service.py")
if (
    hashlib.sha256(source.read_bytes()).hexdigest()
    != "ef0d7cc12bcd031e7d02ef0d1fca376bac3166835b23ebd084496feae85b1e8b"
):
    raise ValueError(
        "Expected DocKavach v2 commit 91513b84981175e70f1318fb0e7590f8c2ae7d49"
    )
sys.path.insert(0, str(Path.cwd()))
with patch.dict("sys.modules", {"services.paddle_ocr": Mock()}):
    from services.ocr_service import _preprocess_for_ocr

w, h = 1200, 360
font_file = "/usr/share/fonts/liberation/LiberationMono-Regular.ttf"
text = Image.new("L", (w, h), 0)
draw = ImageDraw.Draw(text)
for y, label in [(106, "HAWIKE<<TEST"), (254, "OCR<01<<O1I0")]:
    draw.text(
        (w // 2, y),
        label,
        font=ImageFont.truetype(font_file, 144),
        fill=255,
        anchor="mm",
    )
mask = np.array(text.filter(ImageFilter.GaussianBlur(2.25)), dtype=float) / 255
yy, xx = np.indices(mask.shape)
light = 165 + (xx + 0.5 * yy) * 0.040
grain = np.random.default_rng(22405).normal(0, 4, mask.shape)
paper = light * (1 - 0.70 * mask) + grain
tint = np.stack([paper * 1.04, paper, paper * 0.90], axis=-1)
scan = Image.fromarray(tint.clip(0, 255).astype("uint8"))
scan.save("scan.png")
_preprocess_for_ocr(scan).save("mask.png")
