"""Dialog windows for history and export."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from src.database import get_tasks
from src.export import export_to_excel
from src.gui.datepicker import DatePicker
from src.gui.fonts import TEXT_COLOR_LIGHT, get_ctk_description_font


class HistoryDialog(ctk.CTkToplevel):
    """Dialog showing task history in a table."""

    def __init__(
        self,
        parent: ctk.CTkBaseClass,
        on_close_callback: object,
    ) -> None:
        super().__init__(parent)
        self._on_close_cb = on_close_callback
        self.title("Task History")
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.geometry("500x400")
        self.transient(parent)
        self._build_ui()
        self._load_tasks()

    def _build_ui(self) -> None:
        """Build the history table UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Date filter (optional - simple for now)
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        filter_frame.grid_columnconfigure(1, weight=1)
        desc_font = get_ctk_description_font(17)
        ctk.CTkLabel(filter_frame, text="From:", font=desc_font, text_color=TEXT_COLOR_LIGHT).grid(
            row=0, column=0, padx=(0, 5)
        )
        self._date_from_var = ctk.StringVar(value="")
        self._date_from_entry = DatePicker(
            filter_frame,
            variable=self._date_from_var,
            width=120,
        )
        self._date_from_entry.grid(row=0, column=1, padx=5)
        ctk.CTkLabel(filter_frame, text="To:", font=desc_font, text_color=TEXT_COLOR_LIGHT).grid(
            row=0, column=2, padx=(10, 5)
        )
        self._date_to_var = ctk.StringVar(value="")
        self._date_to_entry = DatePicker(
            filter_frame,
            variable=self._date_to_var,
            width=120,
        )
        self._date_to_entry.grid(row=0, column=3, padx=5)
        ctk.CTkButton(
            filter_frame,
            text="Refresh",
            command=self._load_tasks,
            width=80,
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).grid(row=0, column=4, padx=5)

        # Scrollable frame for tasks
        self._scroll = ctk.CTkScrollableFrame(self)
        self._scroll.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")

    def _on_close(self) -> None:
        """Handle dialog close."""
        if callable(self._on_close_cb):
            self._on_close_cb()
        self.destroy()

    def _parse_date(self, s: str) -> date | None:
        """Parse date string (YYYY-MM-DD or DD/MM/YYYY) to date, or None if invalid."""
        if not s.strip():
            return None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(s.strip(), fmt).date()
            except ValueError:
                continue
        return None

    def _load_tasks(self) -> None:
        """Load tasks from database and display."""
        for child in self._scroll.winfo_children():
            child.destroy()
        date_from = self._parse_date(self._date_from_var.get())
        date_to = self._parse_date(self._date_to_var.get())
        tasks = get_tasks(date_from=date_from, date_to=date_to)
        desc_font = get_ctk_description_font(17)
        if not tasks:
            ctk.CTkLabel(
                self._scroll,
                text="No tasks in selected date range.",
                font=desc_font,
                text_color=TEXT_COLOR_LIGHT,
            ).pack(pady=20)
            return
        # Header row
        header = ctk.CTkFrame(self._scroll, fg_color="transparent")
        header.pack(fill="x", pady=(0, 5))
        ctk.CTkLabel(
            header,
            text="Task",
            width=150,
            anchor="w",
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).pack(side="left", padx=2)
        ctk.CTkLabel(
            header,
            text="Start",
            width=80,
            anchor="w",
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).pack(side="left", padx=2)
        ctk.CTkLabel(
            header,
            text="End",
            width=80,
            anchor="w",
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).pack(side="left", padx=2)
        ctk.CTkLabel(
            header,
            text="Time",
            width=60,
            anchor="w",
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).pack(side="left", padx=2)
        for task in tasks:
            row = ctk.CTkFrame(self._scroll, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(
                row,
                text=task.name,
                width=150,
                anchor="w",
                font=desc_font,
                text_color=TEXT_COLOR_LIGHT,
            ).pack(side="left", padx=2)
            ctk.CTkLabel(
                row,
                text=task.started_at.strftime("%Y-%m-%d %H:%M"),
                width=80,
                anchor="w",
                font=desc_font,
                text_color=TEXT_COLOR_LIGHT,
            ).pack(side="left", padx=2)
            ctk.CTkLabel(
                row,
                text=task.stopped_at.strftime("%Y-%m-%d %H:%M"),
                width=80,
                anchor="w",
                font=desc_font,
                text_color=TEXT_COLOR_LIGHT,
            ).pack(side="left", padx=2)
            mins = task.duration / 60
            ctk.CTkLabel(
                row,
                text=f"{mins:.1f} min",
                width=60,
                anchor="w",
                font=desc_font,
                text_color=TEXT_COLOR_LIGHT,
            ).pack(side="left", padx=2)


class ExportDialog(ctk.CTkToplevel):
    """Dialog for exporting tasks to Excel."""

    def __init__(self, parent: ctk.CTkBaseClass) -> None:
        super().__init__(parent)
        self.title("Export to Excel")
        self.geometry("350x180")
        self.transient(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        """Build export form."""
        desc_font = get_ctk_description_font(17)
        self.grid_columnconfigure(1, weight=1)
        row = 0
        ctk.CTkLabel(
            self,
            text="Date from:",
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).grid(row=row, column=0, padx=10, pady=10, sticky="w")
        self._date_from_var = ctk.StringVar(value="")
        self._date_from_entry = DatePicker(
            self,
            variable=self._date_from_var,
            width=150,
        )
        self._date_from_entry.grid(row=row, column=1, padx=10, pady=10, sticky="ew")
        row += 1
        ctk.CTkLabel(
            self,
            text="Date to:",
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).grid(row=row, column=0, padx=10, pady=10, sticky="w")
        self._date_to_var = ctk.StringVar(value="")
        self._date_to_entry = DatePicker(
            self,
            variable=self._date_to_var,
            width=150,
        )
        self._date_to_entry.grid(row=row, column=1, padx=10, pady=10, sticky="ew")
        row += 1
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=row, column=0, columnspan=2, padx=10, pady=20)
        ctk.CTkButton(
            btn_frame,
            text="Save as...",
            command=self._do_export,
            width=120,
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).pack(side="left", padx=5)
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            width=80,
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        ).pack(side="left")

    def _parse_date(self, s: str) -> date | None:
        """Parse date string (YYYY-MM-DD or DD/MM/YYYY) to date, or None if invalid."""
        if not s.strip():
            return None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(s.strip(), fmt).date()
            except ValueError:
                continue
        return None

    def _do_export(self) -> None:
        """Open file dialog and export to Excel."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            title="Save export",
        )
        if not filepath:
            return
        path = Path(filepath)
        date_from = self._parse_date(self._date_from_var.get())
        date_to = self._parse_date(self._date_to_var.get())
        tasks = get_tasks(date_from=date_from, date_to=date_to)
        if not tasks:
            messagebox.showinfo(
                "No data",
                "No tasks in selected date range.",
                parent=self,
            )
            return
        export_to_excel(tasks, path)
        messagebox.showinfo(
            "Export complete",
            f"Saved to:\n{path}",
            parent=self,
        )
        self.destroy()
