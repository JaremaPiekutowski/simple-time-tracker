"""Build executable with PyInstaller. Run from project root: uv run python packaging/build_exe.py."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    """Run PyInstaller to build the executable for current platform."""
    project_root = Path(__file__).parent.parent
    fonts_path = project_root / "assets" / "fonts"
    add_data = str(fonts_path) + os.pathsep + "assets/fonts" if fonts_path.exists() else None

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--name",
        "time-tracker",
        "--onefile",
        "--noconsole",
        "--paths",
        str(project_root),
        "--hidden-import",
        "customtkinter",
        "--hidden-import",
        "pandas",
        "--hidden-import",
        "openpyxl",
        "--hidden-import",
        "fonttools",
        "--collect-all",
        "customtkinter",
        str(project_root / "main.py"),
    ]
    if add_data:
        cmd.extend(["--add-data", add_data])

    subprocess.run(cmd, check=True, cwd=str(project_root))

    ext = ".exe" if sys.platform == "win32" else ""
    print(f"Build complete. Output: {project_root / 'dist' / ('time-tracker' + ext)}")


if __name__ == "__main__":
    main()
