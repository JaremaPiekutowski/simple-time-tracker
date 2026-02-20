"""Tests for GUI components."""

from __future__ import annotations

import customtkinter as ctk
import pytest
from src.gui.widgets import DigitalTimer


@pytest.mark.gui
def test_digital_timer_formats() -> None:
    """DigitalTimer shows MM:SS under 1h, HH:MM:SS for 1h+."""
    pytest.importorskip("tkinter")
    app = ctk.CTk()
    app.withdraw()
    try:
        timer = DigitalTimer(app)
        timer.set_elapsed_seconds(125)  # 2 min 5 sec
        assert timer.cget("text") == "02:05"
        timer.set_elapsed_seconds(3665)  # 1h 1min 5sec
        assert timer.cget("text") == "01:01:05"
    finally:
        app.destroy()
