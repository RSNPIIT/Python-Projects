#!/usr/bin/env python3
"""Generate 10 Publication-Grade 300-DPI IEEE Figures, Graphs & Venn Diagrams."""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Ellipse, FancyBboxPatch, Circle, FancyArrowPatch

OUT_DIR = Path(__file__).resolve().parent / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Clean IEEE publication styling
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif", "Times New Roman", "Georgia"],
    "mathtext.fontset": "stix",
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.9,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.2,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.08,
})

NAVY = "#1B365D"
MAROON = "#8B1E24"
TEAL = "#0F766E"
AMBER = "#B45309"
PURPLE = "#5B21B6"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"


# ---------------------------------------------------------------------------
# FIG 1: Master Complexity Class Venn/Euler Diagram (P, BPP, BQP, NP, PH, QMA, PSPACE)
# ---------------------------------------------------------------------------
def make_fig01_complexity_venn() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    ax.set_xlim(-5.2, 5.2)
    ax.set_ylim(-3.1, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # PSPACE outer container
    pspace = FancyBboxPatch((-4.9, -2.85), 9.8, 5.75, boxstyle="round,pad=0.12,rounding_size=0.45",
                            facecolor="#F1F5F9", edgecolor="#334155", linewidth=1.6)
    ax.add_patch(pspace)
    ax.text(4.55, 2.55, "PSPACE", fontsize=11.5, fontweight="bold", color="#1E293B", ha="right")
    ax.text(4.55, 2.25, "(TQBF, Generalized Chess)", fontsize=7.8, style="italic", color="#475569", ha="right")

    # PH (Polynomial Hierarchy)
    ph = Ellipse((-0.3, 0.10), 7.8, 4.75, facecolor="#EDE9FE", edgecolor=PURPLE, linewidth=1.4, linestyle="--", alpha=0.55)
    ax.add_patch(ph)
    ax.text(-3.75, 2.15, "PH", fontsize=10.5, fontweight="bold", color=PURPLE)
    ax.text(-3.75, 1.85, "(Polynomial Hierarchy)", fontsize=7.5, style="italic", color=PURPLE)

    # QMA (Quantum Merlin-Arthur)
    qma = Ellipse((1.25, -0.15), 5.6, 3.85, facecolor="#CCFBF1", edgecolor=TEAL, linewidth=1.4, linestyle="-.", alpha=0.45)
    ax.add_patch(qma)
    ax.text(3.55, -1.52, "QMA", fontsize=10.5, fontweight="bold", color=TEAL, ha="center")
    ax.text(3.55, -2.06, "(k-Local\nHamiltonian)", fontsize=7.3, style="italic", color=TEAL, ha="center")

    # NP
    np_el = Ellipse((-0.95, 0.25), 5.05, 3.65, facecolor="#FEE2E2", edgecolor=MAROON, linewidth=1.6, alpha=0.58)
    ax.add_patch(np_el)
    ax.text(-2.95, 1.56, "NP", fontsize=11, fontweight="bold", color=MAROON)

    # NP-Complete cap inside NP
    npc = Ellipse((-1.75, 0.98), 2.45, 1.05, facecolor="#FCA5A5", edgecolor=MAROON, linewidth=1.3, alpha=0.68)
    ax.add_patch(npc)
    ax.text(-1.75, 1.12, "NP-Complete", fontsize=8.8, fontweight="bold", color="#7F1D1D", ha="center")
    ax.text(-1.75, 0.80, "(3-SAT, TSP, Clique)", fontsize=7.2, color="#7F1D1D", ha="center")

    # BQP (straddling NP, extending outside PH!)
    bqp = Ellipse((1.15, -0.35), 4.65, 2.55, facecolor="#DBEAFE", edgecolor=NAVY, linewidth=1.9, alpha=0.68)
    ax.add_patch(bqp)
    ax.text(2.35, 0.36, "BQP", fontsize=11.5, fontweight="bold", color=NAVY, ha="center")
    ax.text(2.38, -0.25, "Quantum Simulation\nForrelation (Oracle)", fontsize=7.3, color=NAVY, ha="center")

    # P / BPP core inside intersection of NP and BQP
    p_el = Ellipse((-0.35, -0.78), 2.15, 1.25, facecolor="#FEF3C7", edgecolor=AMBER, linewidth=1.6, alpha=0.92)
    ax.add_patch(p_el)
    ax.text(-0.35, -0.68, "P ≈ BPP", fontsize=9.8, fontweight="bold", color="#78350F", ha="center")
    ax.text(-0.35, -0.98, "(Primality, Sorting)", fontsize=7.1, color="#78350F", ha="center")

    # Highlight NP-Intermediate overlap (Factoring / Discrete Log)
    ax.scatter([0.45], [0.18], s=36, color="#0F172A", zorder=6)
    ax.annotate("Integer Factoring &\nDiscrete Log (NP ∩ BQP)",
                xy=(0.45, 0.18), xytext=(0.15, 2.38),
                fontsize=7.8, fontweight="bold", color="#0F172A", ha="center",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#475569", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#0F172A", lw=1.0, connectionstyle="arc3,rad=-0.12"))

    # Highlight Graph Isomorphism (suspected NP-Intermediate, not known in BQP)
    ax.scatter([-1.75], [-0.15], s=32, color=MAROON, zorder=6)
    ax.annotate("Graph Isomorphism\n(Quasipolynomial)",
                xy=(-1.75, -0.15), xytext=(-3.85, -1.75),
                fontsize=7.4, color=MAROON, ha="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=MAROON, lw=0.7),
                arrowprops=dict(arrowstyle="->", color=MAROON, lw=0.9, connectionstyle="arc3,rad=0.15"))

    ax.set_title("Conjectured Structural Relationships Among P, BPP, BQP, NP, PH, QMA, and PSPACE", pad=8)
    fig.savefig(OUT_DIR / "fig01_complexity_venn.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 2: Asymptotic Scaling Comparison (GNFS vs Shor & Brute Force vs Grover)
# ---------------------------------------------------------------------------
def make_fig02_asymptotic_scaling() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.2))

    # Panel A: Integer Factorization (Bit length n)
    n = np.linspace(128, 4096, 300)
    ln_N = n * np.log(2.0)
    # GNFS: exp((64/9)^(1/3) * (ln N)^(1/3) * (ln ln N)^(2/3))
    c_gnfs = (64.0 / 9.0) ** (1.0 / 3.0)
    log10_gnfs = (c_gnfs * (ln_N ** (1.0 / 3.0)) * (np.log(ln_N) ** (2.0 / 3.0))) / np.log(10.0)
    # Shor's algorithm: O(n^2 log n) gate operations (with realistic fault-tolerant constant ~ 40)
    log10_shor = np.log10(40.0 * (n ** 2) * np.log2(n))

    ax1.plot(n, log10_gnfs, color=MAROON, lw=2.2, label="Classical GNFS: $\\exp(O(n^{1/3} \\log^{2/3} n))$")
    ax1.plot(n, log10_shor, color=NAVY, lw=2.2, linestyle="--", label="Shor's Algorithm (BQP): $O(n^2 \\log n)$")
    ax1.axvline(2048, color=SLATE, ls=":", lw=1.1)
    ax1.text(2110, 31, "RSA-2048\n($\\approx 10^{35}$ vs $10^{9}$ ops)", fontsize=7.6, color="#1E293B",
             bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#CBD5E1", lw=0.7))
    ax1.fill_between(n, log10_shor, log10_gnfs, where=(log10_gnfs > log10_shor), color="#DBEAFE", alpha=0.45)
    ax1.set_title("(a) Integer Factorization Scaling", fontsize=9.8)
    ax1.set_xlabel("Integer Bit-Length $n = \\log_2 N$")
    ax1.set_ylabel("$\\log_{10}(\\mathrm{Elementary\\ Operations})$")
    ax1.grid(True, ls="--", alpha=0.35)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9)

    # Panel B: Unstructured NP Search (Variables m, Search space N = 2^m)
    m = np.linspace(10, 128, 300)
    log10_brute = m * np.log10(2.0)
    log10_grover = 0.5 * m * np.log10(2.0) + np.log10(math.pi / 4.0)
    log10_poly = np.log10(m ** 3)

    ax2.plot(m, log10_brute, color=MAROON, lw=2.1, label="Classical Exhaustive Search: $O(2^m)$")
    ax2.plot(m, log10_grover, color=TEAL, lw=2.1, linestyle="-.", label="Grover's Search (BBBV Bound): $\\Theta(2^{m/2})$")
    ax2.plot(m, log10_poly, color=AMBER, lw=1.9, linestyle=":", label="Polynomial Tractability (P): $O(m^3)$")
    ax2.fill_between(m, log10_grover, log10_brute, color="#CCFBF1", alpha=0.4)
    ax2.annotate("Still Exponential!\n(Does not collapse NP)", xy=(102, 102 * 0.5 * math.log10(2.0)), xytext=(64, 8.5),
                 fontsize=7.5, fontweight="bold", color=TEAL,
                 bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=TEAL, lw=0.75),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.0))
    ax2.set_title("(b) Unstructured NP-Complete Search", fontsize=9.8)
    ax2.set_xlabel("Input Variables $m$ ($N = 2^m$)")
    ax2.set_ylabel("$\\log_{10}(\\mathrm{Oracle\\ Queries})$")
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9)

    fig.tight_layout(w_pad=1.8)
    fig.savefig(OUT_DIR / "fig02_asymptotic_scaling.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 3 (Venn Diagram 2): Four Plausible Structural Worlds of P, NP, and BQP
# ---------------------------------------------------------------------------
def make_fig03_bqp_np_scenarios() -> None:
    fig, axes = plt.subplots(2, 2, figsize=(7.6, 5.3))
    titles = [
        r"(a) Consensus World" + "\n" + r"$\mathrm{P} \subset \mathrm{BQP},\ \mathrm{BQP} \not\subset \mathrm{NP},\ \mathrm{NP} \not\subset \mathrm{BQP}$",
        r"(b) Collapse World" + "\n" + r"$\mathrm{P} = \mathrm{NP} \subseteq \mathrm{BQP}$ (Unlikely)",
        r"(c) Quantum-Dominated NP" + "\n" + r"$\mathrm{P} \subset \mathrm{NP} \subseteq \mathrm{BQP}$ (Implausible)",
        r"(d) Classical–Quantum Equivalence" + "\n" + r"$\mathrm{P} = \mathrm{BPP} = \mathrm{BQP} \subset \mathrm{NP}$",
    ]

    for idx, ax in enumerate(axes.flat):
        ax.set_xlim(-3.2, 3.2)
        ax.set_ylim(-2.1, 2.1)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(titles[idx], fontsize=8.4, fontweight="bold", pad=5)

        frame = FancyBboxPatch((-3.05, -1.95), 6.1, 3.9, boxstyle="round,pad=0.05,rounding_size=0.25",
                               fc="#FAFAFA", ec="#CBD5E1", lw=1.0)
        ax.add_patch(frame)

        if idx == 0:
            ax.add_patch(Ellipse((-0.75, 0.15), 3.3, 2.7, fc="#FEE2E2", ec=MAROON, lw=1.5, alpha=0.65))
            ax.add_patch(Ellipse((0.85, -0.15), 3.2, 2.4, fc="#DBEAFE", ec=NAVY, lw=1.6, alpha=0.65))
            ax.add_patch(Ellipse((0.0, -0.45), 1.35, 0.95, fc="#FEF3C7", ec=AMBER, lw=1.4, alpha=0.95))
            ax.text(-1.55, 0.85, "NP-C", fontsize=8.2, fontweight="bold", color=MAROON, ha="center")
            ax.text(1.55, -0.15, "BQP \\ NP", fontsize=8.0, fontweight="bold", color=NAVY, ha="center")
            ax.text(0.0, -0.45, "P", fontsize=9.0, fontweight="bold", color="#78350F", ha="center", va="center")
            ax.text(0.05, 0.48, "Factoring", fontsize=7.2, style="italic", color="#0F172A", ha="center")
        elif idx == 1:
            ax.add_patch(Ellipse((0.0, 0.0), 4.4, 2.8, fc="#DBEAFE", ec=NAVY, lw=1.6, alpha=0.65))
            ax.add_patch(Ellipse((-0.3, -0.1), 2.3, 1.5, fc="#FEF3C7", ec=MAROON, lw=1.6, alpha=0.9))
            ax.text(-0.3, -0.1, "P = NP", fontsize=9.5, fontweight="bold", color=MAROON, ha="center", va="center")
            ax.text(1.4, 0.78, "BQP", fontsize=9.0, fontweight="bold", color=NAVY, ha="center")
        elif idx == 2:
            ax.add_patch(Ellipse((0.0, 0.0), 5.0, 3.1, fc="#DBEAFE", ec=NAVY, lw=1.6, alpha=0.6))
            ax.add_patch(Ellipse((-0.35, -0.05), 3.45, 2.25, fc="#FEE2E2", ec=MAROON, lw=1.5, alpha=0.72))
            ax.add_patch(Ellipse((-0.45, -0.42), 1.40, 0.92, fc="#FEF3C7", ec=AMBER, lw=1.4, alpha=0.95))
            ax.text(1.88, 0.88, "BQP", fontsize=8.8, fontweight="bold", color=NAVY, ha="center")
            ax.text(-0.35, 0.52, "NP (All Tractable)", fontsize=7.4, fontweight="bold", color=MAROON, ha="center")
            ax.text(-0.45, -0.42, "P", fontsize=9.0, fontweight="bold", color="#78350F", ha="center", va="center")
        else:
            ax.add_patch(Ellipse((0.0, 0.05), 4.5, 2.9, fc="#FEE2E2", ec=MAROON, lw=1.6, alpha=0.6))
            ax.add_patch(Ellipse((0.0, -0.35), 2.65, 1.35, fc="#FEF3C7", ec=NAVY, lw=1.6, alpha=0.92))
            ax.text(0.0, 0.88, "NP \\ P", fontsize=8.8, fontweight="bold", color=MAROON, ha="center")
            ax.text(0.0, -0.35, "P = BPP = BQP", fontsize=8.4, fontweight="bold", color=NAVY, ha="center", va="center")

    fig.suptitle("Four Hypothetical Structural Scenarios Relating P, NP, and BQP", fontsize=11, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.95], w_pad=2.2, h_pad=1.5)
    fig.savefig(OUT_DIR / "fig03_bqp_np_scenarios.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 4: Quantum Circuit Diagram for Shor's Period-Finding & QFT
# ---------------------------------------------------------------------------
def make_fig04_shor_qft_circuit() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(-0.3, 4.3)
    ax.axis("off")

    wires_y = [3.6, 2.8, 2.0, 0.8]
    labels = [r"$|0\rangle_{q_0}$", r"$|0\rangle_{q_1}$", r"$|0\rangle_{q_{t-1}}$", r"$|1\rangle_{\mathrm{work}}$"]

    for y, lbl in zip(wires_y, labels):
        ax.plot([1.05, 11.4], [y, y], color="#1E293B", lw=1.25, zorder=1)
        ax.text(0.95, y, lbl, fontsize=9.2, ha="right", va="center", color="#0F172A")

    # Dots between q1 and q_{t-1}
    ax.text(0.55, 2.42, r"$\vdots$", fontsize=11, ha="center", va="center")
    ax.text(1.75, 2.42, r"$\vdots$", fontsize=11, ha="center", va="center")

    # Hadamard gates on counting register
    for y in wires_y[:3]:
        box = FancyBboxPatch((1.55, y - 0.24), 0.48, 0.48, boxstyle="round,pad=0.02,rounding_size=0.06",
                             fc="#DBEAFE", ec=NAVY, lw=1.3, zorder=3)
        ax.add_patch(box)
        ax.text(1.79, y, "$H$", fontsize=9.5, fontweight="bold", ha="center", va="center", color=NAVY, zorder=4)

    # Controlled Modular Exponentiation U^{2^j}
    ux_list = [3.0, 4.35, 5.85]
    u_labels = [r"$U^{2^0}$", r"$U^{2^1}$", r"$U^{2^{t-1}}$"]
    for x, y_ctrl, ulbl in zip(ux_list, wires_y[:3], u_labels):
        ax.plot([x, x], [y_ctrl, 0.8], color=MAROON, lw=1.35, zorder=2)
        ax.scatter([x], [y_ctrl], s=36, color=MAROON, zorder=4)
        ubox = FancyBboxPatch((x - 0.42, 0.48), 0.84, 0.64, boxstyle="round,pad=0.02,rounding_size=0.08",
                              fc="#FEE2E2", ec=MAROON, lw=1.35, zorder=3)
        ax.add_patch(ubox)
        ax.text(x, 0.80, ulbl, fontsize=8.8, fontweight="bold", ha="center", va="center", color=MAROON, zorder=4)

    ax.text(5.1, 1.45, r"$\cdots$", fontsize=12, ha="center", va="center", color=MAROON)

    # Inverse QFT block spanning counting register
    qft = FancyBboxPatch((7.15, 1.70), 1.75, 2.20, boxstyle="round,pad=0.03,rounding_size=0.10",
                         fc="#CCFBF1", ec=TEAL, lw=1.6, zorder=3)
    ax.add_patch(qft)
    ax.text(8.025, 2.80, r"$\mathrm{QFT}^\dagger$" + "\n(Inverse\nFourier)", fontsize=9.2, fontweight="bold",
            ha="center", va="center", color=TEAL, zorder=4)

    # Measurement meters on top 3 wires
    for y in wires_y[:3]:
        mbox = FancyBboxPatch((9.55, y - 0.24), 0.56, 0.48, boxstyle="round,pad=0.02,rounding_size=0.06",
                              fc="#FEF3C7", ec=AMBER, lw=1.3, zorder=3)
        ax.add_patch(mbox)
        arc = patches.Arc((9.83, y - 0.08), 0.34, 0.30, angle=0, theta1=0, theta2=180, color=AMBER, lw=1.2, zorder=4)
        ax.add_patch(arc)
        ax.annotate("", xy=(9.98, y + 0.14), xytext=(9.83, y - 0.08),
                    arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.1), zorder=5)

    # Classical post-processing block
    post = FancyBboxPatch((10.55, 1.75), 1.45, 2.10, boxstyle="round,pad=0.03,rounding_size=0.10",
                          fc="#F1F5F9", ec=SLATE, lw=1.3, zorder=3)
    ax.add_patch(post)
    ax.text(11.275, 2.80, "Continued\nFractions\n$\\rightarrow r$\n$\\gcd(a^{r/2}\\!\\pm\\!1,N)$",
            fontsize=7.6, ha="center", va="center", color="#0F172A", zorder=4)

    # Stage annotations along bottom
    ax.text(1.8, 0.05, "1. Uniform\nSuperposition", fontsize=7.6, ha="center", color=NAVY)
    ax.text(4.45, 0.05, r"2. Modular Exp: $a^x\ \mathrm{mod}\ N$", fontsize=7.6, ha="center", color=MAROON)
    ax.text(8.02, 0.05, "3. Period Interference", fontsize=7.6, ha="center", color=TEAL)
    ax.text(11.27, 0.05, "4. Classical P", fontsize=7.6, ha="center", color=SLATE)

    ax.set_title("Quantum Circuit Architecture of Shor's Period-Finding Algorithm ($O(n^2 \\log n)$ Gates)", pad=6)
    fig.savefig(OUT_DIR / "fig04_shor_qft_circuit.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 5: Grover's Geometric Rotation & Success Probability Oscillation
# ---------------------------------------------------------------------------
def make_fig05_grover_amplitude() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.3, 3.1))

    # Panel A: 2D Hilbert Subspace Rotation
    ax1.set_xlim(-0.25, 1.35)
    ax1.set_ylim(-0.25, 1.35)
    ax1.set_aspect("equal")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_position("zero")
    ax1.spines["bottom"].set_position("zero")
    ax1.set_xticks([])
    ax1.set_yticks([])

    arc = patches.Arc((0, 0), 2.0, 2.0, theta1=0, theta2=90, color="#CBD5E1", lw=1.2, ls="--")
    ax1.add_patch(arc)
    ax1.text(1.18, -0.06, r"$|\alpha\rangle$ (Non-sol.)", fontsize=8.2, ha="center", color=SLATE)
    ax1.text(0.05, 1.24, r"$|\beta\rangle$ (Marked)", fontsize=8.2, ha="left", color=MAROON, fontweight="bold")

    theta = 0.24
    for k, (ang, col, lbl) in enumerate([
        (theta, NAVY, r"$|\psi_0\rangle$"),
        (3 * theta, TEAL, r"$G|\psi_0\rangle$"),
        (5 * theta, MAROON, r"$G^2|\psi_0\rangle$"),
    ]):
        x, y = math.cos(ang), math.sin(ang)
        ax1.annotate("", xy=(x, y), xytext=(0, 0),
                     arrowprops=dict(arrowstyle="->", color=col, lw=2.0))
        ax1.text(x * 1.12, y * 1.08, lbl, fontsize=8.5, fontweight="bold", color=col, ha="center")

    # Angle arc annotation
    a1 = patches.Arc((0, 0), 0.72, 0.72, theta1=math.degrees(theta), theta2=math.degrees(3 * theta), color=AMBER, lw=1.5)
    ax1.add_patch(a1)
    ax1.text(0.45, 0.27, r"$2\theta$", fontsize=8.5, color=AMBER, fontweight="bold")
    ax1.set_title("(a) Grover Rotation in 2D Subspace", fontsize=9.5, pad=6)

    # Panel B: Success Probability P(k) = sin^2((2k+1)*theta) for N = 256 (M = 1)
    N = 256
    th = math.asin(1.0 / math.sqrt(N))
    k = np.arange(0, 32)
    prob = np.sin((2 * k + 1) * th) ** 2
    k_opt = int(np.argmax(prob))  # Exact optimum: k* = 12, P = 0.99995

    ax2.plot(k, prob, color=NAVY, lw=2.0, marker="o", markersize=3.2, label="$N=256,\\ M=1$")
    ax2.axvline(k_opt, color=MAROON, ls="--", lw=1.2)
    ax2.scatter([k_opt], [prob[k_opt]], color=MAROON, s=48, zorder=5)
    ax2.annotate(f"Optimal $k^* = {k_opt}$\n$P \\approx 0.9999$",
                 xy=(k_opt, prob[k_opt]), xytext=(k_opt + 3.6, 0.78),
                 fontsize=7.6, color=MAROON, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=MAROON, lw=0.75),
                 arrowprops=dict(arrowstyle="->", color=MAROON, lw=1.0))
    ax2.set_title("(b) Amplitude Amplification Oscillation", fontsize=9.5, pad=6)
    ax2.set_xlabel("Grover Iterations $k$")
    ax2.set_ylabel("Measurement Probability $P(\\mathrm{marked})$")
    ax2.set_ylim(-0.04, 1.12)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="lower right", frameon=True, facecolor="white")

    fig.tight_layout(w_pad=1.6)
    fig.savefig(OUT_DIR / "fig05_grover_amplitude.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 6: Query Complexity & Oracle Separation Landscape (Legend cleanly ABOVE!)
# ---------------------------------------------------------------------------
def make_fig06_query_complexity() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 3.6))

    problems = [
        "Deutsch–Jozsa\n(Deterministic vs BQP)",
        "Bernstein–Vazirani\n(Hidden String)",
        "Simon's Problem\n(XOR Period)",
        "Forrelation\n(BQP vs PH, Raz–Tal)",
        "Grover Search\n(Unstructured NP)",
        "Parity / Majority\n(Total Boolean Fn.)",
    ]
    classical_log10 = [5.72, 1.30, 3.01, 3.01, 6.02, 6.02]
    quantum_log10 = [0.00, 0.00, 1.30, 0.00, 3.01, 5.72]

    y = np.arange(len(problems))
    h = 0.35

    ax.barh(y + h / 2, classical_log10, height=h, color=MAROON, alpha=0.86, label="Classical Randomized / Deterministic ($\\log_{10}$)")
    ax.barh(y - h / 2, quantum_log10, height=h, color=NAVY, alpha=0.90, label="Quantum BQP Queries ($\\log_{10}$)")

    for i in range(len(problems)):
        gap = classical_log10[i] - quantum_log10[i]
        tag = "Exp. Gap" if gap > 2.8 and i < 4 else ("Poly. (Quadratic)" if i == 4 else ("Constant (2x)" if i == 5 else ("Exp. Gap" if i == 2 else "Linear vs. 1")))
        ax.text(max(classical_log10[i], quantum_log10[i]) + 0.14, y[i], tag,
                va="center", fontsize=7.6, fontweight="bold", color="#1E293B")

    ax.set_yticks(y)
    ax.set_yticklabels(problems, fontsize=8.1)
    ax.invert_yaxis()
    ax.set_xlabel("$\\log_{10}(\\mathrm{Query\\ Complexity})$ at $n = 20$ ($N = 2^{20}$)")
    ax.set_xlim(0, 7.65)
    ax.grid(True, axis="x", ls="--", alpha=0.35)
    # Place legend cleanly ABOVE the axes so it never touches any bar or label!
    ax.legend(bbox_to_anchor=(0.5, 1.02), loc="lower center", ncol=2, frameon=True, facecolor="white", fontsize=8.0)
    ax.set_title("Classical vs. Quantum Query Complexity Across Structured and Unstructured Oracles", pad=26, fontsize=10.5)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig06_query_complexity_landscape.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 7: NISQ vs Fault-Tolerant Quantum Computing (FTQC) Hardware Roadmap
