"""Tests for export module."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from src.database import Task
from src.export import export_to_excel


def test_export_to_excel_creates_file(tmp_path: Path) -> None:
    """export_to_excel creates an xlsx file."""
    tasks = [
        Task(
            id=1,
            name="Task A",
            started_at=datetime(2025, 2, 20, 10, 0),
            stopped_at=datetime(2025, 2, 20, 10, 30),
            duration=1800,
        ),
    ]
    filepath = tmp_path / "export.xlsx"
    export_to_excel(tasks, filepath)
    assert filepath.exists()


def test_export_to_excel_one_sheet_per_day(tmp_path: Path) -> None:
    """export_to_excel creates one sheet per day."""
    tasks = [
        Task(1, "A", datetime(2025, 2, 20, 9, 0), datetime(2025, 2, 20, 9, 30), 1800),
        Task(1, "B", datetime(2025, 2, 20, 10, 0), datetime(2025, 2, 20, 10, 15), 900),
        Task(1, "C", datetime(2025, 2, 21, 9, 0), datetime(2025, 2, 21, 9, 45), 2700),
    ]
    filepath = tmp_path / "export.xlsx"
    export_to_excel(tasks, filepath)
    xl = pd.ExcelFile(filepath)
    assert "20.02.2025" in xl.sheet_names
    assert "21.02.2025" in xl.sheet_names


def test_export_to_excel_columns_format(tmp_path: Path) -> None:
    """export_to_excel has correct columns and formats."""
    tasks = [
        Task(
            id=1,
            name="Test",
            started_at=datetime(2025, 2, 20, 10, 30),
            stopped_at=datetime(2025, 2, 20, 11, 0),
            duration=1800,
        ),
    ]
    filepath = tmp_path / "export.xlsx"
    export_to_excel(tasks, filepath)
    df = pd.read_excel(filepath, sheet_name="20.02.2025")
    assert list(df.columns) == ["Task", "Start", "End", "Time (min)"]
    assert df["Task"].iloc[0] == "Test"
    assert df["Start"].iloc[0] == "10:30"
    assert df["End"].iloc[0] == "11:00"
    assert df["Time (min)"].iloc[0] == 30.0


def test_export_to_excel_empty_tasks_does_nothing(tmp_path: Path) -> None:
    """export_to_excel with empty list does not create file."""
    filepath = tmp_path / "export.xlsx"
    export_to_excel([], filepath)
    assert not filepath.exists()
