# /// script
# requires-python = ">=3.13"
# dependencies = ["CairoSVG==2.9.1", "Pillow==13.0.0"]
# ///
"""Import coverage masks from reviewed local monochrome mark SVGs."""

import argparse
import io
from pathlib import Path
from xml.etree import ElementTree

import cairosvg
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "assets/marks"


def convert(source):
    svg = source.read_bytes()
    tags = {"svg", "g", "path", "defs", "clipPath", "rect"}
    for node in ElementTree.fromstring(svg).iter():
        if node.tag.removeprefix("{http://www.w3.org/2000/svg}") not in tags:
            raise ValueError(f"Expected a standalone path mark in {source}")
        if any(k.endswith("href") or k.startswith("on") for k in node.attrib):
            raise ValueError(f"Unexpected reference in {source}")
    data = cairosvg.svg2png(bytestring=svg, output_width=320, output_height=320)
    mask = Image.open(io.BytesIO(data)).getchannel("A")
    if not mask.getbbox() or mask.getextrema() != (0, 255):
        raise ValueError(f"Expected a transparent silhouette in {source}")
    mask.crop(mask.getbbox()).save(OUT / (source.stem + ".png"), optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("marks", type=Path, nargs="+")
    OUT.mkdir(exist_ok=True, parents=True)
    for path in parser.parse_args().marks:
        convert(path)
