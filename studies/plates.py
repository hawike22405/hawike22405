"""Prepare reviewed project exhibits. No downloads, no dependency in the refresh job."""

import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps

from scripts.design import ROOT, THEMES, font

OUT = ROOT / "assets/projects"
THEME = THEMES["dark"]


def strip(frames, labels, name):
    w, h = frames[0].size
    out = Image.new("RGB", ((w + 10) * len(frames) - 10, h + 97), THEME["paper"])
    d = ImageDraw.Draw(out)
    for i, (frame, label) in enumerate(zip(frames, labels, strict=True)):
        x = i * (w + 10)
        out.paste(frame, (x, 0))
        d.text(
            (x + 24, h + 46), label, font=font(51, 560), anchor="lm", fill=THEME["type"]
        )
    out.save(OUT / f"{name}.webp", quality=88, method=6)


def triptych(path):
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "b65bbc7ab9a9fb588c38581fe31a621cfadfdec4f2236fa28606302e2e582b78"
    ):
        raise ValueError("Expected the demo-remaster-b3f3ae8 release capture")
    with ZipFile(path) as archive:
        frames = [
            Image.open(io.BytesIO(archive.read(f"captures/{n}.png"))).convert("RGB")
            for n in ("input", "payload", "recovered")
        ]
        container = archive.read("captures/photo.lrz")
        if (
            frames[0].tobytes() != frames[2].tobytes()
            or frames[1].tobytes() != container[81:-32]
        ):
            raise ValueError("Capture does not match")
    strip(frames, ["Input", "Ciphertext", "Recovered"], "lorenz")


def timeline():
    # TestClient trace recorded in docs/evidence.md, fixed clock, one client.
    statuses = [200, 200, 200, 200, 200, 429, 200]
    out = Image.new("RGB", (1400, 264), THEME["paper"])
    d = ImageDraw.Draw(out)
    d.line((68, 127, 1332, 127), fill=THEME["rule"], width=3)
    for i, status in enumerate(statuses):
        x = 112 + i * 196
        ink = THEME["accent"] if status == 429 else THEME["type"]
        d.ellipse((x - 12, 115, x + 12, 139), fill=ink)
        d.text((x, 62), str(status), font=font(60, 630), fill=ink, anchor="mm")
        d.text(
            (x, 201),
            f"{i * 10} s",
            font=font(51, 480),
            fill=THEME["secondary"],
            anchor="mm",
        )
    for y in range(28, 238, 23):
        d.line((1190, y, 1190, y + 12), fill=THEME["secondary"], width=3)
    out.save(OUT / "redis.png", optimize=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("capture", type=Path)
    p.add_argument("panorama", type=Path)
    p.add_argument("ocr", type=Path)
    args = p.parse_args()
    triptych(args.capture)
    with Image.open(args.panorama) as panorama:
        if panorama.size != (1920, 1080):
            raise ValueError("Expected the full shader render")
        panorama.crop((0, 190, 1920, 890)).resize(
            (1536, 560), Image.Resampling.LANCZOS
        ).save(OUT / "panorama.webp", quality=91, method=6)
    samples = [
        ImageOps.contain(
            Image.open(args.ocr / f"{name}.png").convert("RGB"), (690, 207)
        )
        for name in ("scan", "mask")
    ]
    strip(samples, ["Synthetic scan", "OpenCV output"], "dockavach")
    timeline()


if __name__ == "__main__":
    main()
