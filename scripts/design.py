"""Shared print settings. The font subset lives in the repo for reproducible metrics."""

import tomllib
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
CONFIG = tomllib.loads((ROOT / "config/profile.toml").read_text())
IDENTITY = CONFIG["identity"]
THEMES = {name: CONFIG[name] for name in ("dark", "light")}
PROJECTS = [f"{IDENTITY['login']}/{name}" for name in CONFIG["metrics"]["projects"]]


def font(size, weight):
    face = ImageFont.truetype(ROOT / "assets/type/InterTight.ttf", size)
    face.set_variation_by_axes([weight])
    return face
