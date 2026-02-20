"""CustomTkinter widgets for time tracker."""

from __future__ import annotations

from collections.abc import Callable
from tkinter import TclError

import customtkinter as ctk

from src.gui.fonts import (
    TEXT_COLOR_LIGHT,
    get_ctk_description_font,
    get_ctk_digital_font,
)


class TaskAutocompleteEntry(ctk.CTkFrame):
    """Entry with autocomplete dropdown and confirm button."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        get_suggestions: Callable[[], list[str]],
        *,
        on_change: Callable[[str], None] | None = None,
        on_confirm: Callable[[], None] | None = None,
        width: int = 340,
        **kwargs: object,
    ) -> None:
        super().__init__(master, fg_color="transparent", width=width, **kwargs)
        self._get_suggestions = get_suggestions
        self._on_change = on_change
        self._on_confirm = on_confirm
        self._suggestions_cache: list[str] | None = None
        self._dropdown_toplevel: ctk.CTkToplevel | None = None
        self._dropdown_frame: ctk.CTkScrollableFrame | None = None

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")

        self._entry = ctk.CTkEntry(
            row,
            width=width - 44,
            font=get_ctk_description_font(18),
            text_color=TEXT_COLOR_LIGHT,
        )
        self._entry.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self._confirm_btn = ctk.CTkButton(
            row,
            text="✓",
            width=36,
            height=36,
            font=get_ctk_description_font(18),
            fg_color=("#3a7ebf", "#1f538d"),
            command=self._do_confirm,
        )
        self._confirm_btn.pack(side="right")
        self._entry.bind("<KeyRelease>", self._on_key_release)
        self._entry.bind("<FocusOut>", self._on_focus_out)
        self._entry.bind("<Escape>", lambda e: self._hide_dropdown())
        self._entry.bind("<Return>", self._on_enter)
        self._entry.bind("<Tab>", self._on_tab)

    def _get_cached_suggestions(self) -> list[str]:
        """Return suggestions, using cache if valid."""
        if self._suggestions_cache is None:
            self._suggestions_cache = self._get_suggestions()
        return self._suggestions_cache

    def refresh_suggestions(self) -> None:
        """Invalidate cache so next keystroke fetches fresh suggestions."""
        self._suggestions_cache = None

    def _on_key_release(self, _event: object) -> None:
        """Filter and show dropdown on typing."""
        prefix = (self._entry.get() or "").strip().lower()
        if not prefix:
            self._hide_dropdown()
            return
        all_names = self._get_cached_suggestions()
        matches = [n for n in all_names if n.lower().startswith(prefix)]
        self._show_dropdown(matches[:10])

    def _show_dropdown(self, items: list[str]) -> None:
        """Show dropdown below entry with given items."""
        self._hide_dropdown()
        if not items:
            return
        self.update_idletasks()
        x = self._entry.winfo_rootx()
        y = self._entry.winfo_rooty() + self._entry.winfo_height() + 2
        entry_w = self._entry.winfo_width()
        window_w = self.winfo_toplevel().winfo_width()
        w = min(max(entry_w, 200), window_w)  # fit within window width
        h = min(180, len(items) * 34)

        self._dropdown_toplevel = ctk.CTkToplevel(self.winfo_toplevel())
        self._dropdown_toplevel.withdraw()
        self._dropdown_toplevel.overrideredirect(True)
        self._dropdown_toplevel.attributes("-topmost", True)
        self._dropdown_toplevel.geometry(f"{w}x{h}+{x}+{y}")

        def _on_dropdown_focus_out(_e: object) -> None:
            self.after(100, self._hide_dropdown)

        self._dropdown_toplevel.bind("<FocusOut>", _on_dropdown_focus_out)

        self._dropdown_frame = ctk.CTkScrollableFrame(
            self._dropdown_toplevel,
            fg_color=("#2b2b2b", "#1a1a1a"),
        )
        self._dropdown_frame.pack(fill="both", expand=True)
        desc_font = get_ctk_description_font(16)
        for name in items:
            btn = ctk.CTkButton(
                self._dropdown_frame,
                text=name,
                font=desc_font,
                text_color=TEXT_COLOR_LIGHT,
                fg_color="transparent",
                anchor="w",
                command=lambda n=name: self._select_suggestion(n),
            )
            btn.pack(fill="x", padx=2, pady=1)
        self._dropdown_toplevel.deiconify()

    def _select_suggestion(self, name: str) -> None:
        """Set entry value, hide dropdown, and confirm."""
        self._entry.delete(0, "end")
        self._entry.insert(0, name)
        self._hide_dropdown()
        if self._on_change:
            self._on_change(name)
        if self._on_confirm:
            self._on_confirm()

    def _hide_dropdown(self) -> None:
        """Hide and destroy dropdown."""
        if self._dropdown_toplevel is not None:
            try:
                if self._dropdown_toplevel.winfo_exists():
                    self._dropdown_toplevel.destroy()
            except TclError:
                pass
            self._dropdown_toplevel = None
            self._dropdown_frame = None

    def hide_dropdown(self) -> None:
        """Public method to hide dropdown (e.g. when window moves or user clicks elsewhere)."""
        self._hide_dropdown()

    def _on_focus_out(self, _event: object) -> None:
        """Hide dropdown after short delay (allows click on suggestion)."""
        self.after(150, self._hide_dropdown)

    def _do_confirm(self) -> None:
        """Confirm current task name."""
        self._hide_dropdown()
        if self._on_confirm:
            self._on_confirm()

    def _on_enter(self, _event: object) -> None:
        """Select first suggestion on Enter if dropdown visible, else confirm."""
        if self._dropdown_frame is not None and self._dropdown_frame.winfo_children():
            first_btn = self._dropdown_frame.winfo_children()[0]
            if isinstance(first_btn, ctk.CTkButton):
                self._select_suggestion(first_btn.cget("text"))
        else:
            self._do_confirm()

    def _on_tab(self, _event: object) -> None:
        """Select first suggestion on Tab."""
        self._on_enter(_event)

    def get_value(self) -> str:
        """Return current value, stripped of whitespace."""
        return (self._entry.get() or "").strip()

    def configure(self, *args: object, **kwargs: object) -> None:
        """Forward configure to entry and confirm button for state, etc."""
        if "state" in kwargs:
            state = kwargs.pop("state")
            self._entry.configure(state=state)
            self._confirm_btn.configure(state=state)
        super().configure(*args, **kwargs)


class DigitalTimer(ctk.CTkLabel):
    """Digital timer display - red digits on black background, 80s style."""

    def __init__(self, master: ctk.CTkBaseClass, **kwargs: object) -> None:
        super().__init__(
            master,
            text="00:00",
            font=get_ctk_digital_font(42),
            text_color="#FF0000",
            fg_color="#000000",
            corner_radius=4,
            **kwargs,
        )

    def set_elapsed_seconds(self, seconds: int) -> None:
        """Update display from elapsed seconds. MM:SS or HH:MM:SS if >= 3600."""
        if seconds >= 3600:
            h = seconds // 3600
            m = (seconds % 3600) // 60
            s = seconds % 60
            self.configure(text=f"{h:02d}:{m:02d}:{s:02d}")
        else:
            m = seconds // 60
            s = seconds % 60
            self.configure(text=f"{m:02d}:{s:02d}")


class StartButton(ctk.CTkButton):
    """Start button for beginning a task."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        command: Callable[[], None],
        **kwargs: object,
    ) -> None:
        super().__init__(
            master,
            text="Start",
            command=command,
            font=get_ctk_description_font(18),
            text_color=TEXT_COLOR_LIGHT,
            **kwargs,
        )


class StopButton(ctk.CTkButton):
    """Stop button - single click stops and saves the task."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        command: Callable[[], None],
        **kwargs: object,
    ) -> None:
        super().__init__(
            master,
            text="Stop",
            command=command,
            font=get_ctk_description_font(18),
            text_color=TEXT_COLOR_LIGHT,
            **kwargs,
        )
