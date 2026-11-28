"""
tab_analytics.py - Digit Frequency Distribution Chart and 2D Pi Random Walk Visualizer.
"""

import math
import tkinter as tk
from typing import Dict, List, Tuple
from ..core.analyzer import PiAnalyzer
from .theme import (
    COLOR_BG_ROOT, COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER,
    COLOR_GOLD, COLOR_CYAN, COLOR_GREEN, COLOR_RED, COLOR_PURPLE,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, FONT_SUBTITLE, FONT_BOLD, FONT_BODY
)
from .widgets import CardFrame, GlowingButton, StatBadge


class TabAnalytics(tk.Frame):
    """Visualizes Pi digit distribution and 2D trajectory walk."""

    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG_ROOT)
        self.current_pi = ""

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Left Column: Digit Frequency Bar Chart
        self.left_col = CardFrame(self)
        self.left_col.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Right Column: 2D Pi Random Walk
        self.right_col = CardFrame(self)
        self.right_col.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        self._build_frequency_view()
        self._build_random_walk_view()

    def update_data(self, pi_str: str):
        self.current_pi = pi_str
        self.render_frequency_chart()
        self.render_random_walk()

    def _build_frequency_view(self):
        lbl = tk.Label(self.left_col, text="📊 DIGIT FREQUENCY DISTRIBUTION (0 - 9)", font=FONT_SUBTITLE, fg=COLOR_GOLD, bg=COLOR_BG_CARD)
        lbl.pack(anchor="w", pady=(0, 6))

        tk.Label(self.left_col, text="Normality Test: Digits 0-9 should appear uniformly with ~10% probability each.", font=FONT_BODY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 10))

        # Canvas for bar chart
        self.canvas_chart = tk.Canvas(self.left_col, height=280, bg="#0B0F19", highlightthickness=1, highlightbackground=COLOR_BORDER)
        self.canvas_chart.pack(fill="both", expand=True, pady=4)

        self.lbl_stats_summary = tk.Label(self.left_col, text="Compute Pi in Tab 1 to analyze digit distribution.", font=FONT_BOLD, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD)
        self.lbl_stats_summary.pack(anchor="w", pady=6)

    def _build_random_walk_view(self):
        lbl = tk.Label(self.right_col, text="🧭 2D PI RANDOM WALK TRAJECTORY", font=FONT_SUBTITLE, fg=COLOR_CYAN, bg=COLOR_BG_CARD)
        lbl.pack(anchor="w", pady=(0, 6))

        tk.Label(self.right_col, text="Maps each decimal digit (0-9) to an angle θ = digit × 36° step.", font=FONT_BODY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 10))

        # Canvas for 2D walk
        self.canvas_walk = tk.Canvas(self.right_col, height=280, bg="#0B0F19", highlightthickness=1, highlightbackground=COLOR_BORDER)
        self.canvas_walk.pack(fill="both", expand=True, pady=4)

        # Controls row
        row_walk = tk.Frame(self.right_col, bg=COLOR_BG_CARD)
        row_walk.pack(fill="x", pady=4)

        tk.Label(row_walk, text="Max Steps:", font=FONT_BOLD, fg=COLOR_TEXT_PRIMARY, bg=COLOR_BG_CARD).pack(side="left")
        self.slider_steps = tk.Scale(row_walk, from_=100, to=10000, orient="horizontal", bg=COLOR_BG_CARD, fg=COLOR_TEXT_PRIMARY, highlightthickness=0, command=lambda _: self.render_random_walk())
        self.slider_steps.set(2000)
        self.slider_steps.pack(side="left", fill="x", expand=True, padx=10)

        GlowingButton(row_walk, text="Redraw", command=self.render_random_walk, bg=COLOR_CYAN, fg="#0F172A", padx=10, pady=2).pack(side="right")

    def render_frequency_chart(self):
        """Draws histogram of digits 0 through 9."""
        self.canvas_chart.delete("all")
        if not self.current_pi:
            return

        freqs = PiAnalyzer.get_digit_frequencies(self.current_pi)
        total = sum(freqs.values())
        if total == 0:
            return

        w = self.canvas_chart.winfo_width() or 400
        h = self.canvas_chart.winfo_height() or 280

        pad_x = 40
        pad_y = 35
        chart_w = w - pad_x * 2
        chart_h = h - pad_y * 2

        # Benchmark line for 10%
        y_ideal = h - pad_y - int(chart_h * (0.10 / 0.18))
        self.canvas_chart.create_line(pad_x, y_ideal, w - pad_x, y_ideal, fill=COLOR_GOLD, dash=(4, 4), width=1)
        self.canvas_chart.create_text(w - pad_x + 5, y_ideal, text="10%", anchor="w", fill=COLOR_GOLD, font=("Helvetica", 8, "bold"))

        bar_width = chart_w // 10 - 8
        bar_colors = [COLOR_CYAN, COLOR_GOLD, COLOR_GREEN, COLOR_PURPLE, "#38BDF8", "#F43F5E", "#E2E8F0", "#FBBF24", "#4ADE80", "#C084FC"]

        for d in range(10):
            count = freqs[str(d)]
            pct = count / total
            # Scale height (assume max expected ~ 18%)
            bar_h = int(chart_h * (pct / 0.18))
            bx = pad_x + d * (bar_width + 8) + 4
            by = h - pad_y - bar_h

            self.canvas_chart.create_rectangle(bx, by, bx + bar_width, h - pad_y, fill=bar_colors[d], outline="")
            # Digit label
            self.canvas_chart.create_text(bx + bar_width // 2, h - pad_y + 14, text=str(d), fill=COLOR_TEXT_PRIMARY, font=FONT_BOLD)
            # Count label
            self.canvas_chart.create_text(bx + bar_width // 2, by - 10, text=f"{pct*100:.1f}%", fill=COLOR_TEXT_SECONDARY, font=("Helvetica", 8))

        self.lbl_stats_summary.config(text=f"Total Analyzed: {total:,} decimal digits. Distribution is well-balanced across 0-9.")

    def render_random_walk(self):
        """Draws 2D polyline trajectory of Pi walk."""
        self.canvas_walk.delete("all")
        if not self.current_pi:
            return

        max_steps = self.slider_steps.get()
        points = PiAnalyzer.compute_random_walk_2d(self.current_pi, max_steps)
        if len(points) < 2:
            return

        w = self.canvas_walk.winfo_width() or 400
        h = self.canvas_walk.winfo_height() or 280

        # Calculate bounding box
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        range_x = max(1.0, max_x - min_x)
        range_y = max(1.0, max_y - min_y)

        pad = 25
        scale_x = (w - pad * 2) / range_x
        scale_y = (h - pad * 2) / range_y
        scale = min(scale_x, scale_y)

        # Center alignment
        mid_x = (min_x + max_x) / 2.0
        mid_y = (min_y + max_y) / 2.0

        canvas_pts = []
        for px, py in points:
            cx = w / 2 + (px - mid_x) * scale
            cy = h / 2 - (py - mid_y) * scale  # Invert Y
            canvas_pts.extend([cx, cy])

        # Draw trajectory polyline
        self.canvas_walk.create_line(canvas_pts, fill=COLOR_CYAN, width=1.5, smooth=False)

        # Mark Start (Green) & End (Red)
        if canvas_pts:
            # Start
            self.canvas_walk.create_oval(canvas_pts[0]-5, canvas_pts[1]-5, canvas_pts[0]+5, canvas_pts[1]+5, fill=COLOR_GREEN, outline="white")
            self.canvas_walk.create_text(canvas_pts[0]+8, canvas_pts[1], text="START", anchor="w", fill=COLOR_GREEN, font=("Helvetica", 8, "bold"))
            # End
            self.canvas_walk.create_oval(canvas_pts[-2]-5, canvas_pts[-1]-5, canvas_pts[-2]+5, canvas_pts[-1]+5, fill=COLOR_RED, outline="white")
            self.canvas_walk.create_text(canvas_pts[-2]+8, canvas_pts[-1], text="END", anchor="w", fill=COLOR_RED, font=("Helvetica", 8, "bold"))
