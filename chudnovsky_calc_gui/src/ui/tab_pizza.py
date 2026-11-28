"""
tab_pizza.py - Primary Calculation View with Chudnovsky Engine & Embedded Visuals.
Minimalist, high-performance UI: read-only output, safety digit limits, and clean typography.
"""

import datetime
import os
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import turtle
from PIL import Image, ImageTk

from ..core.chudnovsky import ChudnovskyCalculator
from ..core.exporter import PiExporter
from .theme import (
    COLOR_BG_ROOT, COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER,
    COLOR_BORDER_FOCUS, COLOR_GOLD, COLOR_CYAN, COLOR_GREEN, COLOR_RED,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BOLD, FONT_DIGITS
)
from .widgets import CardFrame, FlatButton, StatBadge, CustomProgressBar


# Maximum precision limit to protect system memory and prevent CPU freezing
MAX_SAFE_DIGITS = 5000
DEFAULT_DIGITS = 500


class TabPizza(tk.Frame):
    """Minimalist primary calculation and visual representation view."""

    def __init__(self, parent, assets_dir: str, on_pi_computed=None):
        super().__init__(parent, bg=COLOR_BG_ROOT)
        self.assets_dir = assets_dir
        self.on_pi_computed = on_pi_computed

        self.current_pi = ""
        self.is_calculating = False
        self.cancel_flag = False

        self._build_ui()
        self._load_pizza_image()

    def _build_ui(self):
        # 2-column balanced layout
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Left Column: Inputs, Controls & Telemetry
        self.left_col = tk.Frame(self, bg=COLOR_BG_ROOT, padx=12, pady=12)
        self.left_col.grid(row=0, column=0, sticky="nsew")

        # Right Column: Visuals & Read-Only Digit Stream
        self.right_col = tk.Frame(self, bg=COLOR_BG_ROOT, padx=12, pady=12)
        self.right_col.grid(row=0, column=1, sticky="nsew")

        self._build_left_panel()
        self._build_right_panel()

    def _build_left_panel(self):
        # 1. Calculation Setup Card
        card_calc = CardFrame(self.left_col)
        card_calc.pack(fill="x", pady=(0, 10))

        lbl_head = tk.Label(
            card_calc,
            text="CHUDNOVSKY CALCULATION ENGINE",
            font=FONT_SUBTITLE,
            fg=COLOR_GOLD,
            bg=COLOR_BG_CARD
        )
        lbl_head.pack(anchor="w", pady=(0, 10))

        # Precision Input Row
        row_inp = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_inp.pack(fill="x", pady=4)

        tk.Label(
            row_inp,
            text="Decimal Places:",
            font=FONT_BOLD,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_BG_CARD
        ).pack(side="left")

        self.entry_digits = tk.Entry(
            row_inp,
            width=8,
            font=FONT_BOLD,
            justify="center",
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_GOLD,
            insertbackground="white",
            highlightthickness=1,
            highlightbackground=COLOR_BORDER
        )
        self.entry_digits.insert(0, str(DEFAULT_DIGITS))
        self.entry_digits.pack(side="left", padx=10)

        lbl_limit = tk.Label(
            row_inp,
            text=f"(Max: {MAX_SAFE_DIGITS:,})",
            font=("Helvetica", 9),
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_BG_CARD
        )
        lbl_limit.pack(side="left")

        # Presets Row
        row_presets = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_presets.pack(fill="x", pady=(8, 12))

        tk.Label(
            row_presets,
            text="Presets:",
            font=FONT_BODY,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        ).pack(side="left", padx=(0, 8))

        for val in [50, 150, 500, 1000, 1500, 5000]:
            btn = FlatButton(
                row_presets,
                text=str(val),
                command=lambda v=val: self._set_digits(v),
                bg=COLOR_BG_CARD_LIGHT,
                fg=COLOR_TEXT_PRIMARY,
                hover_bg=COLOR_BORDER_FOCUS,
                hover_fg=COLOR_GOLD,
                padx=8,
                pady=2,
                font=("Helvetica", 9, "bold")
            )
            btn.pack(side="left", padx=3)

        # Algorithm Selection Radiobuttons
        self.algo_var = tk.StringVar(value="fast")
        row_algos = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_algos.pack(fill="x", pady=(2, 10))

        rb_fast = tk.Radiobutton(
            row_algos,
            text="Binary Recurrence (Fast O(N) Integer Recurrence)",
            variable=self.algo_var,
            value="fast",
            font=FONT_BODY,
            fg=COLOR_CYAN,
            bg=COLOR_BG_CARD,
            selectcolor=COLOR_BG_CARD_LIGHT,
            activebackground=COLOR_BG_CARD
        )
        rb_fast.pack(anchor="w")

        rb_classic = tk.Radiobutton(
            row_algos,
            text="Explicit Factorials (Classic Factorial Formula)",
            variable=self.algo_var,
            value="classic",
            font=FONT_BODY,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD,
            selectcolor=COLOR_BG_CARD_LIGHT,
            activebackground=COLOR_BG_CARD
        )
        rb_classic.pack(anchor="w", pady=(2, 6))

        # Action Buttons Row
        row_actions = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_actions.pack(fill="x", pady=6)

        self.btn_compute = FlatButton(
            row_actions,
            text="COMPUTE PI",
            command=self.start_computation,
            bg=COLOR_GOLD,
            fg="#0F172A",
            hover_bg="#FBBF24",
            hover_fg="#0F172A",
            padx=18,
            pady=8
        )
        self.btn_compute.pack(side="left", padx=(0, 10))

        self.btn_cancel = FlatButton(
            row_actions,
            text="CANCEL",
            command=self.cancel_computation,
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_RED,
            hover_bg="#EF4444",
            hover_fg="white",
            padx=14,
            pady=8
        )
        self.btn_cancel.pack(side="left")

        # Progress Bar & Status
        self.progress_bar = CustomProgressBar(card_calc, fill_color=COLOR_GOLD)
        self.progress_bar.pack(fill="x", pady=(12, 4))

        self.lbl_status = tk.Label(
            card_calc,
            text="Ready to compute Pi digits.",
            font=("Helvetica", 9),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        )
        self.lbl_status.pack(anchor="w")

        # 2. Performance Telemetry Card
        self.card_stats = CardFrame(self.left_col)
        self.card_stats.pack(fill="x", pady=5)

        tk.Label(
            self.card_stats,
            text="BENCHMARK TELEMETRY",
            font=("Helvetica", 10, "bold"),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        ).pack(anchor="w", pady=(0, 6))

        grid_stats = tk.Frame(self.card_stats, bg=COLOR_BG_CARD)
        grid_stats.pack(fill="x")
        grid_stats.columnconfigure(0, weight=1)
        grid_stats.columnconfigure(1, weight=1)

        self.badge_digits = StatBadge(grid_stats, "Digits", "--", value_color=COLOR_GOLD)
        self.badge_digits.grid(row=0, column=0, padx=4, pady=4, sticky="nsew")

        self.badge_time = StatBadge(grid_stats, "Time (s)", "--", value_color=COLOR_CYAN)
        self.badge_time.grid(row=0, column=1, padx=4, pady=4, sticky="nsew")

        self.badge_rate = StatBadge(grid_stats, "Digits / Sec", "--", value_color=COLOR_GREEN)
        self.badge_rate.grid(row=1, column=0, padx=4, pady=4, sticky="nsew")

        self.badge_iters = StatBadge(grid_stats, "Iterations", "--", value_color=COLOR_TEXT_PRIMARY)
        self.badge_iters.grid(row=1, column=1, padx=4, pady=4, sticky="nsew")

        # 3. Export & Utilities Row
        card_export = CardFrame(self.left_col)
        card_export.pack(fill="x", pady=5)

        tk.Label(
            card_export,
            text="DATA EXPORTS & TOOLS",
            font=("Helvetica", 10, "bold"),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        ).pack(anchor="w", pady=(0, 6))

        row_exp = tk.Frame(card_export, bg=COLOR_BG_CARD)
        row_exp.pack(fill="x")

        FlatButton(
            row_exp,
            text="Copy Digits",
            command=self.copy_digits,
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_TEXT_PRIMARY,
            padx=10,
            pady=4,
            font=("Helvetica", 9)
        ).pack(side="left", padx=4)

        FlatButton(
            row_exp,
            text="Save TXT",
            command=self.save_txt,
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_TEXT_PRIMARY,
            padx=10,
            pady=4,
            font=("Helvetica", 9)
        ).pack(side="left", padx=4)

        FlatButton(
            row_exp,
            text="Save JSON",
            command=self.save_json,
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_TEXT_PRIMARY,
            padx=10,
            pady=4,
            font=("Helvetica", 9)
        ).pack(side="left", padx=4)

        FlatButton(
            row_exp,
            text="Draw Turtle Circle",
            command=self.run_turtle_circle,
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_GREEN,
            hover_bg=COLOR_BORDER_FOCUS,
            hover_fg=COLOR_GREEN,
            padx=10,
            pady=4,
            font=("Helvetica", 9, "bold")
        ).pack(side="left", padx=4)

    def _build_right_panel(self):
        # 1. Visual Canvas Card (Two Modes: Pizza Art vs Turtle Simulation)
        self.card_visual = CardFrame(self.right_col)
        self.card_visual.pack(fill="x", pady=(0, 10))

        row_vis_ctrl = tk.Frame(self.card_visual, bg=COLOR_BG_CARD)
        row_vis_ctrl.pack(fill="x", pady=(0, 6))

        tk.Label(
            row_vis_ctrl,
            text="VISUAL DISPLAY (TWO MODES)",
            font=("Helvetica", 10, "bold"),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        ).pack(side="left")

        self.btn_toggle_vis = FlatButton(
            row_vis_ctrl,
            text="Switch to Turtle Canvas",
            command=self._toggle_visual_mode,
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_GOLD,
            padx=8,
            pady=2,
            font=("Helvetica", 9)
        )
        self.btn_toggle_vis.pack(side="right")

        # Container for Image or Turtle Canvas
        self.vis_container = tk.Frame(self.card_visual, width=320, height=220, bg="#0B0F19")
        self.vis_container.pack(fill="both", expand=True)

        self.lbl_pizza_img = tk.Label(self.vis_container, bg="#0B0F19")
        self.lbl_pizza_img.pack(fill="both", expand=True)

        # Embedded Turtle Canvas (switched on demand)
        self.turtle_canvas = tk.Canvas(self.vis_container, width=320, height=220, bg="black", highlightthickness=0)
        self.turtle_screen = None
        self.timmy = None
        self.is_turtle_mode = False

        # 2. Output Stream Card (Strictly Read-Only, No Editing Allowed)
        card_out = CardFrame(self.right_col)
        card_out.pack(fill="both", expand=True)

        row_out_hdr = tk.Frame(card_out, bg=COLOR_BG_CARD)
        row_out_hdr.pack(fill="x", pady=(0, 4))

        tk.Label(
            row_out_hdr,
            text="PI DECIMAL DIGITS (READ ONLY)",
            font=("Helvetica", 10, "bold"),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        ).pack(side="left")

        tk.Label(
            row_out_hdr,
            text="Direct editing is disabled",
            font=("Helvetica", 8, "italic"),
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_BG_CARD
        ).pack(side="right")

        self.txt_output = tk.Text(
            card_out,
            height=12,
            font=FONT_DIGITS,
            bg="#0B0F19",
            fg=COLOR_TEXT_PRIMARY,
            insertbackground="#0B0F19",  # Hides blinking cursor
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            wrap="char",
            cursor="arrow",
            state="disabled"  # User cannot edit!
        )
        scroll = tk.Scrollbar(card_out, command=self.txt_output.yview)
        self.txt_output.config(yscrollcommand=scroll.set)

        scroll.pack(side="right", fill="y")
        self.txt_output.pack(side="left", fill="both", expand=True)

        # Set default text into disabled widget safely
        self.txt_output.tag_configure("gold_pi", foreground=COLOR_GOLD, font=("Courier New", 12, "bold"))
        self._write_output_text("3.14159265358979323846264338327950288419716939937510...")

    def _write_output_text(self, text: str):
        """Safely updates text into the read-only Text widget."""
        self.txt_output.config(state="normal")
        self.txt_output.delete("1.0", "end")
        if text.startswith("3."):
            self.txt_output.insert("1.0", "3.", "gold_pi")
            self.txt_output.insert("end", text[2:])
        else:
            self.txt_output.insert("1.0", text)
        self.txt_output.config(state="disabled")

    def _set_digits(self, val: int):
        self.entry_digits.delete(0, "end")
        self.entry_digits.insert(0, str(val))

    def _load_pizza_image(self):
        img_path = os.path.join(self.assets_dir, "images", "pizza_art.png")
        if os.path.exists(img_path):
            try:
                pil_img = Image.open(img_path)
                pil_img = pil_img.resize((210, 210), Image.Resampling.LANCZOS)
                self.photo_pizza = ImageTk.PhotoImage(pil_img)
                self.lbl_pizza_img.config(image=self.photo_pizza)
            except Exception:
                pass

    def _toggle_visual_mode(self):
        self.is_turtle_mode = not self.is_turtle_mode
        if self.is_turtle_mode:
            self.lbl_pizza_img.pack_forget()
            self.turtle_canvas.pack(fill="both", expand=True)
            self.btn_toggle_vis.config(text="Switch to Pizza Art")
            self._init_turtle()
        else:
            self.turtle_canvas.pack_forget()
            self.lbl_pizza_img.pack(fill="both", expand=True)
            self.btn_toggle_vis.config(text="Switch to Turtle Canvas")

    def _init_turtle(self):
        if self.turtle_screen is None:
            self.turtle_screen = turtle.TurtleScreen(self.turtle_canvas)
            self.turtle_screen.bgcolor("black")
            self.turtle_screen.tracer(0)
            self.timmy = turtle.RawTurtle(self.turtle_screen)
            self.timmy.hideturtle()
            self.timmy.speed(0)

    def run_turtle_circle(self):
        """Draws circle and user's signature message inside embedded Turtle canvas."""
        if not self.is_turtle_mode:
            self._toggle_visual_mode()

        self._init_turtle()
        self.timmy.clear()
        self.timmy.penup()
        self.timmy.goto(0, -75)
        self.timmy.pendown()
        self.timmy.pensize(3)
        self.timmy.pencolor("#F59E0B")  # Gold circle

        # Draw circle of radius 75 (fits cleanly in 220px canvas)
        self.timmy.circle(75)

        # Write user's signature text
        now_year = datetime.datetime.now().year
        self.timmy.penup()
        self.timmy.goto(0, -15)
        self.timmy.pencolor("white")
        self.timmy.write("The [PI]zza is Served", align="center", font=("Arial", 14, "bold"))

        self.timmy.goto(0, -35)
        self.timmy.pencolor("#06B6D4")
        self.timmy.write(f"Happy Pi Day {now_year}", align="center", font=("Arial", 11, "normal"))

        self.turtle_screen.update()

    def start_computation(self):
        if self.is_calculating:
            return

        # Validate digits input & enforce memory safety cap
        raw_val = self.entry_digits.get().strip()
        try:
            digits = int(raw_val)
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive integer.")
            return

        if digits <= 0:
            messagebox.showerror("Invalid Range", "Precision must be at least 1 decimal place.")
            return

        if digits > MAX_SAFE_DIGITS:
            messagebox.showwarning(
                "Memory Safety Protection",
                f"For system memory and performance protection, calculation is capped at {MAX_SAFE_DIGITS:,} decimal places."
            )
            digits = MAX_SAFE_DIGITS
            self._set_digits(digits)

        self.is_calculating = True
        self.cancel_flag = False
        self.btn_compute.set_state("disabled")
        self.lbl_status.config(text=f"Calculating {digits:,} digits of Pi...", fg=COLOR_GOLD)
        self.progress_bar.set_progress(0.05)

        algo_mode = self.algo_var.get()

        thread = threading.Thread(
            target=self._worker_calculate,
            args=(digits, algo_mode),
            daemon=True
        )
        thread.start()

    def cancel_computation(self):
        if self.is_calculating:
            self.cancel_flag = True
            self.lbl_status.config(text="Cancelling calculation...", fg=COLOR_RED)

    def _worker_calculate(self, digits: int, algo_mode: str):
        try:
            def _progress(step: int, total: int, msg: str):
                ratio = step / max(1, total)
                self.after(0, lambda r=ratio, m=msg: self._update_progress_ui(r, m))

            def _cancel():
                return self.cancel_flag

            if algo_mode == "fast":
                pi_str, elapsed, iters = ChudnovskyCalculator.calculate_fast(digits, _progress, _cancel)
                algo_name = "Binary Recurrence"
            else:
                pi_str, elapsed, iters = ChudnovskyCalculator.calculate_classic_factorial(digits, _progress, _cancel)
                algo_name = "Explicit Factorials"

            self.after(0, lambda: self._on_computation_success(pi_str, digits, elapsed, iters, algo_name))

        except InterruptedError:
            self.after(0, self._on_computation_cancelled)
        except Exception as e:
            self.after(0, lambda err=str(e): self._on_computation_error(err))

    def _update_progress_ui(self, ratio: float, msg: str):
        self.progress_bar.set_progress(ratio)
        self.lbl_status.config(text=msg)

    def _on_computation_success(self, pi_str: str, digits: int, elapsed: float, iters: int, algo_name: str):
        self.is_calculating = False
        self.current_pi = pi_str
        self.btn_compute.set_state("normal")
        self.progress_bar.set_progress(1.0)

        rate = digits / max(0.0001, elapsed)
        self.badge_digits.set_value(f"{digits:,}")
        self.badge_time.set_value(f"{elapsed:.4f}s")
        self.badge_rate.set_value(f"{rate:,.0f}")
        self.badge_iters.set_value(str(iters))

        self.lbl_status.config(text=f"Completed {digits:,} digits in {elapsed:.4f}s using {algo_name}.", fg=COLOR_GREEN)

        # Populate output text securely in read-only mode
        self._write_output_text(pi_str)

        # Animate turtle circle if in turtle mode
        if self.is_turtle_mode:
            self.run_turtle_circle()

        # Notify parent app of updated Pi digits
        if self.on_pi_computed:
            self.on_pi_computed(pi_str, digits, elapsed, algo_name)

    def _on_computation_cancelled(self):
        self.is_calculating = False
        self.btn_compute.set_state("normal")
        self.lbl_status.config(text="Calculation cancelled.", fg=COLOR_TEXT_SECONDARY)

    def _on_computation_error(self, err: str):
        self.is_calculating = False
        self.btn_compute.set_state("normal")
        self.lbl_status.config(text=f"Error: {err}", fg=COLOR_RED)
        messagebox.showerror("Calculation Error", err)

    def copy_digits(self):
        if not self.current_pi:
            messagebox.showinfo("Clipboard", "Please compute Pi digits first.")
            return
        self.clipboard_clear()
        self.clipboard_append(self.current_pi)
        messagebox.showinfo("Copied", f"Copied {len(self.current_pi) - 2:,} decimal places of Pi to clipboard.")

    def save_txt(self):
        if not self.current_pi:
            messagebox.showinfo("Export", "Please compute Pi digits first.")
            return
        fpath = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if fpath:
            PiExporter.save_to_text(fpath, self.current_pi, len(self.current_pi) - 2, 0.0, self.algo_var.get())
            messagebox.showinfo("Export Success", f"Saved Pi digits report to:\n{fpath}")

    def save_json(self):
        if not self.current_pi:
            messagebox.showinfo("Export", "Please compute Pi digits first.")
            return
        fpath = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if fpath:
            PiExporter.save_to_json(fpath, self.current_pi, len(self.current_pi) - 2, 0.0, self.algo_var.get())
            messagebox.showinfo("Export Success", f"Saved Pi JSON report to:\n{fpath}")
