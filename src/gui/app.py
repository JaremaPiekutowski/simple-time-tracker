"""Main application window and logic for time tracker."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from tkinter import Event, messagebox

import customtkinter as ctk

from src.database import get_task_names, init_db, insert_task
from src.gui.dialogs import ExportDialog, HistoryDialog
from src.gui.fonts import TEXT_COLOR_LIGHT, get_ctk_description_font
from src.gui.widgets import DigitalTimer, StartButton, StopButton, TaskAutocompleteEntry


class AppState(Enum):
    """Application state."""

    IDLE = "idle"
    RUNNING = "running"


class TimeTrackerApp(ctk.CTk):
    """Main time tracker window - always on top, compact."""

    def __init__(self) -> None:
        super().__init__()
        init_db()
        self._state = AppState.IDLE
        self._started_at: datetime | None = None
        self._tick_after_id: str | None = None
        self._confirmed_task: str = ""
        self._setup_window()
        self._build_ui()
        self._refresh_task_names()
        self._update_ui_for_state()

    def _setup_window(self) -> None:
        """Configure window properties."""
        ctk.set_appearance_mode("dark")
        self.title("Time Tracker")
        self.geometry("380x280")
        self.resizable(True, True)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.bind("<Configure>", self._on_configure)
        self.bind_all("<Button-1>", self._on_global_click)

    def _on_configure(self, event: Event) -> None:
        if event.widget == self:
            self._task_input.hide_dropdown()

    def _on_global_click(self, _event: object) -> None:
        """Hide dropdown on any click; defer so dropdown item can process first."""
        self.after(10, self._task_input.hide_dropdown)

    def _build_ui(self) -> None:
        """Build the main UI layout."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Task input with autocomplete and confirm button
        self._task_input = TaskAutocompleteEntry(
            self,
            get_suggestions=self._get_task_suggestions,
            on_change=self._on_task_change,
            on_confirm=self._on_task_confirm,
            width=340,
        )
        self._task_input.grid(row=0, column=0, padx=20, pady=(20, 6), sticky="ew")

        # Task label: "Selected task: X" or "Working on: X"
        self._task_label = ctk.CTkLabel(
            self,
            text="",
            font=get_ctk_description_font(14),
            text_color=TEXT_COLOR_LIGHT,
        )
        self._task_label.grid(row=1, column=0, padx=20, pady=(0, 4))

        # Start button
        self._start_btn = StartButton(self, command=self._on_start, width=140)
        self._start_btn.grid(row=2, column=0, padx=20, pady=10)

        # Timer (hidden initially)
        self._timer = DigitalTimer(self, width=240, height=60)
        self._timer.grid(row=3, column=0, padx=20, pady=10)
        self._timer.grid_remove()

        # Stop button (hidden initially)
        self._stop_btn = StopButton(self, command=self._on_stop, width=140)
        self._stop_btn.grid(row=4, column=0, padx=20, pady=(0, 20))
        self._stop_btn.grid_remove()

        # History and Export buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=5, column=0, padx=20, pady=(0, 20))
        self._history_btn = ctk.CTkButton(
            btn_frame,
            text="History",
            command=self._open_history,
            width=100,
            font=get_ctk_description_font(18),
            text_color=TEXT_COLOR_LIGHT,
        )
        self._history_btn.pack(side="left", padx=(0, 10))
        self._export_btn = ctk.CTkButton(
            btn_frame,
            text="Export",
            command=self._open_export,
            width=100,
            font=get_ctk_description_font(18),
            text_color=TEXT_COLOR_LIGHT,
        )
        self._export_btn.pack(side="left")

    def _get_task_suggestions(self) -> list[str]:
        """Return task names for autocomplete (most recent first)."""
        return get_task_names()

    def _refresh_task_names(self) -> None:
        """Reload task names - autocomplete will fetch fresh list on next keystroke."""
        self._task_input.refresh_suggestions()

    def _on_task_change(self, _value: str) -> None:
        """Called when task is selected from dropdown."""

    def _on_task_confirm(self) -> None:
        """Called when user confirms task (button or Enter)."""
        self._confirmed_task = self._task_input.get_value()
        self._update_task_label()
        self._update_start_button_state()

    def _update_task_label(self) -> None:
        """Update task label: Selected task / Working on."""
        if self._state == AppState.RUNNING and self._confirmed_task:
            self._task_label.configure(text=f"Working on: {self._confirmed_task}")
        elif self._confirmed_task:
            self._task_label.configure(text=f"Selected task: {self._confirmed_task}")
        else:
            self._task_label.configure(text="")

    def _update_start_button_state(self) -> None:
        """Enable/disable Start based on whether task is confirmed."""
        if self._state != AppState.IDLE:
            return
        self._start_btn.configure(state="normal" if self._confirmed_task else "disabled")

    def _update_ui_for_state(self) -> None:
        """Update all UI elements based on current state."""
        self._update_task_label()
        if self._state == AppState.IDLE:
            self._task_input.configure(state="normal")
            self._task_label.grid()
            self._start_btn.grid()
            self._timer.grid_remove()
            self._stop_btn.grid_remove()
            self._update_start_button_state()
        elif self._state == AppState.RUNNING:
            self._task_input.configure(state="disabled")
            self._task_label.grid()
            self._start_btn.grid_remove()
            self._timer.grid()
            self._stop_btn.grid()

    def _on_start(self) -> None:
        """Handle Start button click."""
        self._task_input.hide_dropdown()
        if not self._confirmed_task or self._state != AppState.IDLE:
            return
        self._state = AppState.RUNNING
        self._started_at = datetime.now()
        self._update_ui_for_state()
        self._tick()

    def _tick(self) -> None:
        """Update timer display and schedule next tick."""
        if self._started_at is None or self._state != AppState.RUNNING:
            return
        elapsed = int((datetime.now() - self._started_at).total_seconds())
        self._timer.set_elapsed_seconds(elapsed)
        self._tick_after_id = self.after(1000, self._tick)

    def _cancel_tick(self) -> None:
        """Cancel the scheduled tick."""
        if self._tick_after_id is not None:
            self.after_cancel(self._tick_after_id)
            self._tick_after_id = None

    def _on_stop(self) -> None:
        """Stop click - save task and return to IDLE."""
        if self._state != AppState.RUNNING or self._started_at is None:
            return
        self._cancel_tick()
        stopped_at = datetime.now()
        insert_task(self._confirmed_task, self._started_at, stopped_at)
        self._state = AppState.IDLE
        self._started_at = None
        self._refresh_task_names()
        self._update_ui_for_state()

    def _save_and_quit(self) -> None:
        """Save current task and destroy window."""
        if self._started_at is not None and self._confirmed_task:
            stopped_at = datetime.now()
            insert_task(self._confirmed_task, self._started_at, stopped_at)
        self._cancel_tick()
        self.destroy()

    def _on_close(self) -> None:
        """Handle window close - confirm if task is running."""
        if self._state == AppState.RUNNING:
            self._show_close_confirm_dialog()
        else:
            self.destroy()

    def _show_close_confirm_dialog(self) -> None:
        """Show Yes/No dialog for closing with active task."""
        result = messagebox.askyesnocancel(
            "Confirm",
            "Task is in progress. Save and quit?",
            icon="question",
            default="yes",
        )
        if result is True:
            self._save_and_quit()
        elif result is False:
            pass  # User chose No - do nothing, stay open

    def _open_history(self) -> None:
        """Open history dialog."""
        HistoryDialog(self, self._refresh_task_names)

    def _open_export(self) -> None:
        """Open export dialog."""
        ExportDialog(self)


def run_app() -> None:
    """Entry point to run the application."""
    app = TimeTrackerApp()
    app.mainloop()