# ---------------------------------------------------------------------------
def make_fig07_nisq_ftqc_roadmap() -> None:
    fig, ax = plt.subplots(figsize=(7.5, 3.8))

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(20, 6e7)
    ax.set_ylim(1e-5, 1e-1)
    ax.invert_yaxis()

    ax.axhspan(1e-2, 1e-1, color="#FEE2E2", alpha=0.45)
    ax.axhspan(1e-3, 1e-2, color="#FEF3C7", alpha=0.38)
    ax.axhspan(1e-5, 1e-3, color="#DCFCE7", alpha=0.35)

    ax.axhline(1e-2, color=MAROON, ls="--", lw=1.35)
    # Place threshold label cleanly in right-middle open space (zero overlap with left milestones!)
    ax.text(8e4, 8.2e-3, "Surface Code Fault-Tolerance Threshold ($p_{\\mathrm{th}} \\approx 1\\%$)",
            fontsize=7.8, fontweight="bold", color=MAROON, ha="center")

    # Carefully spaced non-overlapping callouts!
    milestones = [
        (53, 6.2e-3, "Sycamore (2019)\nRCS Demo", NAVY, (53, 3.6e-2)),
        (105, 3.0e-3, "Willow (2024)\nBelow-Threshold QEC", TEAL, (180, 2.8e-4)),
        (1000, 1.5e-3, "Early Logical\n(~10 Logical Qubits)", PURPLE, (5500, 5.2e-4)),
        (1e5, 5e-4, "Quantum Chemistry\n(FeMoCo / QPE)", AMBER, (1.4e5, 9.0e-5)),
        (2e7, 1e-3, "Shor RSA-2048\n(~20M Phys. Qubits)", MAROON, (3.2e6, 2.2e-4)),
    ]
    for q, err, lbl, col, (tx, ty) in milestones:
        ax.scatter([q], [err], s=62, color=col, edgecolor="white", linewidth=1.0, zorder=6)
        ax.annotate(lbl, xy=(q, err), xytext=(tx, ty),
                    fontsize=7.4, fontweight="bold", color=col, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=col, lw=0.8),
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.0, shrinkA=4, shrinkB=4))

    # Clean regime headers with zero collision
    ax.text(2.5e6, 4.6e-2, "NISQ Regime (No QEC)", fontsize=8.4, fontweight="bold", color="#991B1B", ha="center")
    ax.text(2.5e6, 3.2e-3, "Transitional QEC Era", fontsize=8.4, fontweight="bold", color="#92400E", ha="center")
    ax.text(6.5e3, 2.4e-5, "Fault-Tolerant BQP Regime (Scalable Logical Qubits)", fontsize=8.4, fontweight="bold", color="#166534", ha="center")

    ax.set_xlabel("Number of Physical Qubits (Log Scale)")
    ax.set_ylabel("Physical 2-Qubit Error Rate $p$")
    ax.set_title("Hardware Engineering Trajectory from NISQ Processors to Fault-Tolerant BQP Regimes", pad=12, fontsize=10.2)
    ax.grid(True, which="both", ls=":", alpha=0.35)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig07_nisq_vs_ftqc_roadmap.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 8: Surface Code Logical Error Rate vs Physical Error Rate (Threshold)
