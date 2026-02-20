"""Download fonts for the time tracker app. Run once: uv run python scripts/download_fonts.py."""

from __future__ import annotations

import urllib.request
from pathlib import Path
from urllib.error import URLError

FONTS_DIR = Path(__file__).parent.parent / "assets" / "fonts"

FONT_URLS = {
    "Rajdhani-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/rajdhani/Rajdhani-Regular.ttf",
    "Orbitron-Variable.ttf": "https://github.com/google/fonts/raw/main/ofl/orbitron/Orbitron%5Bwght%5D.ttf",
}
# digital-7.ttf: download from dafont.com and place in assets/fonts/


def download_fonts() -> None:
    """Download font files to assets/fonts/."""
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, url in FONT_URLS.items():
        path = FONTS_DIR / filename
        if path.exists():
            print(f"  {filename} already exists, skipping")
            continue
        print(f"  Downloading {filename}...")
        try:
            urllib.request.urlretrieve(url, path)
            print(f"  Saved to {path}")
        except (OSError, URLError) as e:
            print(f"  Error: {e}")


if __name__ == "__main__":
    print("Downloading fonts...")
    download_fonts()
    print("Done.")
