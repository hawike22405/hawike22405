"""Generate into staging. Only publish a complete, validated set."""

import argparse
import json
import re
import shutil
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from . import artwork, directory, github, telemetry
from .count_loc import count_projects, methodology
from .design import CONFIG, PROJECTS, ROOT, THEMES

WEEKS = CONFIG["metrics"]["weeks"]
EXHIBITS = {
    "lorenz.webp": (1373, 397),
    "panorama.webp": (1568, 592),
    "dockavach.webp": (1390, 304),
    "redis.png": (1400, 264),
}


def load(root):
    return tuple(
        json.loads((root / f"data/{name}.json").read_text())
        for name in ("activity", "source")
    )


def check_data(activity, source):
    weeks = activity["weekly"]
    if (
        len(weeks) != WEEKS
        or any(type(x) is not int or x < 0 for x in weeks)
        or not sum(x > 0 for x in weeks)
        <= activity["active_days"]
        <= sum(min(x, 7) for x in weeks)
        or date.fromisoformat(activity["end"]) - date.fromisoformat(activity["start"])
        != timedelta(days=WEEKS * 7 - 1)
    ):
        raise ValueError("Invalid activity period")
    if set(source) != set(PROJECTS) or not set(source).issubset(
        activity["repositories"]
    ):
        raise ValueError("Missing project")
    fingerprint = methodology()
    for metrics in source.values():
        counts = metrics["languages"].values()
        if (
            not re.fullmatch("[a-f0-9]{40}", metrics["sha"])
            or metrics.get("methodology") != fingerprint
            or metrics["code"] != sum(counts)
            or not metrics["code"]
            or any(type(x) is not int or x < 0 for x in counts)
        ):
            raise ValueError("Incomplete source metrics")


def inspect(path, size=None):
    with Image.open(path) as image:
        image.load()
        if (
            image.format not in {"PNG", "WEBP"}
            or image.is_animated
            or image.mode != "RGB"
            or image.getexif()
            or (size and image.size != size)
            or max(hi - lo for lo, hi in image.getextrema()) < 32
        ):
            raise ValueError(f"Invalid image {path.name}")


def validate(root):
    activity, source = load(root)
    check_data(activity, source)
    directory.validate_config()
    text = (root / "README.md").read_text()
    if text != telemetry.readme(activity, source) or (
        root / "data/weeks.csv"
    ).read_text() != telemetry.table(activity):
        raise ValueError("Stale README or calendar")
    if text.count("<picture>") != 3 + len(EXHIBITS) + len(
        directory.CONTACTS
    ) or re.search(r'<(?:script|style|iframe)|!\[\]|<img(?![^>]*alt="[^"]+")', text):
        raise ValueError("Invalid markup")
    size = CONFIG["artwork"]["grid"] * CONFIG["artwork"]["pitch"]
    for mode, theme in THEMES.items():
        for filename, image in directory.images(theme):
            path = root / "assets/directory" / mode / filename
            inspect(path, image.size)
            with Image.open(path) as saved:
                if saved.tobytes() != image.tobytes():
                    raise ValueError(f"Stale directory image {path.name}")
        for filename, dimensions in EXHIBITS.items():
            project = f"assets/projects/{mode}/{filename}"
            if f'srcset="{project}"' not in text:
                raise ValueError(f"Missing exhibit {project}")
            inspect(ROOT / project, dimensions)
        inspect(root / f"assets/artwork/{mode}.webp", (size, size))
        inspect(root / f"assets/hero/{mode}.webp", (2160, 810))
        path = root / f"assets/telemetry/{mode}.png"
        expected = telemetry.timeline(activity, theme)
        inspect(path, expected.size)
        with Image.open(path) as chart:
            if chart.tobytes() != expected.tobytes():
                raise ValueError("Chart differs from calendar")
        if (
            f'srcset="assets/telemetry/{mode}.png"' not in text
            or f'srcset="assets/hero/{mode}.webp"' not in text
        ):
            raise ValueError("Missing theme")
    for link in re.findall(r'\]\(([^)#]+)|(?:src|href|srcset)="([^"#]+)', text):
        url = "".join(link)
        if (
            not url.startswith(("mailto:", "https://"))
            and not (root / url).is_file()
            and not (ROOT / url).is_file()
        ):
            raise ValueError(f"Missing {url}")


def build(*, live=False, dry_run=False, recount=False, root=ROOT):
    activity, source = load(root)
    with TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)
        if live:
            activity = github.snapshot()
            print("Verified calendar, public repositories and pull requests.")
            artwork.render(artwork.avatar(), stage)
            print("Rendered both covers and full-size dot fields.")
            source = count_projects(PROJECTS, {} if recount else source)
        else:
            for name in ("artwork", "hero"):
                for theme in THEMES:
                    src = Path("assets") / name / f"{theme}.webp"
                    (stage / src).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(root / src, stage / src)
        check_data(activity, source)
        (stage / "data").mkdir()
        for name, values in (("source", source), ("activity", activity)):
            (stage / f"data/{name}.json").write_text(
                json.dumps(values, indent=2, sort_keys=True) + "\n"
            )
        (stage / "data/weeks.csv").write_text(telemetry.table(activity))
        (stage / "assets/telemetry").mkdir()
        for mode, theme in THEMES.items():
            folder = stage / "assets/directory" / mode
            folder.mkdir(parents=True)
            for filename, image in directory.images(theme):
                image.save(folder / filename, lossless=True, method=6)
            telemetry.timeline(activity, theme).save(
                stage / f"assets/telemetry/{mode}.png", optimize=True
            )
        (stage / "README.md").write_text(telemetry.readme(activity, source))
        validate(stage)
        if dry_run:
            mode = "Live generation" if live else "Offline snapshot"
            print(f"{mode} validated without publishing.")
            return
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                target = root / path.relative_to(stage)
                if not target.exists() or target.read_bytes() != path.read_bytes():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    path.replace(target)
                    print(f"Updated {target.relative_to(root)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check", action="store_true", help="Validate tracked assets offline"
    )
    mode.add_argument(
        "--live", action="store_true", help="Refresh GitHub data and artwork"
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--recount",
        action="store_true",
        help="Ignore the commit cache during a live build",
    )
    args = parser.parse_args()
    if args.recount and not args.live:
        parser.error("--recount needs --live")
    if args.check:
        validate(ROOT)
        print("Profile checks passed.")
    else:
        build(live=args.live, dry_run=args.dry_run, recount=args.recount)
