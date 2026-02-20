"""SQLite database module for task storage."""

from __future__ import annotations

import os
import sqlite3
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


@dataclass
class Task:
    """Represents a tracked task."""

    id: int
    name: str
    started_at: datetime
    stopped_at: datetime
    duration: int


def _get_db_path() -> Path:
    """Return path to SQLite database file.
    When running as PyInstaller .exe, use APPDATA on Windows.
    """
    if getattr(sys, "frozen", False):
        if sys.platform == "win32":
            base = Path(os.environ.get("APPDATA", ".")) / "simple-time-tracker"
        else:
            base = Path.home() / ".local" / "share" / "simple-time-tracker"
        base.mkdir(parents=True, exist_ok=True)
        return base / "db.sqlite3"
    return Path(__file__).parent.parent / "db.sqlite3"


def _get_connection() -> sqlite3.Connection:
    """Create and return a database connection."""
    path = _get_db_path()
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the tasks table if it does not exist."""
    conn = _get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                started_at TEXT NOT NULL,
                stopped_at TEXT NOT NULL,
                duration INTEGER NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def insert_task(
    name: str,
    started_at: datetime,
    stopped_at: datetime,
) -> int:
    """Insert a task and return its id. Duration is computed automatically."""
    duration = int((stopped_at - started_at).total_seconds())
    conn = _get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO tasks (name, started_at, stopped_at, duration)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                started_at.isoformat(),
                stopped_at.isoformat(),
                duration,
            ),
        )
        conn.commit()
        return int(cursor.lastrowid or 0)
    finally:
        conn.close()


def get_task_names() -> list[str]:
    """Return unique task names for combobox history, most recent first."""
    conn = _get_connection()
    try:
        rows = conn.execute(
            """
            SELECT name FROM tasks
            GROUP BY name
            ORDER BY MAX(started_at) DESC
            """
        ).fetchall()
        return [str(row["name"]) for row in rows]
    finally:
        conn.close()


def get_tasks(
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[Task]:
    """Return tasks filtered by date range. None means no filter on that side."""
    conn = _get_connection()
    try:
        query = "SELECT id, name, started_at, stopped_at, duration FROM tasks WHERE 1=1"
        params: list[str] = []
        if date_from is not None:
            query += " AND DATE(started_at) >= ?"
            params.append(date_from.isoformat())
        if date_to is not None:
            query += " AND DATE(started_at) <= ?"
            params.append(date_to.isoformat())
        query += " ORDER BY started_at ASC"
        rows = conn.execute(query, params).fetchall()
        return [_row_to_task(row) for row in rows]
    finally:
        conn.close()


def get_all_tasks() -> list[Task]:
    """Return all tasks, no date filter."""
    return get_tasks(date_from=None, date_to=None)


def _row_to_task(row: sqlite3.Row) -> Task:
    """Convert a database row to a Task dataclass."""
    started = datetime.fromisoformat(str(row["started_at"]))
    stopped = datetime.fromisoformat(str(row["stopped_at"]))
    return Task(
        id=int(row["id"]),
        name=str(row["name"]),
        started_at=started,
        stopped_at=stopped,
        duration=int(row["duration"]),
    )
