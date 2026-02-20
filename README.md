# Simple Time Tracker (in development phase)

A simple desktop app for time tracking. Always-on-top widget with task field, Start/Stop button, and an 80s-style digital clock timer.

**Cross-platform**: Windows, Linux, and macOS.

![Screenshot](assets/images/screenshot.png)

## Requirements

- Python 3.12+
- uv (dependency management)

## Installation

```bash
uv sync
uv run python scripts/download_fonts.py  # downloads Rajdhani and Orbitron fonts
```

For the timer: use `digital-7.ttf` (download from [dafont.com](https://www.dafont.com/digital-7.font) and place in `assets/fonts/`). Without it, Orbitron is used.

## Running

```bash
uv run python main.py
```

or after installation:

```bash
uv run time-tracker
```

## Features

- **Time tracking**: type task name (or pick from autocomplete suggestions), click Start. Stop in two steps: Stop → Confirm Stop.
- **History**: browse saved tasks with date filter.
- **Export to Excel**: select date range and save to .xlsx file (one sheet per day).

## Cross-Platform Support


| Platform    | Database (frozen)                     | Fonts                                                                                     |
| ----------- | ------------------------------------- | ----------------------------------------------------------------------------------------- |
| **Windows** | `%APPDATA%\simple-time-tracker\`      | Loaded via AddFontResourceEx; fallback: Segoe UI, Consolas                                |
| **Linux**   | `~/.local/share/simple-time-tracker/` | Copied to `~/.local/share/fonts/simple-time-tracker/` on first run; fallback: DejaVu Sans |
| **macOS**   | `~/.local/share/simple-time-tracker/` | Uses system fonts; fallback: Helvetica Neue, Menlo                                        |


On Linux, custom fonts (Rajdhani, Orbitron) are installed to your user font directory when the app runs. If fonts still don't appear, run `fc-cache -r` to refresh the font cache.

## Building Executable

```bash
uv sync --group dev
uv run python packaging/build_exe.py
```

- **Windows**: produces `dist/time-tracker.exe`
- **Linux/macOS**: produces `dist/time-tracker` (no extension)

When running the built executable, the database is stored in the platform-specific location (see table above).

## Code Quality

- **Ruff**: linting and formatting
- **Pylint**: static analysis (broad exceptions, imports outside top-level, max line length 120)
- **Mypy**: strict mode
- **Pytest**: unit tests

To run checks locally (Windows):

```powershell
.\scripts\ci.ps1
```

Or (Linux/macOS):

```bash
./scripts/ci.sh
```

## Project Structure

```
├── src/
│   ├── database.py    # SQLite, Task model
│   ├── export.py      # export to .xlsx
│   ├── gui/
│   │   ├── app.py     # main window
│   │   ├── widgets.py # timer, autocomplete entry
│   │   ├── datepicker.py  # calendar popup
│   │   ├── fonts.py   # cross-platform font loading
│   │   └── dialogs.py # history, export
│   └── main.py        # entry point
├── tests/
├── packaging/
│   └── build_exe.py   # PyInstaller (Windows/Linux/macOS)
└── scripts/
    ├── ci.sh          # local CI (bash)
    └── ci.ps1         # local CI (PowerShell)
```

## To do

- database management (adding/deleting tasks)
- better UX
- Google Sheet integration
