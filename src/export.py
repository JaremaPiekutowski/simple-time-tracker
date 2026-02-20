"""Export tasks to Excel (.xlsx) using pandas and openpyxl."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from src.database import Task


def export_to_excel(tasks: list[Task], filepath: Path) -> None:
    """Export tasks to Excel file. One sheet per day, grouped by started_at date."""
    if not tasks:
        return
    df = _tasks_to_dataframe(tasks)
    grouped = df.groupby(df["started_at"].dt.date, sort=False)
    with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
        for day, group in grouped:
            sheet_name = _format_sheet_name(day)
            sorted_group = group.sort_values("started_at")
            export_df = _format_export_dataframe(sorted_group)
            export_df.to_excel(writer, sheet_name=sheet_name, index=False)


def _tasks_to_dataframe(tasks: list[Task]) -> pd.DataFrame:
    """Convert tasks to a DataFrame with started_at, stopped_at, name, duration."""
    rows = [
        {
            "name": t.name,
            "started_at": t.started_at,
            "stopped_at": t.stopped_at,
            "duration": t.duration,
        }
        for t in tasks
    ]
    return pd.DataFrame(rows)


def _format_sheet_name(day: date) -> str:
    """Format date as DD.MM.YYYY for sheet name."""
    return day.strftime("%d.%m.%Y")


def _format_export_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Format DataFrame for export: columns Task, Start, End, Time (min)."""
    result = pd.DataFrame()
    result["Task"] = df["name"]
    result["Start"] = df["started_at"].dt.strftime("%H:%M")
    result["End"] = df["stopped_at"].dt.strftime("%H:%M")
    result["Time (min)"] = (df["duration"] / 60).round(1)
    return result