# ---------------------------------------------------------------------------
def make_fig08_qec_threshold() -> None:
    fig, ax = plt.subplots(figsize=(6.8, 3.2))

    p = np.logspace(-3.3, -1.6, 200)
    p_th = 0.01  # 1% surface code threshold
    distances = [3, 5, 9, 17, 25]
    colors = [SLATE, AMBER, TEAL, NAVY, PURPLE]

    for d, col in zip(distances, colors):
        # Standard surface code scaling: p_L ~ 0.1 * (p / p_th)^((d+1)/2)
        p_L = np.clip(0.10 * ((p / p_th) ** ((d + 1) / 2.0)), 1e-15, 0.5)
        ax.plot(p * 100.0, p_L, color=col, lw=2.0, label=f"Code Distance $d = {d}$ ($2d^2 \\approx {2*d*d}$ phys. qubits)")

    ax.axvline(p_th * 100.0, color=MAROON, ls="--", lw=1.4)
    ax.scatter([1.0], [0.10], s=55, color=MAROON, zorder=6)
    ax.annotate("Threshold Crossing\n$p_{\\mathrm{th}} \\approx 1.0\\%$",
                xy=(1.0, 0.10), xytext=(1.25, 1e-3),
                fontsize=8.0, fontweight="bold", color=MAROON,
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=MAROON, lw=0.8),
                arrowprops=dict(arrowstyle="->", color=MAROON, lw=1.0))

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.05, 2.5)
    ax.set_ylim(1e-13, 0.6)
    ax.set_xlabel("Physical Two-Qubit Gate Error Rate $p$ (%)")
    ax.set_ylabel("Logical Error Rate per Cycle $p_L$")
    ax.set_title("Exponential Error Suppression Below the Surface Code Fault-Tolerance Threshold", pad=7)
    ax.grid(True, which="both", ls=":", alpha=0.35)
    ax.legend(loc="lower right", fontsize=7.6, frameon=True, facecolor="white")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig08_quantum_error_threshold.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 9: Post-Quantum Cryptographic Security Bit-Strength Impact
