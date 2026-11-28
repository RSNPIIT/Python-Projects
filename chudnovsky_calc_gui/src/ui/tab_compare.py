"""
tab_compare.py - Benchmark Comparisons & Interactive Monte Carlo Pi Dartboard.
"""

import math
import random
import tkinter as tk
from ..core.algorithms import HistoricalAlgorithms
from .theme import (
    COLOR_BG_ROOT, COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER,
    COLOR_GOLD, COLOR_CYAN, COLOR_GREEN, COLOR_RED, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, FONT_SUBTITLE, FONT_BOLD, FONT_BODY, FONT_STAT_VAL, FONT_STAT_LBL
)
from .widgets import CardFrame, GlowingButton, StatBadge


class TabCompare(tk.Frame):
    """Comparative analysis and real-time Monte Carlo visual simulation."""

    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG_ROOT)

        self.total_darts = 0
        self.inside_darts = 0
        self.simulating = False

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Left Column: Historical Algorithm Comparison Table
        self.left_col = CardFrame(self)
        self.left_col.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Right Column: Monte Carlo Visual Dart Simulation
        self.right_col = CardFrame(self)
        self.right_col.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        self._build_comparison_table()
        self._build_monte_carlo_view()

    def _build_comparison_table(self):
        tk.Label(self.left_col, text="📐 HISTORICAL PI CONVERGENCE COMPARISON", font=FONT_SUBTITLE, fg=COLOR_GOLD, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 4))
        tk.Label(self.left_col, text="How different mathematical breakthroughs revolutionized Pi calculation:", font=FONT_BODY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 10))

        # Comparison cards
        algos = [
            ("Chudnovsky (1988)", "14.18 digits / term", "Super-exponential convergence. Used to calculate trillions of digits today.", COLOR_GREEN),
            ("Ramanujan (1914)", "8 digits / term", "Formula: 1/pi = 2*sqrt(2)/9801 * sum(...) basis of modern engines.", COLOR_CYAN),
            ("Nilakantha (1500)", "~0.001 per term", "Formula: 3 + 4/(2*3*4) - 4/(4*5*6) + ... (cubic denominator).", COLOR_GOLD),
            ("Archimedes (250 BC)", "Doubling polygons", "Inscribing 96-sided polygons gave 3.1408 < pi < 3.1428.", "#A855F7"),
            ("Leibniz (1673)", "~0.000001 (very slow)", "Formula: 4 * (1 - 1/3 + 1/5 - 1/7 + ...). Needs 500,000 terms for 5 digits!", COLOR_RED),
            ("Monte Carlo (1940s)", "Probabilistic (1/sqrt(N))", "Random dart sampling: Area_circle / Area_square = pi / 4.", "#38BDF8")
        ]

        for name, speed, note, col in algos:
            card = tk.Frame(self.left_col, bg=COLOR_BG_CARD_LIGHT, highlightthickness=1, highlightbackground=COLOR_BORDER, padx=10, pady=6)
            card.pack(fill="x", pady=4)

            row_top = tk.Frame(card, bg=COLOR_BG_CARD_LIGHT)
            row_top.pack(fill="x")
            tk.Label(row_top, text=name, font=FONT_BOLD, fg=COLOR_TEXT_PRIMARY, bg=COLOR_BG_CARD_LIGHT).pack(side="left")
            tk.Label(row_top, text=speed, font=("Helvetica", 9, "bold"), fg=col, bg=COLOR_BG_CARD_LIGHT).pack(side="right")

            tk.Label(card, text=note, font=("Helvetica", 9), fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD_LIGHT, wraplength=420, justify="left").pack(anchor="w", pady=(2, 0))

    def _build_monte_carlo_view(self):
        tk.Label(self.right_col, text="🎯 MONTE CARLO DART SIMULATOR", font=FONT_SUBTITLE, fg=COLOR_CYAN, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 4))
        tk.Label(self.right_col, text="Throwing random darts into a 1×1 quadrant to approximate Pi:", font=FONT_BODY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 6))

        # Canvas for Dartboard
        self.canvas_darts = tk.Canvas(self.right_col, width=260, height=260, bg="#0B0F19", highlightthickness=1, highlightbackground=COLOR_BORDER)
        self.canvas_darts.pack(pady=4)

        # Draw Quarter Circle Arc
        self._init_dart_canvas()

        # Telemetry Row
        row_telemetry = tk.Frame(self.right_col, bg=COLOR_BG_CARD)
        row_telemetry.pack(fill="x", pady=4)
        row_telemetry.columnconfigure(0, weight=1)
        row_telemetry.columnconfigure(1, weight=1)

        self.badge_darts = StatBadge(row_telemetry, "Total Darts", "0", value_color=COLOR_TEXT_PRIMARY)
        self.badge_darts.grid(row=0, column=0, padx=4, sticky="nsew")

        self.badge_approx = StatBadge(row_telemetry, "Approx Pi", "--", value_color=COLOR_GOLD)
        self.badge_approx.grid(row=0, column=1, padx=4, sticky="nsew")

        # Controls Row
        row_ctrl = tk.Frame(self.right_col, bg=COLOR_BG_CARD)
        row_ctrl.pack(fill="x", pady=8)

        GlowingButton(row_ctrl, text="+ 500 Darts", command=lambda: self.throw_darts(500), bg=COLOR_CYAN, fg="#0F172A", padx=10, pady=4).pack(side="left", padx=4)
        GlowingButton(row_ctrl, text="+ 5,000 Darts", command=lambda: self.throw_darts(5000), bg=COLOR_GOLD, fg="#0F172A", padx=10, pady=4).pack(side="left", padx=4)
        GlowingButton(row_ctrl, text="↺ Reset", command=self.reset_darts, bg=COLOR_BG_CARD_LIGHT, fg=COLOR_TEXT_PRIMARY, padx=10, pady=4).pack(side="left", padx=4)

    def _init_dart_canvas(self):
        self.canvas_darts.delete("all")
        s = 240
        pad = 10
        # Draw 1x1 quadrant box
        self.canvas_darts.create_rectangle(pad, pad, pad + s, pad + s, outline=COLOR_BORDER, width=2)
        # Draw quarter circle arc
        self.canvas_darts.create_arc(pad - s, pad - s, pad + s, pad + s, start=270, extent=90, outline=COLOR_GOLD, width=2, style="arc")

    def throw_darts(self, count: int):
        s = 240
        pad = 10
        inside_delta = 0

        for _ in range(count):
            x = random.random()
            y = random.random()
            is_in = (x * x + y * y) <= 1.0
            if is_in:
                inside_delta += 1

            # Draw visual sample dot
            if random.random() < 0.25:  # Sample subset so UI stays fast
                px = pad + int(x * s)
                py = pad + s - int(y * s)
                col = COLOR_CYAN if is_in else COLOR_RED
                self.canvas_darts.create_oval(px - 1, py - 1, px + 1, py + 1, fill=col, outline="")

        self.total_darts += count
        self.inside_darts += inside_delta

        approx = (4.0 * self.inside_darts) / max(1, self.total_darts)
        err = abs(approx - math.pi)

        self.badge_darts.set_value(f"{self.total_darts:,}")
        self.badge_approx.set_value(f"{approx:.5f}")

    def reset_darts(self):
        self.total_darts = 0
        self.inside_darts = 0
        self._init_dart_canvas()
        self.badge_darts.set_value("0")
        self.badge_approx.set_value("--")
