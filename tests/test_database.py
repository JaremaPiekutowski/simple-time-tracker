"""Tests for database module."""

# pylint: disable=unused-argument  # pytest fixtures inject temp_db

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

import pytest
from src.database import (
    get_all_tasks,
    get_task_names,
    get_tasks,
    init_db,
    insert_task,
)


@pytest.fixture
def temp_db(tmp_path: Path) -> Path:
    """Use a temporary database file for tests."""
    db_path = tmp_path / "test.db"
    with patch("src.database._get_db_path", return_value=db_path):
        init_db()
        yield db_path


def test_init_db_creates_table(temp_db: Path) -> None:
    """init_db creates the tasks table."""
    conn = sqlite3.connect(str(temp_db))
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'")
    assert cursor.fetchone() is not None
    conn.close()


def test_insert_task_returns_id(temp_db: Path) -> None:
    """insert_task returns the new task id."""
    started = datetime(2025, 2, 20, 10, 0, 0)
    stopped = datetime(2025, 2, 20, 10, 30, 0)
    task_id = insert_task("Test task", started, stopped)
    assert task_id == 1


def test_insert_task_computes_duration(temp_db: Path) -> None:
    """insert_task computes duration from started_at and stopped_at."""
    started = datetime(2025, 2, 20, 10, 0, 0)
    stopped = datetime(2025, 2, 20, 10, 5, 30)  # 5 min 30 sec = 330 sec
    insert_task("Task", started, stopped)
    tasks = get_all_tasks()
    assert len(tasks) == 1
    assert tasks[0].duration == 330


def test_get_task_names_returns_unique_names(temp_db: Path) -> None:
    """get_task_names returns unique task names ordered by most recent."""
    insert_task("Task A", datetime(2025, 2, 20, 9, 0), datetime(2025, 2, 20, 9, 30))
    insert_task("Task B", datetime(2025, 2, 20, 10, 0), datetime(2025, 2, 20, 10, 30))
    insert_task("Task A", datetime(2025, 2, 20, 11, 0), datetime(2025, 2, 20, 11, 30))
    names = get_task_names()
    assert "Task A" in names
    assert "Task B" in names
    assert names[0] == "Task A"  # Most recent use of Task A is after Task B


def test_get_tasks_with_date_filter(temp_db: Path) -> None:
    """get_tasks filters by date range."""
    insert_task(
        "Task 1",
        datetime(2025, 2, 18, 10, 0),
        datetime(2025, 2, 18, 10, 30),
    )
    insert_task(
        "Task 2",
        datetime(2025, 2, 20, 10, 0),
        datetime(2025, 2, 20, 10, 30),
    )
    insert_task(
        "Task 3",
        datetime(2025, 2, 22, 10, 0),
        datetime(2025, 2, 22, 10, 30),
    )
    tasks = get_tasks(date_from=date(2025, 2, 19), date_to=date(2025, 2, 21))
    assert len(tasks) == 1
    assert tasks[0].name == "Task 2"


def test_get_all_tasks_returns_all(temp_db: Path) -> None:
    """get_all_tasks returns all tasks."""
    insert_task("A", datetime(2025, 2, 20, 9, 0), datetime(2025, 2, 20, 9, 10))
    insert_task("B", datetime(2025, 2, 20, 10, 0), datetime(2025, 2, 20, 10, 10))
    tasks = get_all_tasks()
    assert len(tasks) == 2