# ---------------------------------------------------------------------------
def make_fig09_crypto_impact() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.25))

    schemes = [
        "RSA-2048\n(Factoring)",
        "ECC P-256\n(ECDLP)",
        "AES-128\n(Symmetric)",
        "AES-256\n(Symmetric)",
        "ML-KEM-768\n(Lattice LWE)",
        "ML-DSA-65\n(Lattice Dilithium)",
    ]
    classical_bits = [112, 128, 128, 256, 192, 192]
    quantum_bits = [0, 0, 64, 128, 175, 174]

    x = np.arange(len(schemes))
    w = 0.36

    b1 = ax.bar(x - w / 2, classical_bits, width=w, color=NAVY, alpha=0.90, label="Best-Known Classical Security (Bits)")
    b2 = ax.bar(x + w / 2, quantum_bits, width=w, color=TEAL, alpha=0.90, label="Effective Post-Quantum Security (Bits)")

    # Mark broken schemes cleanly centered in the empty right-hand slot (zero touch with navy bar!)
    for idx in (0, 1):
        ax.text(x[idx] + w * 0.56, 12, "BROKEN\n(Shor)", ha="center", va="bottom",
                fontsize=6.9, fontweight="bold", color=MAROON,
                bbox=dict(boxstyle="round,pad=0.16", fc="#FEF2F2", ec=MAROON, lw=0.6))

    ax.axhline(128, color=AMBER, ls="--", lw=1.25)
    ax.text(2.0, 152, "NIST 128-bit Floor", fontsize=7.5, fontweight="bold", color=AMBER, ha="center",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=AMBER, lw=0.7))

    for rect in b1:
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width() / 2, h + 4, f"{int(h)}", ha="center", va="bottom", fontsize=7.5, color=NAVY)
    for idx, rect in enumerate(b2):
        h = rect.get_height()
        if idx >= 2:
            ax.text(rect.get_x() + rect.get_width() / 2, h + 4, f"{int(h)}", ha="center", va="bottom", fontsize=7.5, color=TEAL)

    ax.set_xticks(x)
    ax.set_xticklabels(schemes, fontsize=8.0)
    ax.set_ylabel("Effective Security Level (Bits)")
    ax.set_ylim(0, 290)
    ax.grid(True, axis="y", ls="--", alpha=0.35)
    ax.legend(loc="upper left", frameon=True, facecolor="white")
    ax.set_title("Impact of BQP Algorithms (Shor & Grover) on Classical vs. NIST Post-Quantum Cryptography", pad=7)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig09_crypto_migration_impact.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 10: 2D Tractability Frontier Map (Algebraic Structure vs Problem Scale)
