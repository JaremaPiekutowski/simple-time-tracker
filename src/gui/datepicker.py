"""Compact date picker widget with calendar popup."""

from __future__ import annotations

import calendar
from datetime import datetime
from tkinter import TclError

import customtkinter as ctk

from src.gui.fonts import TEXT_COLOR_LIGHT, get_ctk_description_font

# Calendar popup size - fits 7 columns of day buttons
CALENDAR_WIDTH = 230
CALENDAR_HEIGHT = 220
DAY_BUTTON_SIZE = 24
GUTTER = 8


class DatePicker(ctk.CTkFrame):
    """Entry with calendar button. Popup opens to the right (or above if no space)."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        variable: ctk.StringVar,
        width: int = 120,
        **kwargs: object,
    ) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self._variable = variable
        self._popup: ctk.CTkToplevel | None = None
        self.grid_columnconfigure(0, weight=1)

        desc_font = get_ctk_description_font(16)
        self._entry = ctk.CTkEntry(
            self,
            textvariable=variable,
            width=width,
            font=desc_font,
            text_color=TEXT_COLOR_LIGHT,
        )
        self._entry.grid(row=0, column=0, padx=0, pady=0, sticky="ew")

        self._btn = ctk.CTkButton(
            self,
            text="📅",
            width=28,
            command=self._open_calendar,
            font=("Segoe UI", 12),
        )
        self._btn.grid(row=0, column=1, padx=(2, 0), pady=0, sticky="e")

    def _open_calendar(self) -> None:
        """Open calendar popup positioned to the right or above."""
        if self._popup is not None:
            return
        self.update_idletasks()

        root = self.winfo_toplevel()
        entry_right = self.winfo_rootx() + self.winfo_width()
        entry_top = self.winfo_rooty()
        entry_bottom = self.winfo_rooty() + self.winfo_height()
        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()

        # Prefer right, fallback to above
        space_right = screen_w - entry_right - GUTTER
        space_above = entry_top - GUTTER

        if space_right >= CALENDAR_WIDTH:
            x = entry_right + GUTTER
            y = entry_top
        elif space_above >= CALENDAR_HEIGHT:
            x = self.winfo_rootx()
            y = entry_top - CALENDAR_HEIGHT - GUTTER
        else:
            x = max(GUTTER, min(entry_right - CALENDAR_WIDTH, screen_w - CALENDAR_WIDTH - GUTTER))
            y = max(GUTTER, min(entry_bottom + GUTTER, screen_h - CALENDAR_HEIGHT - GUTTER))

        self._popup = ctk.CTkToplevel(root)
        self._popup.overrideredirect(True)
        self._popup.attributes("-topmost", True)
        self._popup.geometry(f"{CALENDAR_WIDTH}x{CALENDAR_HEIGHT}+{x}+{y}")
        self._popup.protocol("WM_DELETE_WINDOW", self._close_popup)

        inner = ctk.CTkFrame(self._popup, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=4, pady=4)

        cal = _CompactCalendar(inner, on_select=self._on_date_selected)
        cal.pack(fill="both", expand=True)

        close_btn = ctk.CTkButton(
            inner,
            text="✕",
            width=24,
            height=24,
            font=("Segoe UI", 10),
            command=self._close_popup,
        )
        close_btn.place(relx=1.0, rely=0, x=-2, y=2, anchor="ne")

    def _on_date_selected(self, date_str: str) -> None:
        """Set variable and close popup."""
        self._variable.set(date_str)
        self._close_popup()

    def _close_popup(self) -> None:
        """Close and destroy popup."""
        if self._popup is not None:
            try:
                if self._popup.winfo_exists():
                    self._popup.destroy()
            except TclError:
                pass
            self._popup = None


class _CompactCalendar(ctk.CTkFrame):
    """Minimal calendar grid - half size of Export dialog."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_select: object,
        **kwargs: object,
    ) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self._on_select = on_select
        self._year = datetime.now().year
        self._month = datetime.now().month
        self._build()

    def _build(self) -> None:
        """Build or rebuild calendar."""
        for w in self.winfo_children():
            w.destroy()

        small_font = get_ctk_description_font(11)
        nav_font = get_ctk_description_font(12)

        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", pady=(0, 2))

        ctk.CTkButton(
            nav, text="‹", width=24, height=24, font=nav_font, command=self._prev_month
        ).pack(side="left", padx=1)
        ctk.CTkButton(
            nav, text="›", width=24, height=24, font=nav_font, command=self._next_month
        ).pack(side="left", padx=1)
        ctk.CTkLabel(
            nav,
            text=f"{calendar.month_name[self._month][:3]} {self._year}",
            font=nav_font,
            text_color=TEXT_COLOR_LIGHT,
        ).pack(side="left", padx=4)

        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True)

        self._build_weekday_row(grid_frame, small_font)
        self._build_day_buttons(grid_frame, small_font)

    def _build_weekday_row(self, grid_frame: ctk.CTkFrame, font: object) -> None:
        """Add weekday headers to grid."""
        for i, label in enumerate(["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]):
            ctk.CTkLabel(
                grid_frame,
                text=label,
                font=font,
                text_color=TEXT_COLOR_LIGHT,
                width=DAY_BUTTON_SIZE,
            ).grid(row=0, column=i, padx=1, pady=1)

    def _build_day_buttons(self, grid_frame: ctk.CTkFrame, font: object) -> None:
        """Add day buttons to grid."""
        calendar.setfirstweekday(calendar.SUNDAY)
        for row_idx, week in enumerate(calendar.monthcalendar(self._year, self._month)):
            for col_idx, day in enumerate(week):
                if day == 0:
                    continue
                btn = ctk.CTkButton(
                    grid_frame,
                    text=str(day),
                    width=DAY_BUTTON_SIZE,
                    height=DAY_BUTTON_SIZE,
                    font=font,
                    command=lambda d=day: self._select(d),
                )
                btn.grid(row=row_idx + 1, column=col_idx, padx=1, pady=1)

    def _select(self, day: int) -> None:
        """Emit selected date as DD/MM/YYYY."""
        date_str = f"{day:02d}/{self._month:02d}/{self._year}"
        if callable(self._on_select):
            self._on_select(date_str)

    def _prev_month(self) -> None:
        self._month -= 1
        if self._month < 1:
            self._month = 12
            self._year -= 1
        self._build()

    def _next_month(self) -> None:
        self._month += 1
        if self._month > 12:
            self._month = 1
            self._year += 1
        self._build()
