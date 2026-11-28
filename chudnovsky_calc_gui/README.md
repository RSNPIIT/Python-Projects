# 🍕 The Accurate Pizza // Chudnovsky Pi Engine (GUI Edition)
**Arbitrary-Precision Ramanujan-Class Hypergeometric Engine & Analysis Suite**

*🄯 Ramrup Satpati (RSNPIIT) | IIT Madras*  
*Licensed under GNU General Public License v3.0 (GPL-3.0 Copyleft)*

---

## 🌟 Overview

**The Accurate Pizza** is a desktop mathematical laboratory and GUI built on top of the original Python & Turtle Pi calculation script. It provides an arbitrary-precision computational pipeline implementing both the fast binary-recurrence Chudnovsky algorithm ($\sim 14.18$ exact decimal digits per term) and the classic explicit factorial formula, paired with visual turtle graphics, statistical normality distributions, random walk vector mapping, birthday/sequence lookups, and historical convergence comparisons.

---

## 🚀 Quick Start

### 1. Launch with the Protected Runner
```bash
cd /Users/ramrupsatpati/Desktop/Python/chudnovsky_calc_gui
./run.sh
```

Or directly using the virtual environment:
```bash
/Users/ramrupsatpati/Desktop/Python/venv/bin/python3 main.py
```

> **Terminal Protection**: `run.sh` traps `Ctrl+C`, `Ctrl+X`, `Ctrl+D`, `Ctrl+Z`, disables terminal interrupt characters during execution, and restores terminal sanity (`stty sane`) upon exit.

---

## 📐 Tab Architecture

1. **🍕 The Accurate Pizza (Main Engine)**
   - Arbitrary digit precision input with preset pills (50, 150, 500, 1000, 1500, 5000).
   - Algorithm selector: **Fast Binary Recurrence** (recommended, eliminates repeated factorials) vs. **Classic Factorial Formula** (original script logic).
   - Real-time telemetry badges: Computation Time ($\mu s / ms$), Throughput ($\text{digits/sec}$), Terms Computed, and Cryptographic Verification status against reference constants.
   - Dual-mode visualization switcher: High-definition digital Pizza artwork vs. live embedded **Turtle Canvas** drawing the circle and rendering *"The [PI]zza is Served // Happy Pi Day"*.
   - Formatted digit stream viewer with one-click **Copy to Clipboard** and **Export to File** (`.txt`, `.json`, `.csv`).

2. **📊 Analytics & 2D Pi Walk**
   - **0–9 Digit Frequency Distribution**: Real-time canvas bar chart comparing observed digit distributions against the theoretical 10.0% uniform normality baseline.
   - **Shannon Entropy**: Quantifies statistical randomness ($\approx 3.3219$ bits).
   - **2D Directional Random Walk**: Vector trajectory where each decimal digit $d \in [0, 9]$ defines a directional heading $\theta = d \times 36^\circ$, visualizing long-range digit independence.

3. **🔍 Birthday & Sequence Search**
   - Search for any date (e.g. `YYYYMMDD`, `DDMMYYYY`) or arbitrary number sequence within computed $\pi$ digits.
   - Displays exact decimal place match index, elapsed search time, and contextual digit snippet with highlighted match window.

4. **📐 Historical Comparison & Monte Carlo Dartboard**
   - Side-by-side convergence table: Archimedes (250 BCE), Madhava–Leibniz (1676), Nilakantha (1500), Ramanujan (1914), and Chudnovsky (1988).
   - Interactive real-time Monte Carlo circle simulator: Drop $N$ random darts into a square and compute $\pi \approx 4 \times \frac{\text{hits}}{\text{total}}$.

5. **📜 Mathematical Theory & Author Attribution**
   - Ramanujan hypergeometric foundation and Chudnovsky formula derivation.
   - Dedicated Copyleft attribution card:  
     `🄯 Ramrup Satpati (RSNPIIT) | IIT Madras`  
     `Licensed under GNU GPL-3 (Copyleft)`

---

## 🧪 Automated Test Suite

Run the full automated test suite:
```bash
/Users/ramrupsatpati/Desktop/Python/venv/bin/python3 -m unittest tests/test_calc.py
```