# ---------------------------------------------------------------------------
def make_fig10_tractability_frontier() -> None:
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 6.3)

    # Classical P zone
    ax.add_patch(FancyBboxPatch((0.2, 0.2), 3.25, 5.8, boxstyle="round,pad=0.05,rounding_size=0.25",
                                fc="#FEF3C7", ec=AMBER, lw=1.3, alpha=0.75))
    ax.text(1.82, 5.48, "Classical Tractable\nZone (P / BPP)", ha="center", fontsize=8.3, fontweight="bold", color="#78350F")
    ax.text(1.82, 1.35, "Sorting, Linear\nProgramming, Primality,\nShortest Paths", ha="center", fontsize=7.2, color="#78350F")

    # Quantum BQP Advantage Zone
    ax.add_patch(FancyBboxPatch((3.75, 3.20), 6.40, 2.80, boxstyle="round,pad=0.05,rounding_size=0.25",
                                fc="#DBEAFE", ec=NAVY, lw=1.7, alpha=0.80))
    ax.text(6.95, 5.54, "Redefined Tractability: Provable BQP Advantage", ha="center", fontsize=8.5, fontweight="bold", color=NAVY)
    ax.text(6.95, 4.22, "• Integer Factoring & Discrete Log (Abelian HSP)\n• Quantum Many-Body Hamiltonian Simulation\n• Structured Linear Systems (HHL)\n• Forrelation & Structured Sampling",
            ha="center", va="center", fontsize=7.3, color="#0F172A")

    # Heuristic NISQ / Polynomial Speedup Zone
    ax.add_patch(FancyBboxPatch((3.75, 1.72), 6.40, 1.28, boxstyle="round,pad=0.05,rounding_size=0.25",
                                fc="#CCFBF1", ec=TEAL, lw=1.3, ls="--", alpha=0.72))
    ax.text(6.95, 2.60, "Polynomial / Heuristic Zone (Grover, QAOA, Annealing)", ha="center", fontsize=8.0, fontweight="bold", color=TEAL)
    ax.text(6.95, 2.04, "Quadratic speedups & heuristics (No NP-Complete collapse)", ha="center", fontsize=7.2, color="#115E59")

    # Intractable Wall (text comfortably inside box!)
    ax.add_patch(FancyBboxPatch((3.75, 0.2), 6.40, 1.32, boxstyle="round,pad=0.05,rounding_size=0.25",
                                fc="#FEE2E2", ec=MAROON, lw=1.5, alpha=0.80))
    ax.text(6.95, 1.12, "Intractability Wall (NP-Complete & QMA-Complete)", ha="center", fontsize=7.6, fontweight="bold", color=MAROON)
    ax.text(6.95, 0.56, "Worst-case 3-SAT, TSP, k-Local Hamiltonian, Lattice LWE/SVP", ha="center", fontsize=7.1, color="#7F1D1D")

    ax.set_xticks([1.82, 5.35, 8.75])
    ax.set_xticklabels(["Small / Poly-Time\nScale", "Intermediate\nScale", "Asymptotic Large\nInput Scale ($n \\to \\infty$)"], fontsize=7.8)
    ax.set_yticks([0.85, 2.35, 4.60])
    ax.set_yticklabels(["Unstructured /\nGeneric", "Partial\nStructure", "High Algebraic /\nPhysical Structure"], fontsize=7.8)
    ax.set_xlabel("Computational Scale and Asymptotic Regime", fontsize=9.0)
    ax.set_ylabel("Exploitable Mathematical / Physical Structure", fontsize=8.6)
    ax.set_title("The Redefined Tractability Frontier: Quantum Interference vs. Classical Intractability", fontsize=10.2, pad=8)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig10_tractability_frontier.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 11 (Venn Diagram 3): Interactive & Zero-Knowledge Quantum Complexity Venn
