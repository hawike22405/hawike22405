import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from PIL import ImageColor

from scripts import brand, directory
from scripts.design import ROOT, THEMES


class Directory(unittest.TestCase):
    def test_inventory(self):
        directory.validate_config()
        native = (
            directory.inventory("projects") + "\n" + directory.inventory("exploration")
        )
        # Historical labels and additions from the reviewed project trees.
        required = (
            "C|C++|Rust|Python|Java|JavaScript|TypeScript|Bash and shell scripting|PowerShell|QML|GLSL|VHDL simulation|"
            "HTML5|CSS3|React|Next.js|Node.js|Tailwind CSS|npm|FastAPI|Flask|Redis|MongoDB|MySQL|PostgreSQL|"
            "Linux|Arch Linux|CachyOS|Linux Mint|Kali Linux|Ryoku Linux|Omarchy|Hyprland|Quickshell|KDE Plasma|"
            "GNOME|Wayland|systemd|Windows|macOS|VS Code|Windows Terminal|Zsh|TTY|Git|GitHub|GitHub Actions|"
            "Docker|Vercel|Railway|CUDA experiments|BLAKE3|LaTeX|OpenCV|PaddleOCR|Cisco Packet Tracer|SIM8085|"
            "Adobe Photoshop|Blender|Figma|Canva"
        )
        entries = [
            name
            for row in native.splitlines()
            for name in row.split(" · ")[1].split(", ")
        ]
        self.assertFalse(set(required.split("|")) - set(entries))
        self.assertEqual(len(entries), len(set(entries)))
        for group in ("projects", "exploration"):
            self.assertIn(directory.inventory(group), (ROOT / "README.md").read_text())

    def test_original_destinations(self):
        # Recovered from README.md and generate_card.py at 9a91c77.
        expected = {
            "Email": "mailto:gamesrfun22405@gmail.com",
            "LinkedIn": "https://www.linkedin.com/in/sayan-pal-446b9a238/",
            "GitHub": "https://github.com/hawike22405",
            "Instagram": "https://www.instagram.com/hawike22405/",
            "X (Twitter)": "https://x.com/Sayanpal22405",
            "Reddit": "https://www.reddit.com/user/Tipsy_spirit_5002/",
        }
        for name, url in expected.items():
            self.assertEqual(directory.CONTACTS[name]["url"], url)
        markup, addresses = directory.links().split("<details>")
        self.assertEqual(markup.count("<a "), len(directory.CONTACTS))
        for name, item in directory.CONTACTS.items():
            url = item["url"]
            with self.subTest(name=name):
                self.assertIn(
                    f'<a href="{url}">'
                    + directory.picture(item["mark"], name, 33)
                    + "</a>",
                    markup,
                )
                self.assertIn(f"[{name}]({url})", addresses)
                self.assertIn(urlsplit(url).path.rstrip("/").split("/")[-1], addresses)

    def test_bad_destinations(self):
        for url in (
            "javascript:alert(1)",
            "mailto:invalid",
            "http://x.com/a",
            "https://github.com/",
            "https://user@host/path",
        ):
            with (
                self.subTest(url=url),
                patch.dict(directory.CONTACTS["GitHub"], url=url),
                self.assertRaises(ValueError),
            ):
                directory.validate_config()

    def test_mark_inks(self):
        for theme in THEMES.values():
            for title, item in directory.CONTACTS.items():
                name = item["mark"]
                ink = brand.inks(title, theme)[0]
                image = directory.contact(theme, title, name)
                mark = image.crop((36, 38, 115, 112))
                pixels = mark.get_flattened_data()
                self.assertTrue(
                    any(c != ImageColor.getrgb(theme["paper"]) for c in pixels)
                )
                if name != "instagram":
                    self.assertIn(ImageColor.getrgb(ink), pixels)
                self.assertIn(
                    ImageColor.getrgb(ink),
                    image.crop((140, 0, 520, 135)).get_flattened_data(),
                )

    def test_labels_fit_and_themes_differ(self):
        dark, light = [dict(directory.images(theme)) for theme in THEMES.values()]
        self.assertEqual(dark.keys(), light.keys())
        self.assertEqual(len(dark), len(directory.CONTACTS) + 5)
        for key in dark:
            self.assertEqual(dark[key].size, light[key].size)
            self.assertNotEqual(dark[key].tobytes(), light[key].tobytes())
        with self.assertRaisesRegex(ValueError, "too long"):
            directory.contact(THEMES["dark"], "More text than can fit", "envelope")
