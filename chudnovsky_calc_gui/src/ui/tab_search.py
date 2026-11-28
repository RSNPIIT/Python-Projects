"""
tab_search.py - Search Engine for Birthdays, Patterns, and Specific Number Sequences in Pi.
Minimalist, clean design, read-only snippet viewer, no emojis.
"""

import tkinter as tk
from tkinter import messagebox
from ..core.analyzer import PiAnalyzer
from .theme import (
    COLOR_BG_ROOT, COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER,
    COLOR_GOLD, COLOR_CYAN, COLOR_GREEN, COLOR_RED, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, FONT_SUBTITLE, FONT_BOLD, FONT_BODY, FONT_DIGITS
)
from .widgets import CardFrame, FlatButton


class TabSearch(tk.Frame):
    """Search engine to find any sequence or birthday inside computed Pi digits."""

    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG_ROOT)
        self.current_pi = ""
        self._build_ui()

    def set_pi_digits(self, pi_str: str):
        self.update_data(pi_str)

    def update_data(self, pi_str: str):
        self.current_pi = pi_str
        self.lbl_dataset.config(text=f"Active Sample: {len(self.current_pi) - 2:,} computed decimal digits available.")

    def _build_ui(self):
        container = CardFrame(self)
        container.pack(fill="both", expand=True, padx=14, pady=14)

        # Title
        tk.Label(container, text="SEQUENCE & BIRTHDAY SEARCH ENGINE", font=FONT_SUBTITLE, fg=COLOR_GOLD, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 4))
        tk.Label(container, text="Because Pi is conjectured to be normal, every finite digit sequence (birthdays, dates, patterns) appears in its expansion.", font=FONT_BODY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 12))

        self.lbl_dataset = tk.Label(container, text="Active Sample: Please compute Pi in Tab 1 first.", font=FONT_BOLD, fg=COLOR_CYAN, bg=COLOR_BG_CARD)
        self.lbl_dataset.pack(anchor="w", pady=(0, 10))

        # Input Row
        row_inp = tk.Frame(container, bg=COLOR_BG_CARD)
        row_inp.pack(fill="x", pady=8)

        tk.Label(row_inp, text="Enter Digit Sequence (e.g. DDMMYYYY):", font=FONT_BOLD, fg=COLOR_TEXT_PRIMARY, bg=COLOR_BG_CARD).pack(side="left")
        self.entry_query = tk.Entry(row_inp, width=16, font=FONT_BOLD, justify="center", bg=COLOR_BG_CARD_LIGHT, fg=COLOR_GOLD, insertbackground="white", highlightthickness=1, highlightbackground=COLOR_BORDER)
        self.entry_query.insert(0, "1403")
        self.entry_query.pack(side="left", padx=10)

        FlatButton(row_inp, text="SEARCH PI", command=self.perform_search, bg=COLOR_GOLD, fg="#0F172A", padx=16, pady=4).pack(side="left", padx=4)

        # Presets Row
        row_presets = tk.Frame(container, bg=COLOR_BG_CARD)
        row_presets.pack(fill="x", pady=(4, 14))

        tk.Label(row_presets, text="Quick Presets:", font=FONT_BODY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(side="left", padx=(0, 6))
        presets = [
            ("Pi Day (1403)", "1403"),
            ("Sequence (31415)", "31415"),
            ("Year 2026", "2026"),
            ("Feynman Point (999999)", "999999"),
            ("Golden Ratio (1618)", "1618")
        ]
        for name, val in presets:
            btn = FlatButton(
                row_presets,
                text=name,
                command=lambda v=val: self._set_query_and_search(v),
                bg=COLOR_BG_CARD_LIGHT,
                fg=COLOR_TEXT_PRIMARY,
                padx=8,
                pady=2,
                font=("Helvetica", 9)
            )
            btn.pack(side="left", padx=3)

        # Results Display Card
        self.card_result = tk.Frame(container, bg=COLOR_BG_CARD_LIGHT, highlightthickness=1, highlightbackground=COLOR_BORDER, padx=16, pady=14)
        self.card_result.pack(fill="x", pady=10)

        self.lbl_result_status = tk.Label(self.card_result, text="Enter a sequence and click Search.", font=FONT_BOLD, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD_LIGHT)
        self.lbl_result_status.pack(anchor="w", pady=(0, 6))

        # Snippet Box (Read-Only)
        self.txt_snippet = tk.Text(self.card_result, height=4, font=FONT_DIGITS, bg="#0B0F19", fg=COLOR_TEXT_SECONDARY, highlightthickness=1, highlightbackground=COLOR_BORDER, wrap="char", state="disabled", cursor="arrow")
        self.txt_snippet.tag_configure("matched", foreground=COLOR_GOLD, background="#332005", font=("Courier New", 12, "bold"))
        self.txt_snippet.pack(fill="x", pady=6)

    def _set_query_and_search(self, val: str):
        self.entry_query.delete(0, "end")
        self.entry_query.insert(0, val)
        self.perform_search()

    def perform_search(self):
        query = self.entry_query.get().strip()
        if not query:
            messagebox.showinfo("Input Required", "Please enter a digit sequence to search.")
            return

        if not self.current_pi:
            messagebox.showinfo("No Data", "Please compute Pi in Tab 1 first before searching.")
            return

        res = PiAnalyzer.search_sequence(self.current_pi, query)

        self.txt_snippet.config(state="normal")
        self.txt_snippet.delete("1.0", "end")
        if res:
            pos = res["position"]
            self.lbl_result_status.config(
                text=f"MATCH FOUND! '{query}' appears at decimal position #{pos:,} (after 3.)",
                fg=COLOR_GREEN
            )
            self.txt_snippet.insert("end", f"...{res['snippet_prefix']}")
            self.txt_snippet.insert("end", res["matched"], "matched")
            self.txt_snippet.insert("end", f"{res['snippet_suffix']} (Position {pos})")
        else:
            total = len(self.current_pi) - 2
            self.lbl_result_status.config(
                text=f"Sequence '{query}' was not found in the first {total:,} decimal digits.",
                fg=COLOR_RED
            )
            self.txt_snippet.insert("end", "Tip: Increase the target digits in Tab 1 (e.g. to 5,000) and re-search.")
        self.txt_snippet.config(state="disabled")