# ---------------------------------------------------------------------------
def make_fig11_quantum_interactive_venn() -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.set_xlim(-5.3, 5.3)
    ax.set_ylim(-3.2, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # Outer QIP = IP = PSPACE
    outer = FancyBboxPatch((-5.05, -2.95), 10.1, 5.95, boxstyle="round,pad=0.10,rounding_size=0.42",
                           fc="#F1F5F9", ec="#1E293B", lw=1.6)
    ax.add_patch(outer)
    ax.text(4.75, 2.58, "QIP = IP = PSPACE", fontsize=10.8, fontweight="bold", color="#1E293B", ha="right")
    ax.text(4.75, 2.24, "(3-Message Quantum Interactive Proofs)", fontsize=7.5, style="italic", color=SLATE, ha="right")

    # QMA(2) outer ellipse raised cleanly above bottom note
    qma2 = Ellipse((0.25, 0.12), 8.2, 4.15, fc="#EDE9FE", ec=PURPLE, lw=1.4, ls="--", alpha=0.52)
    ax.add_patch(qma2)
    ax.text(-4.72, 2.38, "QMA(2)", fontsize=9.8, fontweight="bold", color=PURPLE)
    ax.text(-4.72, 2.06, "(Unentangled Provers)", fontsize=7.2, style="italic", color=PURPLE)

    # QMA
    qma = Ellipse((0.35, 0.02), 6.5, 3.45, fc="#CCFBF1", ec=TEAL, lw=1.6, alpha=0.55)
    ax.add_patch(qma)
    ax.text(2.65, 1.24, "QMA", fontsize=10.2, fontweight="bold", color=TEAL, ha="center")
    ax.text(2.65, 0.88, "(Quantum Witness)", fontsize=7.1, style="italic", color=TEAL, ha="center")

    # AM & SZK
    am = Ellipse((-1.15, 0.08), 4.35, 2.90, fc="#FEE2E2", ec=MAROON, lw=1.4, alpha=0.55)
    ax.add_patch(am)
    ax.text(-2.78, 1.05, "AM", fontsize=9.6, fontweight="bold", color=MAROON, ha="center")

    szk = Ellipse((-1.32, -0.22), 2.85, 1.85, fc="#FFEDD5", ec=AMBER, lw=1.3, ls="-.", alpha=0.68)
    ax.add_patch(szk)
    ax.text(-2.08, 0.18, "SZK", fontsize=9.0, fontweight="bold", color=AMBER, ha="center")
    ax.text(-2.08, -0.34, "(Graph\nNon-Iso.)", fontsize=6.9, color=AMBER, ha="center")

    # QCMA
    qcma = Ellipse((0.85, -0.18), 4.25, 2.25, fc="#DBEAFE", ec=NAVY, lw=1.5, ls="--", alpha=0.55)
    ax.add_patch(qcma)
    ax.text(2.26, 0.16, "QCMA", fontsize=9.2, fontweight="bold", color=NAVY, ha="center")
    ax.text(2.26, -0.38, "(Classical\nWitness)", fontsize=6.9, color=NAVY, ha="center")

    # BQP inside QCMA
    bqp = Ellipse((0.30, -0.36), 2.50, 1.48, fc="#BFDBFE", ec=NAVY, lw=1.8, alpha=0.82)
    ax.add_patch(bqp)
    ax.text(0.88, -0.36, "BQP", fontsize=9.6, fontweight="bold", color=NAVY, ha="center", va="center")

    # P core
    p_core = Ellipse((-0.38, -0.48), 1.20, 0.80, fc="#FEF3C7", ec=AMBER, lw=1.5, alpha=0.95)
    ax.add_patch(p_core)
    ax.text(-0.38, -0.48, "P", fontsize=9.4, fontweight="bold", color="#78350F", ha="center", va="center")

    # Clean non-overlapping footnote safely inside outer box!
    ax.text(0.0, -2.55, "Note: Multi-prover entangled proofs transcend PSPACE entirely (MIP* = RE, undecidable).",
            fontsize=7.3, style="italic", fontweight="bold", color="#7F1D1D", ha="center")

    ax.set_title("Quantum Interactive Proof Hierarchy: P, SZK, BQP, QCMA, QMA, QMA(2), and QIP = PSPACE", pad=7, fontsize=10.0)
    fig.savefig(OUT_DIR / "fig11_quantum_oracle_venn.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 12 (Graph 4): QAOA Approximation Ratio & Barren Plateau Gradient Decay
# ---------------------------------------------------------------------------
def make_fig12_qaoa_barren_plateaus() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.2))

    # Panel A: QAOA Max-Cut on 3-regular graphs vs Depth p
    p_depth = np.arange(1, 13)
    # Known theoretical/empirical 3-regular Max-Cut QAOA ratios approaching optimal ~0.93
    qaoa_ideal = np.array([0.6924, 0.7559, 0.7924, 0.8168, 0.8355, 0.8502, 0.8618, 0.8712, 0.8790, 0.8852, 0.8904, 0.8946])
    qaoa_noisy = qaoa_ideal * np.exp(-0.028 * (p_depth - 1)) + 0.50 * (1.0 - np.exp(-0.028 * (p_depth - 1)))

    ax1.plot(p_depth, qaoa_ideal, color=NAVY, lw=2.1, marker="o", ms=4, label="Ideal Noiseless QAOA")
    ax1.plot(p_depth, qaoa_noisy, color=MAROON, lw=2.0, ls="--", marker="s", ms=3.8, label="Noisy NISQ QAOA ($p_{\\mathrm{err}} = 0.5\\%$)")
    ax1.axhline(0.8785, color=TEAL, ls="-.", lw=1.4, label="Goemans–Williamson SDP (0.8785)")
    ax1.axhline(0.50, color=SLATE, ls=":", lw=1.1, label="Random Cut Baseline (0.50)")

    ax1.set_title("(a) QAOA Max-Cut Ratio vs. Circuit Depth $p$", fontsize=9.2)
    ax1.set_xlabel("QAOA Layer Depth $p$")
    ax1.set_ylabel("Expected Approximation Ratio")
    ax1.set_ylim(0.45, 0.96)
    ax1.grid(True, ls="--", alpha=0.35)
    ax1.legend(loc="lower right", fontsize=7.0, frameon=True, facecolor="white")

    # Panel B: Barren Plateau Gradient Variance Decay vs Qubit Count n
    nq = np.arange(4, 26, 2)
    var_deep = 0.35 * (2.0 ** (-0.96 * nq))
    var_shallow = 0.25 * (nq ** (-1.15))

    ax2.semilogy(nq, var_deep, color=MAROON, lw=2.2, marker="^", ms=4, label="Deep Expressive Ansatz: $O(2^{-n})$")
    ax2.semilogy(nq, var_shallow, color=NAVY, lw=2.1, ls="--", marker="o", ms=3.8, label="Shallow Local Cost: $O(\\mathrm{poly}^{-1}(n))$")
    ax2.axhline(1e-5, color=AMBER, ls=":", lw=1.3)
    ax2.text(5.0, 2.2e-5, "Practical Shot-Noise Floor ($10^5$ shots)", fontsize=7.2, color=AMBER, fontweight="bold")
    ax2.fill_between(nq, 1e-8, 1e-5, color="#FEF3C7", alpha=0.35)

    ax2.set_title("(b) Barren Plateau Gradient Variance Decay", fontsize=9.2)
    ax2.set_xlabel("Number of Qubits $n$")
    ax2.set_ylabel("$\\mathrm{Var}[\\partial_{\\theta_k} F(\\boldsymbol{\\theta})]$ (Log Scale)")
    ax2.set_ylim(1e-8, 1.0)
    ax2.grid(True, which="both", ls=":", alpha=0.35)
    ax2.legend(loc="lower left", fontsize=7.1, frameon=True, facecolor="white")

    fig.tight_layout(w_pad=1.6)
    fig.savefig(OUT_DIR / "fig12_qaoa_landscape.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 13 (Fig 1): Bloch Sphere & Constructive vs. Destructive Interference
# ---------------------------------------------------------------------------
def make_fig13_bloch_interference() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.25))

    # Panel A: Clean 2D-projected Bloch Sphere
    ax1.set_xlim(-1.55, 1.55)
    ax1.set_ylim(-1.45, 1.48)
    ax1.set_aspect("equal")
    ax1.axis("off")

    sphere = Circle((0, 0), 1.0, fc="#F8FAFC", ec=NAVY, lw=1.6, zorder=1)
    ax1.add_patch(sphere)
    equator = Ellipse((0, 0), 2.0, 0.56, fc="none", ec="#64748B", lw=1.0, ls="--", zorder=2)
    ax1.add_patch(equator)

    # Axes
    ax1.annotate("", xy=(0, 1.25), xytext=(0, -1.25), arrowprops=dict(arrowstyle="->", color="#334155", lw=1.1), zorder=2)
    ax1.annotate("", xy=(1.28, 0), xytext=(-1.25, 0), arrowprops=dict(arrowstyle="->", color="#334155", lw=1.0), zorder=2)
    ax1.annotate("", xy=(-0.55, -0.34), xytext=(0.45, 0.28), arrowprops=dict(arrowstyle="->", color="#334155", lw=1.0), zorder=2)

    ax1.text(0.08, 1.24, r"$|0\rangle$ ($+Z$)", fontsize=8.4, fontweight="bold", color=NAVY)
    ax1.text(0.08, -1.32, r"$|1\rangle$ ($-Z$)", fontsize=8.4, fontweight="bold", color=NAVY)
    ax1.text(1.08, 0.12, r"$|+i\rangle$", fontsize=8.0, color=SLATE)
    ax1.text(-0.98, -0.48, r"$|+\rangle$ ($+X$)", fontsize=8.0, color=TEAL, fontweight="bold")

    # State vector |psi>
    vx, vy = 0.54, 0.72
    ax1.annotate("", xy=(vx, vy), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=MAROON, lw=2.3), zorder=5)
    ax1.scatter([vx], [vy], s=42, color=MAROON, zorder=6)
    ax1.plot([vx, vx], [vy, -0.14], color=MAROON, ls=":", lw=1.0, zorder=3)
    ax1.plot([0, vx], [0, -0.14], color=AMBER, ls=":", lw=1.1, zorder=3)
    ax1.text(vx + 0.08, vy + 0.06, r"$|\psi\rangle$", fontsize=9.5, fontweight="bold", color=MAROON)
    ax1.text(0.14, 0.36, r"$\theta$", fontsize=8.5, color=MAROON, fontweight="bold")
    ax1.text(0.28, -0.22, r"$\phi$", fontsize=8.5, color=AMBER, fontweight="bold")
    ax1.set_title("(a) Qubit State on the Bloch Sphere", fontsize=9.3, pad=4)

    # Panel B: Classical Non-Negative Addition vs Quantum Complex Interference
    t = np.linspace(0, 2 * math.pi, 220)
    w1 = 0.5 * np.sin(2 * t)
    w2_const = 0.5 * np.sin(2 * t)
    w2_dest = -0.5 * np.sin(2 * t)

    ax2.plot(t, w1 + w2_const, color=NAVY, lw=2.2, label="Constructive ($+\\alpha + \\alpha = 2\\alpha$)")
    ax2.plot(t, w1 + w2_dest, color=MAROON, lw=2.2, ls="--", label="Destructive ($+\\alpha - \\alpha = 0$)")
    ax2.plot(t, np.abs(w1) + np.abs(w2_dest), color=AMBER, lw=1.6, ls=":", label="Classical BPP ($p_1 + p_2 \\geq 0$)")
    ax2.axhline(0, color="#64748B", lw=0.8)
    ax2.fill_between(t, 0, w1 + w2_const, color="#DBEAFE", alpha=0.35)

    ax2.set_title("(b) Amplitude Interference vs. Classical BPP", fontsize=9.3, pad=4)
    ax2.set_xlabel("Relative Phase Angle (rad)")
    ax2.set_ylabel("Amplitude / Probability Weight")
    ax2.set_xticks([0, math.pi, 2 * math.pi])
    ax2.set_xticklabels(["0", "$\\pi$", "$2\\pi$"])
    ax2.set_ylim(-1.18, 1.32)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="upper right", fontsize=7.0, frameon=True, facecolor="white")

    fig.tight_layout(w_pad=1.5)
    fig.savefig(OUT_DIR / "fig13_bloch_interference.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 14 (Fig 3): Full-Stack Fault-Tolerant Quantum Computer Architecture
# ---------------------------------------------------------------------------
def make_fig14_ftqc_stack() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 4.15))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.85)
    ax.axis("off")

    layers = [
        (5.60, "#DBEAFE", NAVY, "Layer 5: BQP Application & Algorithm Layer",
         "Shor Period-Finding, Quantum Phase Estimation, HHL, Qubitization"),
        (4.25, "#CCFBF1", TEAL, "Layer 4: Logical Circuit Compiler & Magic-State Synthesis",
         "Clifford+T Decomposition, Solovay–Kitaev, Lattice Surgery & T-Factories"),
        (2.90, "#FEF3C7", AMBER, "Layer 3: Real-Time Quantum Error Correction (QEC) Decoder",
         "Surface Code / qLDPC Syndrome Extraction, MWPM / Union-Find Decoding (< 1 μs)"),
        (1.55, "#EDE9FE", PURPLE, "Layer 2: Cryogenic Control & Readout Electronics (4 K – 300 K)",
         "AWG Microwave / Laser Pulse Shaping, Multiplexed Dispersive Readout"),
        (0.20, "#FEE2E2", MAROON, "Layer 1: Physical Qubit Plane (~15 mK / Ultra-High Vacuum)",
         "Superconducting Transmons, Trapped Ions, or Neutral-Atom Optical Tweezers"),
    ]

    for y, fc, ec, title, desc in layers:
        box = FancyBboxPatch((0.35, y), 8.2, 0.90, boxstyle="round,pad=0.04,rounding_size=0.14",
                             fc=fc, ec=ec, lw=1.5)
        ax.add_patch(box)
        ax.text(4.45, y + 0.58, title, fontsize=8.5, fontweight="bold", color=ec, ha="center", va="center")
        ax.text(4.45, y + 0.25, desc, fontsize=7.3, color="#1E293B", ha="center", va="center")

    # Crisp well-spaced vertical arrows between layers (0.45 gap so arrowheads never collide!)
    for y_top in (1.12, 2.47, 3.82, 5.17):
        ax.annotate("", xy=(4.45, y_top + 0.41), xytext=(4.45, y_top),
                    arrowprops=dict(arrowstyle="<->", color="#334155", lw=1.35, mutation_scale=11))

    # Right-side feedback loop bracket: Fast Classical Control Loop
    ax.annotate("", xy=(8.65, 3.35), xytext=(8.65, 0.65),
                arrowprops=dict(arrowstyle="<->", color=MAROON, lw=1.6, connectionstyle="arc3,rad=-0.22"))
    ax.text(9.65, 2.00, "Sub-μs Real-Time\nSyndrome\nFeedback Loop\n(FPGA / ASIC)",
            fontsize=7.4, fontweight="bold", color=MAROON, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=MAROON, lw=0.8))

    ax.set_title("Full-Stack Architecture of a Fault-Tolerant BQP Quantum Computer", fontsize=10.5, pad=6)
    fig.savefig(OUT_DIR / "fig14_ftqc_stack_architecture.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 15 (New Graph 1 from User Pic 8 — Clean Legend with ZERO Overlap!)
# ---------------------------------------------------------------------------
def make_fig15_classical_vs_bqp_regimes() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 3.5))

    n = np.linspace(4, 40, 300)
    y_np = 2.0 ** n
    y_grover = 2.0 ** (n / 2.0)
    y_poly = n ** 3
    y_bqp = n ** 2

    ax.semilogy(n, y_np, color=MAROON, lw=2.3, label=r"Classical Brute-Force NP: $\mathcal{O}(2^n)$")
    ax.semilogy(n, y_grover, color="#C85A32", lw=2.2, ls="--", label=r"Quantum Unstructured (Grover): $\mathcal{O}(2^{n/2})$")
    ax.semilogy(n, y_poly, color="#D99B26", lw=2.3, label=r"Classical Polynomial (P): $\mathcal{O}(n^3)$")
    ax.semilogy(n, y_bqp, color=NAVY, lw=2.3, label=r"Quantum Structured (BQP): $\mathcal{O}(n^2)$")

    ax.axhline(1e12, color="#64748B", ls=":", lw=1.2)
    ax.text(4.6, 2.1e12, "Practical Classical Compute Limit ($\\sim 10^{12}$ ops)", fontsize=7.8, color="#475569")

    ax.set_xlim(4, 40)
    ax.set_ylim(1e1, 1e13)
    ax.set_xlabel("Problem Input Size ($n$ bits / variables)")
    ax.set_ylabel("Operations Required (Log Scale)")
    ax.set_title("Asymptotic Complexity Scaling: Classical vs. BQP Regimes", pad=8, fontsize=10.5)
    ax.grid(True, which="major", ls="-", alpha=0.22)
    # Place legend cleanly in upper-left open whitespace where ZERO curves pass!
    ax.legend(loc="upper left", bbox_to_anchor=(0.015, 0.87), frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig15_classical_vs_bqp_regimes.png")
    plt.close(fig)


if __name__ == "__main__":
    make_fig01_complexity_venn()
    make_fig02_asymptotic_scaling()
    make_fig03_bqp_np_scenarios()
    make_fig04_shor_qft_circuit()
    make_fig05_grover_amplitude()
    make_fig06_query_complexity()
    make_fig07_nisq_ftqc_roadmap()
    make_fig08_qec_threshold()
    make_fig09_crypto_impact()
    make_fig10_tractability_frontier()
    make_fig11_quantum_interactive_venn()
    make_fig12_qaoa_barren_plateaus()
    make_fig13_bloch_interference()
    make_fig14_ftqc_stack()
    make_fig15_classical_vs_bqp_regimes()
    print("Generated all 15 clean 300-DPI figures in", OUT_DIR)
