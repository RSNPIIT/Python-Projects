"""
widgets.py - Reusable styled GUI components (Cards, Badges, Buttons, Progress Bar).
"""

import tkinter as tk
from typing import Callable, Optional
from .theme import (
    COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER, COLOR_BORDER_FOCUS,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_GOLD, COLOR_CYAN,
    FONT_STAT_VAL, FONT_STAT_LBL, FONT_BOLD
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


class GlowingButton(tk.Button):
    """Custom styled button with hover and active states."""

    def __init__(
        self,
        parent,
        text: str,
        command: Optional[Callable] = None,
        bg: str = COLOR_GOLD,
        fg: str = "#0F172A",
        hover_bg: Optional[str] = None,
        font: tuple = FONT_BOLD,
        padx: int = 14,
        pady: int = 6,
        **kwargs
    ):
        self.default_bg = bg
        self.hover_bg = hover_bg or "#FBBF24"
        self.default_fg = fg

        super().__init__(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=self.hover_bg,
            activeforeground=fg,
            font=font,
            padx=padx,
            pady=pady,
            relief="flat",
            bd=0,
            cursor="hand2",
            **kwargs
        )

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _):
        self.config(bg=self.hover_bg)

    def _on_leave(self, _):
        self.config(bg=self.default_bg)


class CustomProgressBar(tk.Canvas):
    """Smooth custom progress bar canvas."""

    def __init__(self, parent, height: int = 12, bg: str = "#0F172A", fill_color: str = COLOR_CYAN, **kwargs):
        super().__init__(parent, height=height, bg=bg, highlightthickness=1, highlightbackground=COLOR_BORDER, **kwargs)
        self.fill_color = fill_color
        self.progress = 0.0  # 0.0 to 1.0

    def set_progress(self, ratio: float):
        self.progress = max(0.0, min(1.0, ratio))
        self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w <= 1:
            w = 200
        fill_w = int(w * self.progress)
        if fill_w > 0:
            self.create_rectangle(0, 0, fill_w, h, fill=self.fill_color, outline="")
