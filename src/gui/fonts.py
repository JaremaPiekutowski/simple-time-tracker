"""Font loading and configuration for the time tracker GUI."""

from __future__ import annotations

import ctypes
import shutil
import subprocess
import sys
from pathlib import Path

import customtkinter as ctk
from fontTools.ttLib import TTFont

# Platform-specific fallback fonts when custom fonts are unavailable
_FALLBACK_DESCRIPTION = {
    "win32": "Segoe UI",
    "darwin": "Helvetica Neue",
    "linux": "DejaVu Sans",
}
_FALLBACK_DIGITAL = {
    "win32": "Consolas",
    "darwin": "Menlo",
    "linux": "DejaVu Sans Mono",
}


def _get_fonts_dir() -> Path:
    """Path to assets/fonts. Handles PyInstaller frozen executable."""
    if getattr(sys, "frozen", False):
        meipass: str = getattr(sys, "_MEIPASS", "")
        if meipass:
            return Path(meipass) / "assets" / "fonts"
    return Path(__file__).parent.parent.parent / "assets" / "fonts"


# Font file names (paths resolved at runtime)
RAJDHANI_NAME = "Rajdhani-Regular.ttf"
DIGITAL7_NAME = "digital-7.ttf"
ORBITRON_NAME = "Orbitron-Variable.ttf"

# Light text colors for descriptions - stay readable even when widget is disabled
TEXT_COLOR_LIGHT = "#FFFFFF"
TEXT_COLOR_DISABLED_LIGHT = "#E0E0E0"

# Track which font paths we've already loaded (AddFontResourceEx per process)
_loaded_font_paths: set[str] = set()


def _get_family_from_ttf(path: Path) -> str | None:
    """Extract font family name from TTF file using fontTools."""
    try:
        font_family_id = 1
        with TTFont(path) as font:
            for record in font["name"].names:
                if record.nameID != font_family_id:
                    continue
                s = record.string
                name_str: str = s.decode("utf-16-be") if b"\x00" in s else s.decode("utf-8")
                if name_str:
                    return name_str
        return None
    except (OSError, KeyError, UnicodeDecodeError):
        return None


def _load_font_windows(path: Path) -> bool:
    """Load font file via AddFontResourceEx (Windows). Returns True if loaded."""
    if sys.platform != "win32":
        return False
    try:
        gdi32 = ctypes.windll.gdi32
        fr_private = 0x10
        path_str = str(path.resolve())
        count = gdi32.AddFontResourceExW(path_str, fr_private, 0)
        if count > 0:
            _loaded_font_paths.add(path_str)
            return True
        return False
    except OSError:
        return False


def _install_fonts_linux(fonts_dir: Path) -> None:
    """Copy fonts to ~/.local/share/fonts for Linux (fontconfig picks them up)."""
    if sys.platform != "linux":
        return
    dest = Path.home() / ".local" / "share" / "fonts" / "simple-time-tracker"
    if not fonts_dir.exists():
        return
    dest.mkdir(parents=True, exist_ok=True)
    copied = False
    for f in fonts_dir.glob("*.ttf"):
        target = dest / f.name
        if not target.exists() or target.stat().st_size != f.stat().st_size:
            try:
                shutil.copy2(f, target)
                copied = True
            except OSError:
                pass
    if copied:
        try:
            subprocess.run(
                ["fc-cache", "-r", "-f"],
                capture_output=True,
                timeout=10,
                check=False,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            pass


def _load_and_get_family(path: Path, _size: int = 14) -> str | None:
    """Get font family from TTF file. On Windows, load via AddFontResourceEx first."""
    if not path.exists():
        return None
    path_str = str(path.resolve())
    if path_str not in _loaded_font_paths:
        if sys.platform == "win32":
            _load_font_windows(path)
        elif sys.platform == "linux":
            _install_fonts_linux(path.parent)
    return _get_family_from_ttf(path)


def _fallback_description() -> str:
    """Platform-specific fallback for description font."""
    return _FALLBACK_DESCRIPTION.get(sys.platform, "Sans")


def _fallback_digital() -> str:
    """Platform-specific fallback for digital/timer font."""
    return _FALLBACK_DIGITAL.get(sys.platform, "monospace")


def get_ctk_description_font(size: int = 18) -> ctk.CTkFont:
    """Return CTkFont for descriptions (labels, buttons, combobox). Rajdhani, normal."""
    family = _load_and_get_family(_get_fonts_dir() / RAJDHANI_NAME, size)
    if family:
        return ctk.CTkFont(family=family, size=size, weight="normal")
    return ctk.CTkFont(family=_fallback_description(), size=size, weight="normal")


def get_ctk_digital_font(size: int = 42) -> ctk.CTkFont:
    """Return CTkFont for the timer. Digital 7 first, then Orbitron (fallback)."""
    fonts_dir = _get_fonts_dir()
    for path in (fonts_dir / DIGITAL7_NAME, fonts_dir / ORBITRON_NAME):
        family = _load_and_get_family(path, size)
        if family:
            return ctk.CTkFont(family=family, size=size, weight="bold")
    return ctk.CTkFont(family=_fallback_digital(), size=size, weight="bold")
