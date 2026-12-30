"""Render matched 800 px editorial studies from the checked contribution calendar."""

import json

from PIL import Image

from scripts.design import ROOT, THEMES
from scripts.skyline import render
from scripts.telemetry import counts


def main():
    activity = json.loads((ROOT / "data/activity.json").read_text())
    counts(activity)
    for variant in ("crimson", "green", "languages"):
        panels = []
        for theme in THEMES.values():
            image = render(
                activity, theme, variant=variant, linear=variant == "crimson"
            )
            image.thumbnail((800, 800), Image.Resampling.LANCZOS)
            panels.append(image)
        w, h = panels[0].size
        sheet = Image.new("RGB", (w, h * len(panels)))
        for i, panel in enumerate(panels):
            sheet.paste(panel, (0, i * h))
        sheet.save(ROOT / f"docs/review/city-{variant}.webp", quality=89, method=6)


if __name__ == "__main__":
    main()
