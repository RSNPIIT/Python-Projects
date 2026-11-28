"""
widgets.py - Minimalist, Reliable GUI components (Cards, Badges, Flat Buttons, Progress Bar).
Designed for cross-platform dark theme compatibility without macOS button washouts.
"""

import tkinter as tk
from typing import Callable, Optional
from .theme import (
    COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER, COLOR_BORDER_FOCUS,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_GOLD, COLOR_CYAN,
    FONT_STAT_VAL, FONT_STAT_LBL, FONT_BOLD, FONT_BODY
)


class CardFrame(tk.Frame):
    """Container frame with dark card background and thin border."""

    def __init__(self, parent, bg: str = COLOR_BG_CARD, border_color: str = COLOR_BORDER, padx: int = 14, pady: int = 14, **kwargs):
        super().__init__(parent, bg=bg, highlightthickness=1, highlightbackground=border_color, padx=padx, pady=pady, **kwargs)


class StatBadge(tk.Frame):
    """Key-value display box showing metric value and description."""

    def __init__(self, parent, label: str, value: str = "--", value_color: str = COLOR_GOLD, **kwargs):
        super().__init__(parent, bg=COLOR_BG_CARD_LIGHT, highlightthickness=1, highlightbackground=COLOR_BORDER, padx=12, pady=8, **kwargs)

        self.lbl_val = tk.Label(self, text=value, font=FONT_STAT_VAL, fg=value_color, bg=COLOR_BG_CARD_LIGHT)
        self.lbl_val.pack(anchor="w")

        self.lbl_title = tk.Label(self, text=label.upper(), font=FONT_STAT_LBL, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD_LIGHT)
        self.lbl_title.pack(anchor="w")

    def set_value(self, val: str, color: Optional[str] = None):
        self.lbl_val.config(text=val)
        if color:
            self.lbl_val.config(fg=color)


class FlatButton(tk.Label):
    """
    Reliable cross-platform flat button built on tk.Label to ensure
    consistent colors, backgrounds, borders, and hovers on macOS Aqua.
    """

    def __init__(
        self,
        parent,
        text: str,
        command: Optional[Callable] = None,
        bg: str = COLOR_BG_CARD_LIGHT,
        fg: str = COLOR_TEXT_PRIMARY,
        hover_bg: Optional[str] = None,
        hover_fg: Optional[str] = None,
        border_color: str = COLOR_BORDER,
        font: tuple = FONT_BOLD,
        padx: int = 12,
        pady: int = 6,
        state: str = "normal",
        **kwargs
    ):
        self.command = command
        self.default_bg = bg
        self.hover_bg = hover_bg or COLOR_BORDER_FOCUS
        self.default_fg = fg
        self.hover_fg = hover_fg or fg
        self.border_color = border_color
        self._state = state

        super().__init__(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=font,
            padx=padx,
            pady=pady,
            relief="solid",
            bd=1,
            highlightthickness=0,
            cursor="hand2" if state == "normal" else "arrow",
            **kwargs
        )

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, _):
        if self._state == "normal":
            self.config(bg=self.hover_bg, fg=self.hover_fg)

    def _on_leave(self, _):
        if self._state == "normal":
            self.config(bg=self.default_bg, fg=self.default_fg)

    def _on_click(self, _):
        if self._state == "normal" and self.command:
            self.command()

    def set_state(self, state: str):
        self._state = state
        if state == "disabled":
            self.config(fg="#475569", cursor="arrow")
        else:
            self.config(fg=self.default_fg, cursor="hand2")

    def config_style(self, bg: str, fg: str):
        self.default_bg = bg
        self.default_fg = fg
        self.config(bg=bg, fg=fg)


class CustomProgressBar(tk.Canvas):
    """Smooth custom progress bar canvas."""

    def __init__(self, parent, height: int = 10, bg: str = "#0B0F19", fill_color: str = COLOR_GOLD, **kwargs):
        super().__init__(parent, height=height, bg=bg, highlightthickness=1, highlightbackground=COLOR_BORDER, **kwargs)
        self.fill_color = fill_color
        self.progress = 0.0

    def set_progress(self, ratio: float):
        self.progress = max(0.0, min(1.0, ratio))
        self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w > 2 and self.progress > 0.0:
            fill_w = int(w * self.progress)
            self.create_rectangle(0, 0, fill_w, h, fill=self.fill_color, outline="")
