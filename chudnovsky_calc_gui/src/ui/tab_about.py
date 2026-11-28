"""
tab_about.py - Mathematical Theory, Algorithm Architecture & Author Attribution.
Features Ramanujan/Chudnovsky formula breakdown, visual emblem, and GNU GPL-3 Copyleft.
"""

import os
import tkinter as tk
from PIL import Image, ImageTk

from .theme import (
    COLOR_BG_ROOT, COLOR_BG_CARD, COLOR_BG_CARD_LIGHT, COLOR_BORDER,
    COLOR_GOLD, COLOR_CYAN, COLOR_GREEN, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED, FONT_TITLE, FONT_SUBTITLE,
    FONT_BODY, FONT_BOLD, FONT_DIGITS
)
from .widgets import CardFrame


class TabAbout(tk.Frame):
    """Mathematical theory, algorithmic details, and official IIT Madras author attribution."""

    def __init__(self, parent, assets_dir: str):
        super().__init__(parent, bg=COLOR_BG_ROOT)
        self.assets_dir = assets_dir
        self.emblem_img = None

        self._build_ui()

    def _build_ui(self):
        # Scrollable container for about text & theory
        canvas = tk.Canvas(self, bg=COLOR_BG_ROOT, highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview, bg=COLOR_BG_CARD)
        content_frame = tk.Frame(canvas, bg=COLOR_BG_ROOT, padx=25, pady=20)

        content_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=content_frame, anchor="nw", width=1050)
        canvas.configure(xscrollcommand=None, yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 1. Header Card with Illuminated Emblem
        hdr_card = CardFrame(content_frame)
        hdr_card.pack(fill="x", pady=(0, 15))

        top_row = tk.Frame(hdr_card, bg=COLOR_BG_CARD)
        top_row.pack(fill="x", padx=20, pady=15)

        # Load illuminated Pi emblem if present
        emblem_path = os.path.join(self.assets_dir, "images", "pi_emblem.png")
        if os.path.exists(emblem_path):
            try:
                pil_emb = Image.open(emblem_path).resize((110, 110), Image.Resampling.LANCZOS)
                self.emblem_img = ImageTk.PhotoImage(pil_emb)
                lbl_emb = tk.Label(top_row, image=self.emblem_img, bg=COLOR_BG_CARD)
                lbl_emb.pack(side="left", padx=(0, 20))
            except Exception:
                pass

        info_box = tk.Frame(top_row, bg=COLOR_BG_CARD)
        info_box.pack(side="left", fill="both", expand=True)

        lbl_title = tk.Label(
            info_box,
            text="THE ACCURATE PIZZA // CHUDNOVSKY CALCULATOR",
            font=("Helvetica", 18, "bold"),
            fg=COLOR_GOLD,
            bg=COLOR_BG_CARD
        )
        lbl_title.pack(anchor="w")

        lbl_subtitle = tk.Label(
            info_box,
            text="Arbitrary-Precision Ramanujan-Class Hypergeometric Engine & Analysis Suite",
            font=FONT_SUBTITLE,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD
        )
        lbl_subtitle.pack(anchor="w", pady=(2, 6))

        lbl_desc = tk.Label(
            info_box,
            text=(
                "A desktop mathematical laboratory built to compute π to thousands of exact decimal places\n"
                "in fractions of a second, analyze statistical normality, perform sequence lookups, and simulate geometric limits."
            ),
            font=FONT_BODY,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_BG_CARD,
            justify="left"
        )
        lbl_desc.pack(anchor="w")

        # 2. Mathematical Foundation Card
        theory_card = CardFrame(content_frame)
        theory_card.pack(fill="x", pady=(0, 15))

        lbl_th_head = tk.Label(
            theory_card,
            text="📐 MATHEMATICAL FOUNDATIONS & ALGORITHMIC ARCHITECTURE",
            font=FONT_BOLD,
            fg=COLOR_CYAN,
            bg=COLOR_BG_CARD
        )
        lbl_th_head.pack(anchor="w", padx=20, pady=(15, 10))

        formula_box = tk.Frame(theory_card, bg=COLOR_BG_CARD_LIGHT, padx=15, pady=12, relief="groove", bd=1)
        formula_box.pack(fill="x", padx=20, pady=(0, 12))

        formula_text = (
            "The Chudnovsky Formula (David & Gregory Chudnovsky, 1988):\n\n"
            "   1 / π  =  12 · ∑ [ (-1)^k · (6k)! · (13591409 + 545140134 · k) ]\n"
            "                   --------------------------------------------------\n"
            "                     (3k)! · (k!)^3 · (640320)^(3k + 3/2)\n\n"
            "Properties & Convergence:\n"
            " • Hypergeometric series derived from Ramanujan's class of elliptic modular functions.\n"
            " • Produces ~14.181647462729477 exact decimal digits of π per summation term.\n"
            " • Fast Binary Recurrence eliminates recomputing factorials from scratch (O(N) vs O(N²)).\n"
            " • Constant 640320^3 = 262,537,412,640,768,000 originates from the j-invariant j((1+√-163)/2)."
        )
        lbl_formula = tk.Label(
            formula_box,
            text=formula_text,
            font=FONT_DIGITS,
            fg=COLOR_GOLD,
            bg=COLOR_BG_CARD_LIGHT,
            justify="left"
        )
        lbl_formula.pack(anchor="w")

        # Historical comparison text
        hist_box = tk.Frame(theory_card, bg=COLOR_BG_CARD)
        hist_box.pack(fill="x", padx=20, pady=(0, 15))

        hist_text = (
            "Comparative Historical Perspective:\n"
            " • Archimedes (250 BCE): Inscribed and circumscribed 96-sided polygons (3.1408 < π < 3.1428).\n"
            " • Madhava–Leibniz (1676): π/4 = 1 - 1/3 + 1/5 - 1/7 + ... (Requires 500,000 terms for 5 digits).\n"
            " • Nilakantha (1500 CE): π = 3 + 4/(2·3·4) - 4/(4·5·6) + ... (Faster O(1/k³) convergence).\n"
            " • Ramanujan (1914): Discovered hypergeometric series yielding ~8 digits per term.\n"
            " • Chudnovsky (1988): World record standard used by y-cruncher and supercomputers."
        )
        lbl_hist = tk.Label(
            hist_box,
            text=hist_text,
            font=FONT_BODY,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_BG_CARD,
            justify="left"
        )
        lbl_hist.pack(anchor="w")

        # 3. IIT Madras Attribution & Copyleft Card
        cred_card = CardFrame(content_frame)
        cred_card.pack(fill="x", pady=(0, 15))

        lbl_cred_head = tk.Label(
            cred_card,
            text="🄯 AUTHORSHIP, ACADEMIC ATTRIBUTION & LICENSING",
            font=FONT_BOLD,
            fg=COLOR_GREEN,
            bg=COLOR_BG_CARD
        )
        lbl_cred_head.pack(anchor="w", padx=20, pady=(15, 10))

        cred_inner = tk.Frame(cred_card, bg=COLOR_BG_CARD_LIGHT, padx=18, pady=14, relief="groove", bd=1)
        cred_inner.pack(fill="x", padx=20, pady=(0, 15))

        author_badge = tk.Label(
            cred_inner,
            text="🄯 Ramrup Satpati (RSNPIIT)  |  IIT Madras",
            font=("Helvetica", 14, "bold"),
            fg=COLOR_GOLD,
            bg=COLOR_BG_CARD_LIGHT
        )
        author_badge.pack(anchor="w")

        license_badge = tk.Label(
            cred_inner,
            text="Licensed under GNU General Public License v3.0 (GPL-3.0 Copyleft)",
            font=FONT_BODY,
            fg=COLOR_CYAN,
            bg=COLOR_BG_CARD_LIGHT
        )
        license_badge.pack(anchor="w", pady=(2, 6))

        tagline = tk.Label(
            cred_inner,
            text=(
                "\"The [PI]zza is Served // Happy Pi Day\"\n"
                "Dedicated to precision computational mathematics, open-source scientific tools, and algorithmic curiosity."
            ),
            font=("Helvetica", 11, "italic"),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG_CARD_LIGHT,
            justify="left"
        )
        tagline.pack(anchor="w")
