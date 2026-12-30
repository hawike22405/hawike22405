"""Prepare reviewed project exhibits. No downloads, no dependency in the refresh job."""

import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps

from scripts.design import ROOT, THEMES, font

OUT = ROOT / "assets/projects"


def strip(frames, labels, theme):
    w, h = frames[0].size
    out = Image.new("RGB", ((w + 10) * len(frames) - 10, h + 97), theme["paper"])
    d = ImageDraw.Draw(out)
    for i, (frame, label) in enumerate(zip(frames, labels, strict=True)):
        x = i * (w + 10)
        out.paste(frame, (x, 0))
        d.text(
            (x + 24, h + 46), label, font=font(51, 560), anchor="lm", fill=theme["type"]
        )
    return out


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
    return frames


def timeline(theme):
    # TestClient trace recorded in docs/evidence.md, fixed clock, one client.
    statuses = [200, 200, 200, 200, 200, 429, 200]
    out = Image.new("RGB", (1400, 264), theme["paper"])
    d = ImageDraw.Draw(out)
    d.line((68, 127, 1332, 127), fill=theme["rule"], width=3)
    for i, status in enumerate(statuses):
        x = 112 + i * 196
        ink = theme["accent"] if status == 429 else theme["type"]
        d.ellipse((x - 12, 115, x + 12, 139), fill=ink)
        d.text((x, 62), str(status), font=font(60, 630), fill=ink, anchor="mm")
        d.text(
            (x, 201),
            f"{i * 10} s",
            font=font(51, 480),
            fill=theme["secondary"],
            anchor="mm",
        )
    for y in range(28, 238, 23):
        d.line((1190, y, 1190, y + 12), fill=theme["secondary"], width=3)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("capture", type=Path)
    p.add_argument("panorama", type=Path)
    p.add_argument("ocr", type=Path)
    args = p.parse_args()
    frames = triptych(args.capture)
    with Image.open(args.panorama) as panorama:
        if panorama.size != (1920, 1080) or panorama.mode != "RGB":
            raise ValueError("Expected the full shader render")
        projection = panorama.crop((0, 190, 1920, 890)).resize(
            (1536, 560), Image.Resampling.LANCZOS
        )
    samples = []
    for name in ("scan", "mask"):
        with Image.open(args.ocr / f"{name}.png") as sample:
            if sample.size != (1200, 360):
                raise ValueError("Expected the synthetic DocKavach test pair")
            samples.append(ImageOps.contain(sample.convert("RGB"), (690, 207)))
    for mode, theme in THEMES.items():
        destination = OUT / mode
        destination.mkdir(parents=True, exist_ok=True)
        strip(frames, ["Input", "Ciphertext", "Recovered"], theme).save(
            destination / "lorenz.webp", quality=88, method=6
        )
        # Keep the shader's own black backdrop in both editions.
        mat = ImageOps.expand(projection, border=14, fill=theme["paper"])
        ImageOps.expand(mat, border=2, fill=theme["rule"]).save(
            destination / "panorama.webp", quality=91, method=6
        )
        strip(samples, ["Synthetic scan", "OpenCV output"], theme).save(
            destination / "dockavach.webp", quality=88, method=6
        )
        timeline(theme).save(destination / "redis.png", optimize=True)


if __name__ == "__main__":
    main()
