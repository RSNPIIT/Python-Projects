"""
app.py - Main Application Coordinator for Chudnovsky Calculator GUI.
5-tab navigation header, global state broadcasting, keyboard shortcuts, and theme management.
"""

import os
import signal
import tkinter as tk
from tkinter import ttk

from .theme import (
    COLOR_BG_ROOT, COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER,
    COLOR_GOLD, COLOR_CYAN, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED, FONT_TITLE, FONT_SUBTITLE, FONT_BOLD
)
from .tab_pizza import TabPizza
from .tab_analytics import TabAnalytics
from .tab_search import TabSearch
from .tab_compare import TabCompare
from .tab_about import TabAbout


def _trap_signals():
    """Ignore keyboard interrupt signals while GUI is running."""
    for sig in ("SIGINT", "SIGQUIT", "SIGTSTP"):
        if hasattr(signal, sig):
            try:
                signal.signal(getattr(signal, sig), signal.SIG_IGN)
            except Exception:
                pass


class MainWindow(tk.Tk):
    """Root Application Window with styled tab navigation."""

    def __init__(self):
        _trap_signals()
        super().__init__()

        self.title("The Accurate Pizza // Chudnovsky Pi Engine (IIT Madras)")
        self.geometry("1180x820")
        self.minsize(1050, 720)
        self.configure(bg=COLOR_BG_ROOT)

        # Asset Directories
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.assets_dir = os.path.join(os.path.dirname(base_dir), "assets")

        # Global Computed Pi String
        self.computed_pi = ""

        self._build_header()
        self._build_tabs()
        self._bind_shortcuts()

    def _build_header(self):
        """Top banner and navigation pills."""
        hdr_frame = tk.Frame(self, bg=COLOR_BG_CARD, height=65, relief="flat")
        hdr_frame.pack(fill="x", side="top")

        # Left Branding
        brand_frame = tk.Frame(hdr_frame, bg=COLOR_BG_CARD, padx=18, pady=10)
        brand_frame.pack(side="left")

        lbl_brand = tk.Label(
            brand_frame,
            text="🍕 THE ACCURATE PIZZA",
            font=("Helvetica", 15, "bold"),
            fg=COLOR_GOLD,
            bg=COLOR_BG_CARD
        )
        lbl_brand.pack(anchor="w")

        lbl_sub = tk.Label(
            brand_frame,
            text="Chudnovsky Arbitrary Precision Engine  |  IIT Madras",
            font=("Helvetica", 9),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        )
        lbl_sub.pack(anchor="w")

        # Right Tab Bar
        self.tab_buttons_frame = tk.Frame(hdr_frame, bg=COLOR_BG_CARD, padx=15, pady=12)
        self.tab_buttons_frame.pack(side="right")

        self.tab_buttons = []
        tab_names = [
            ("🍕 The Pizza", 0),
            ("📊 Analytics", 1),
            ("🔍 Search", 2),
            ("📐 Compare", 3),
            ("📜 Theory", 4)
        ]

        for text, idx in tab_names:
            btn = tk.Button(
                self.tab_buttons_frame,
                text=text,
                font=FONT_BOLD,
                bg=COLOR_BG_CARD_LIGHT,
                fg=COLOR_TEXT_SECONDARY,
                activebackground=COLOR_GOLD,
                activeforeground=COLOR_BG_ROOT,
                relief="flat",
                bd=0,
                padx=12,
                pady=6,
                cursor="hand2",
                command=lambda i=idx: self.select_tab(i)
            )
            btn.pack(side="left", padx=4)
            self.tab_buttons.append(btn)

    def _build_tabs(self):
        """Tab container containing the 5 main views."""
        self.tab_container = tk.Frame(self, bg=COLOR_BG_ROOT)
        self.tab_container.pack(fill="both", expand=True)

        # 5 Tab Frames
        self.tab_pizza = TabPizza(self.tab_container, self.assets_dir, on_pi_computed=self._on_pi_computed)
        self.tab_analytics = TabAnalytics(self.tab_container)
        self.tab_search = TabSearch(self.tab_container)
        self.tab_compare = TabCompare(self.tab_container)
        self.tab_about = TabAbout(self.tab_container, self.assets_dir)

        self.tabs = [
            self.tab_pizza,
            self.tab_analytics,
            self.tab_search,
            self.tab_compare,
            self.tab_about
        ]

        # Default select Tab 0 (The Pizza)
        self.current_tab_index = 0
        self.select_tab(0)

    def select_tab(self, index: int):
        """Switches active view and updates tab pill highlights."""
        self.current_tab_index = index

        # Hide all tabs and unpack
        for i, tab in enumerate(self.tabs):
            if i == index:
                tab.pack(fill="both", expand=True)
                self.tab_buttons[i].config(
                    bg=COLOR_GOLD,
                    fg=COLOR_BG_ROOT
                )
            else:
                tab.pack_forget()
                self.tab_buttons[i].config(
                    bg=COLOR_BG_CARD_LIGHT,
                    fg=COLOR_TEXT_SECONDARY
                )

    def _on_pi_computed(self, pi_str: str):
        """Called automatically when TabPizza finishes computing Pi."""
        self.computed_pi = pi_str
        # Propagate to Analytics & Search tabs
        self.tab_analytics.set_pi_digits(pi_str)
        self.tab_search.set_pi_digits(pi_str)

    def _bind_shortcuts(self):
        """Global navigation shortcuts."""
        self.bind("<Control-Key-1>", lambda e: self.select_tab(0))
        self.bind("<Control-Key-2>", lambda e: self.select_tab(1))
        self.bind("<Control-Key-3>", lambda e: self.select_tab(2))
        self.bind("<Control-Key-4>", lambda e: self.select_tab(3))
        self.bind("<Control-Key-5>", lambda e: self.select_tab(4))
        self.bind("<Command-Key-1>", lambda e: self.select_tab(0))
        self.bind("<Command-Key-2>", lambda e: self.select_tab(1))
        self.bind("<Command-Key-3>", lambda e: self.select_tab(2))
        self.bind("<Command-Key-4>", lambda e: self.select_tab(3))
        self.bind("<Command-Key-5>", lambda e: self.select_tab(4))
