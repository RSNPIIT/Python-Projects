"""
tab_pizza.py - Primary "The Accurate Pizza" view with Chudnovsky Engine & Embedded Turtle Canvas.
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
    COLOR_GOLD, COLOR_CYAN, COLOR_GREEN, COLOR_RED, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED, FONT_TITLE, FONT_SUBTITLE,
    FONT_BODY, FONT_BOLD, FONT_DIGITS
)
from .widgets import CardFrame, GlowingButton, StatBadge, CustomProgressBar


class TabPizza(tk.Frame):
    """Main calculation and visualization tab."""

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
        # Configure 2-column grid
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Left Column: Inputs, Controls & Telemetry
        self.left_col = tk.Frame(self, bg=COLOR_BG_ROOT, padx=10, pady=10)
        self.left_col.grid(row=0, column=0, sticky="nsew")

        # Right Column: Visuals & Digit Stream Output
        self.right_col = tk.Frame(self, bg=COLOR_BG_ROOT, padx=10, pady=10)
        self.right_col.grid(row=0, column=1, sticky="nsew")

        self._build_left_panel()
        self._build_right_panel()

    def _build_left_panel(self):
        # 1. Calculation Setup Card
        card_calc = CardFrame(self.left_col)
        card_calc.pack(fill="x", pady=(0, 10))

        lbl_head = tk.Label(card_calc, text="🍕 THE ACCURATE PIZZA // ENGINE", font=FONT_SUBTITLE, fg=COLOR_GOLD, bg=COLOR_BG_CARD)
        lbl_head.pack(anchor="w", pady=(0, 10))

        # Digits input row
        row_inp = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_inp.pack(fill="x", pady=4)

        tk.Label(row_inp, text="Target Digits:", font=FONT_BOLD, fg=COLOR_TEXT_PRIMARY, bg=COLOR_BG_CARD).pack(side="left")
        self.entry_digits = tk.Entry(row_inp, width=10, font=FONT_BOLD, justify="center", bg=COLOR_BG_CARD_LIGHT, fg=COLOR_GOLD, insertbackground="white", highlightthickness=1, highlightbackground=COLOR_BORDER)
        self.entry_digits.insert(0, "500")
        self.entry_digits.pack(side="left", padx=10)

        # Presets Buttons
        row_presets = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_presets.pack(fill="x", pady=(6, 12))
        tk.Label(row_presets, text="Quick Presets:", font=FONT_BODY, fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(side="left")

        for val in [50, 150, 500, 1000, 1500, 5000]:
            btn = tk.Button(
                row_presets,
                text=str(val),
                font=("Helvetica", 9),
                bg=COLOR_BG_CARD_LIGHT,
                fg=COLOR_TEXT_PRIMARY,
                activebackground=COLOR_BORDER,
                relief="flat",
                padx=6,
                pady=1,
                cursor="hand2",
                command=lambda v=val: self._set_digits(v)
            )
            btn.pack(side="left", padx=3)

        # Algorithm Selection Radiobuttons
        self.algo_var = tk.StringVar(value="fast")
        row_algos = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_algos.pack(fill="x", pady=4)

        rb_fast = tk.Radiobutton(
            row_algos,
            text="⚡ Binary Recurrence Chudnovsky (Ultra-Fast)",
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
            text="📜 Classical Explicit Factorials (User's Exact Formula)",
            variable=self.algo_var,
            value="classic",
            font=FONT_BODY,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD,
            selectcolor=COLOR_BG_CARD_LIGHT,
            activebackground=COLOR_BG_CARD
        )
        rb_classic.pack(anchor="w", pady=(2, 8))

        # Action Buttons Row
        row_actions = tk.Frame(card_calc, bg=COLOR_BG_CARD)
        row_actions.pack(fill="x", pady=6)

        self.btn_compute = GlowingButton(row_actions, text="▶ COMPUTE PI DIGITS", command=self.start_computation, bg=COLOR_GOLD, fg="#0F172A", padx=18, pady=8)
        self.btn_compute.pack(side="left", padx=(0, 10))

        self.btn_cancel = GlowingButton(row_actions, text="🛑 CANCEL", command=self.cancel_computation, bg=COLOR_RED, fg="white", hover_bg="#DC2626", padx=14, pady=8)
        self.btn_cancel.pack(side="left")

        # Progress Bar & Status
        self.progress_bar = CustomProgressBar(card_calc, fill_color=COLOR_GOLD)
        self.progress_bar.pack(fill="x", pady=(12, 4))

        self.lbl_status = tk.Label(card_calc, text="Ready to compute Pi digits.", font=("Helvetica", 9), fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD)
        self.lbl_status.pack(anchor="w")

        # 2. Performance Telemetry Card
        self.card_stats = CardFrame(self.left_col)
        self.card_stats.pack(fill="x", pady=5)

        tk.Label(self.card_stats, text="BENCHMARK TELEMETRY", font=("Helvetica", 10, "bold"), fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 6))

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

        tk.Label(card_export, text="DATA EXPORTS & TOOLS", font=("Helvetica", 10, "bold"), fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 6))

        row_exp = tk.Frame(card_export, bg=COLOR_BG_CARD)
        row_exp.pack(fill="x")

        GlowingButton(row_exp, text="📋 Copy", command=self.copy_digits, bg=COLOR_BG_CARD_LIGHT, fg=COLOR_TEXT_PRIMARY, padx=10, pady=4).pack(side="left", padx=4)
        GlowingButton(row_exp, text="💾 Save TXT", command=self.save_txt, bg=COLOR_BG_CARD_LIGHT, fg=COLOR_TEXT_PRIMARY, padx=10, pady=4).pack(side="left", padx=4)
        GlowingButton(row_exp, text="📦 Save JSON", command=self.save_json, bg=COLOR_BG_CARD_LIGHT, fg=COLOR_TEXT_PRIMARY, padx=10, pady=4).pack(side="left", padx=4)
        GlowingButton(row_exp, text="🐢 Timmy Live Turtle", command=self.run_turtle_circle, bg=COLOR_GREEN, fg="#0F172A", hover_bg="#34D399", padx=10, pady=4).pack(side="left", padx=4)

    def _build_right_panel(self):
        # 1. Pizza Visual Display / Turtle Canvas
        self.card_visual = CardFrame(self.right_col)
        self.card_visual.pack(fill="x", pady=(0, 10))

        row_vis_ctrl = tk.Frame(self.card_visual, bg=COLOR_BG_CARD)
        row_vis_ctrl.pack(fill="x", pady=(0, 6))

        tk.Label(row_vis_ctrl, text="VISUAL CANVAS", font=("Helvetica", 10, "bold"), fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(side="left")

        self.btn_toggle_vis = tk.Button(
            row_vis_ctrl,
            text="Switch to Turtle Canvas",
            font=("Helvetica", 9),
            bg=COLOR_BG_CARD_LIGHT,
            fg=COLOR_GOLD,
            relief="flat",
            padx=8,
            pady=1,
            cursor="hand2",
            command=self._toggle_visual_mode
        )
        self.btn_toggle_vis.pack(side="right")

        # Container for either Image or Turtle Canvas
        self.vis_container = tk.Frame(self.card_visual, width=320, height=220, bg="#0B0F19")
        self.vis_container.pack(fill="both", expand=True)

        self.lbl_pizza_img = tk.Label(self.vis_container, bg="#0B0F19")
        self.lbl_pizza_img.pack(fill="both", expand=True)

        # Embedded Turtle canvas (hidden initially until toggled or requested)
        self.turtle_canvas = tk.Canvas(self.vis_container, width=320, height=220, bg="black", highlightthickness=0)
        self.turtle_screen = None
        self.timmy = None
        self.is_turtle_mode = False

        # 2. Output Stream Card
        card_out = CardFrame(self.right_col)
        card_out.pack(fill="both", expand=True)

        tk.Label(card_out, text="COMPUTED PI DIGIT STREAM", font=("Helvetica", 10, "bold"), fg=COLOR_TEXT_SECONDARY, bg=COLOR_BG_CARD).pack(anchor="w", pady=(0, 4))

        self.txt_output = tk.Text(card_out, height=12, font=FONT_DIGITS, bg="#0B0F19", fg=COLOR_TEXT_PRIMARY, insertbackground="white", highlightthickness=1, highlightbackground=COLOR_BORDER, wrap="char")
        scroll = tk.Scrollbar(card_out, command=self.txt_output.yview)
        self.txt_output.config(yscrollcommand=scroll.set)

        scroll.pack(side="right", fill="y")
        self.txt_output.pack(side="left", fill="both", expand=True)

        # Tag formatting for initial digits
        self.txt_output.tag_configure("gold_pi", foreground=COLOR_GOLD, font=("Courier New", 12, "bold"))
        self.txt_output.insert("1.0", "3.1415926535...")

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
            self.timmy = turtle.RawTurtle(self.turtle_screen)
            self.timmy.shape("turtle")
            self.timmy.color("yellow")
            self.timmy.pensize(3)
            self.timmy.hideturtle()
            self.timmy.speed(0)

    def run_turtle_circle(self):
        """Replicates user's original Turtle drawing in the embedded canvas!"""
        if not self.is_turtle_mode:
            self._toggle_visual_mode()

        self._init_turtle()
        self.timmy.clear()
        self.timmy.penup()
        self.timmy.home()
        self.timmy.sety(-75)
        self.timmy.pendown()
        self.timmy.color("yellow")
        self.timmy.circle(75)

        self.timmy.penup()
        self.timmy.home()
        yr = datetime.datetime.now().year
        self.timmy.color("#F59E0B")
        self.timmy.write(f"The [PI]zza is Served!\nHappy Pi Day {yr}", align="center", font=("Arial", 11, "bold"))

    def start_computation(self):
        if self.is_calculating:
            return

        try:
            digits = int(self.entry_digits.get().strip())
            if digits <= 0:
                messagebox.showerror("Invalid Input", "Please enter a positive number of decimal digits.")
                return
            if digits > 50000:
                if not messagebox.askyesno("High Precision Warning", "Calculating over 50,000 digits may take several seconds. Proceed?"):
                    return
        except ValueError:
            messagebox.showerror("Format Error", "Please enter a valid integer for digits.")
            return

        self.is_calculating = True
        self.cancel_flag = False
        self.progress_bar.set_progress(0.0)
        self.btn_compute.config(state="disabled")
        self.lbl_status.config(text="Computing Pi with Chudnovsky algorithm...", fg=COLOR_GOLD)

        # Run computation in background worker thread
        threading.Thread(target=self._worker_thread, args=(digits, self.algo_var.get()), daemon=True).start()

    def cancel_computation(self):
        if self.is_calculating:
            self.cancel_flag = True
            self.lbl_status.config(text="Cancelling calculation...", fg=COLOR_RED)

    def _worker_thread(self, digits: int, algo_mode: str):
        try:
            def _progress(curr, total, msg):
                if total > 0:
                    ratio = curr / total
                    self.after(0, lambda r=ratio, m=msg: self._update_progress_ui(r, m))

            def _cancel():
                return self.cancel_flag

            if algo_mode == "fast":
                pi_str, elapsed, iters = ChudnovskyCalculator.calculate_fast(digits, _progress, _cancel)
                algo_name = "Fast Binary Recurrence"
            else:
                pi_str, elapsed, iters = ChudnovskyCalculator.calculate_classic_factorial(digits, _progress, _cancel)
                algo_name = "Classical Chudnovsky Factorials"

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
        self.btn_compute.config(state="normal")
        self.progress_bar.set_progress(1.0)

        rate = digits / max(0.0001, elapsed)
        self.badge_digits.set_value(f"{digits:,}")
        self.badge_time.set_value(f"{elapsed:.4f}s")
        self.badge_rate.set_value(f"{rate:,.0f}")
        self.badge_iters.set_value(str(iters))

        self.lbl_status.config(text=f"Completed {digits:,} digits in {elapsed:.4f}s using {algo_name}!", fg=COLOR_GREEN)

        # Populate output text
        self.txt_output.delete("1.0", "end")
        self.txt_output.insert("1.0", pi_str[:2], "gold_pi")  # "3."
        self.txt_output.insert("end", pi_str[2:])

        # Animate turtle circle if in turtle mode
        if self.is_turtle_mode:
            self.run_turtle_circle()

        # Notify parent app of updated Pi digits
        if self.on_pi_computed:
            self.on_pi_computed(pi_str, digits, elapsed, algo_name)

    def _on_computation_cancelled(self):
        self.is_calculating = False
        self.btn_compute.config(state="normal")
        self.lbl_status.config(text="Calculation cancelled.", fg=COLOR_TEXT_SECONDARY)

    def _on_computation_error(self, err: str):
        self.is_calculating = False
        self.btn_compute.config(state="normal")
        self.lbl_status.config(text=f"Error: {err}", fg=COLOR_RED)
        messagebox.showerror("Calculation Error", err)

    def copy_digits(self):
        if not self.current_pi:
            messagebox.showinfo("Clipboard", "Please compute Pi digits first.")
            return
        self.clipboard_clear()
        self.clipboard_append(self.current_pi)
        messagebox.showinfo("Copied", f"Copied {len(self.current_pi) - 1:,} digits of Pi to clipboard!")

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
