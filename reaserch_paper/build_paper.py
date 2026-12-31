#!/usr/bin/env python3
"""Build ~26-Page IEEE Two-Column Research Paper PDF via WeasyPrint."""

from __future__ import annotations

from pathlib import Path
import weasyprint
from pypdf import PdfReader

from paper_sections_part2 import get_part2_html

ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "figures"
ASSET_DIR = ROOT / "assets"
HTML_OUT = ROOT / "Redefining_Tractability_BQP_P_vs_NP_IEEE.html"
PDF_OUT = ROOT / "Redefining_Tractability_BQP_P_vs_NP_IEEE.pdf"


def fig_uri(filename: str) -> str:
    return (FIG_DIR / filename).resolve().as_uri()


def asset_uri(filename: str) -> str:
    return (ASSET_DIR / filename).resolve().as_uri()


CSS = """
@page {
    size: letter;
    margin: 0.72in 0.65in 0.76in 0.65in;
}

@page cover {
    margin: 0.65in 0.75in 0.65in 0.75in;
    @top-center { content: none; }
    @bottom-left { content: none; }
    @bottom-center { content: none; }
    @bottom-right { content: none; }
}

@page blank {
    margin: 0.75in;
    @top-center { content: none; }
    @bottom-left { content: none; }
    @bottom-center { content: none; }
    @bottom-right { content: none; }
}

@page toc {
    margin: 0.72in 0.76in 0.76in 0.76in;
    background-image: url("__WM_NPTEL__");
    background-repeat: no-repeat;
    background-position: center center;
    background-size: 4.3in auto;
    @top-center {
        content: "TABLE OF CONTENTS";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 8pt;
        letter-spacing: 0.08em;
        color: #555555;
    }
    @bottom-left {
        content: "(c) Ramrup Satpati";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 8.5pt;
        color: #444444;
    }
    @bottom-right {
        content: counter(page, lower-roman);
        font-family: "Times New Roman", Georgia, serif;
        font-size: 9pt;
        color: #333333;
    }
}

@page appendix {
    margin: 0.74in 0.76in 0.76in 0.76in;
    background-image: url("__WM_IEEE__");
    background-repeat: no-repeat;
    background-position: center center;
    background-size: 5.0in auto;
    @top-center {
        content: "APPENDIX AND GENERAL PRELIMINARIES";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 8pt;
        letter-spacing: 0.08em;
        color: #555555;
    }
    @bottom-left {
        content: "(c) Ramrup Satpati";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 8.5pt;
        color: #444444;
    }
    @bottom-right {
        content: counter(page, lower-roman);
        font-family: "Times New Roman", Georgia, serif;
        font-size: 9pt;
        color: #333333;
    }
}

@page ieee {
    size: letter;
    margin: 0.75in 0.62in 0.78in 0.62in;
    @top-center {
        content: "REDEFINING TRACTABILITY: QUANTUM COMPUTING AND BQP ON THE P VS. NP LANDSCAPE";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 7.5pt;
        letter-spacing: 0.04em;
        color: #555555;
        border-bottom: 0.4pt solid #CCCCCC;
        padding-bottom: 3pt;
        margin-bottom: 8pt;
    }
    @bottom-left {
        content: "(c) Ramrup Satpati";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 8.5pt;
        color: #444444;
        border-top: 0.4pt solid #DDDDDD;
        padding-top: 3pt;
    }
    @bottom-right {
        content: counter(page);
        font-family: "Times New Roman", Georgia, serif;
        font-size: 9pt;
        color: #222222;
        border-top: 0.4pt solid #DDDDDD;
        padding-top: 3pt;
    }
}

@page ieee:right {
    background-image: url("__WM_NPTEL__");
    background-repeat: no-repeat;
    background-position: center center;
    background-size: 4.3in auto;
}

@page ieee:left {
    background-image: url("__WM_IEEE__");
    background-repeat: no-repeat;
    background-position: center center;
    background-size: 5.0in auto;
}

@page ieee_end {
    size: letter;
    margin: 0.75in 0.62in 0.78in 0.62in;
    background-image: none;
    @top-center {
        content: "REDEFINING TRACTABILITY: QUANTUM COMPUTING AND BQP ON THE P VS. NP LANDSCAPE";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 7.5pt;
        letter-spacing: 0.04em;
        color: #555555;
        border-bottom: 0.4pt solid #CCCCCC;
        padding-bottom: 3pt;
        margin-bottom: 8pt;
    }
    @bottom-left {
        content: "(c) Ramrup Satpati";
        font-family: "Times New Roman", Georgia, serif;
        font-size: 8.5pt;
        color: #444444;
        border-top: 0.4pt solid #DDDDDD;
        padding-top: 3pt;
    }
    @bottom-right {
        content: counter(page);
        font-family: "Times New Roman", Georgia, serif;
        font-size: 9pt;
        color: #222222;
        border-top: 0.4pt solid #DDDDDD;
        padding-top: 3pt;
    }
}

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 0;
    font-family: "Times New Roman", "Liberation Serif", Georgia, serif;
    color: #111111;
    background: transparent;
}

.ieee-body.end-page-wrap {
    page: ieee_end !important;
}

.thankyou-section {
    column-span: all;
    margin-top: 34pt;
    padding-top: 16pt;
    text-align: center;
    break-inside: avoid;
}

.thankyou-rule {
    width: 100%;
    height: 1.2pt;
    background: linear-gradient(to right, transparent, #7A1216 20%, #C89B3C 50%, #7A1216 80%, transparent);
    margin: 0 auto 20pt auto;
}

.thankyou-en {
    font-family: "Times New Roman", Georgia, serif;
    font-size: 17pt;
    font-weight: bold;
    font-style: italic;
    color: #1B365D;
    letter-spacing: 0.05em;
    margin: 0 0 6pt 0;
}

.thankyou-bn {
    font-family: "Kohinoor Bangla", "Bangla MN", "Bangla Sangam MN", "Noto Sans Bengali", serif;
    font-size: 16pt;
    font-weight: 600;
    color: #7A1216;
    margin: 0;
}

/* ==================== PAGE 1: COVER PAGE ==================== */
.cover-page {
    page: cover;
    break-after: page;
    height: 9.62in;
    border: 2.2pt solid #7A1216;
    padding: 6pt;
    display: flex;
    flex-direction: column;
}

.cover-inner {
    flex: 1;
    border: 0.9pt solid #C89B3C;
    padding: 0.72in 0.55in 0.44in 0.55in;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
}

.cover-title {
    font-size: 22.5pt;
    line-height: 1.34;
    font-weight: bold;
    color: #111827;
    margin: 18pt 0 22pt 0;
    padding: 0 8pt;
}

.cover-rule {
    width: 3.3in;
    height: 1.6pt;
    background: linear-gradient(to right, #FFFFFF, #7A1216, #C89B3C, #7A1216, #FFFFFF);
    margin: 8pt auto 24pt auto;
}

.cover-submitted {
    font-size: 12pt;
    font-style: italic;
    color: #374151;
    margin: 0 0 8pt 0;
}

.cover-author {
    font-size: 17.5pt;
    font-weight: bold;
    color: #7A1216;
    letter-spacing: 0.03em;
    margin: 0 0 12pt 0;
}

.cover-dept {
    font-size: 12.5pt;
    font-weight: bold;
    color: #1F2937;
    margin: 0 0 4pt 0;
}

.cover-inst-short {
    font-size: 13pt;
    font-weight: bold;
    color: #111827;
    margin: 0 0 20pt 0;
}

.cover-logo {
    width: 2.15in;
    height: 2.15in;
    object-fit: contain;
    margin: 8pt auto 16pt auto;
}

.cover-footer {
    border-top: 1pt solid #C89B3C;
    padding-top: 14pt;
    width: 100%;
    font-size: 11.5pt;
    line-height: 1.5;
    color: #1F2937;
}

.cover-footer strong {
    font-size: 12.5pt;
    color: #7A1216;
    letter-spacing: 0.02em;
}

/* ==================== PAGE 2: BLANK PAGE ==================== */
.blank-page {
    page: blank;
    break-before: page;
    break-after: page;
    height: 9.2in;
    display: flex;
    align-items: center;
    justify-content: center;
    font-style: italic;
    font-size: 10.5pt;
    color: #555555;
    letter-spacing: 0.04em;
}

/* ==================== PAGE 3: TABLE OF CONTENTS ==================== */
.toc-page {
    page: toc;
    break-after: page;
}

.front-h1 {
    font-size: 14.5pt;
    font-weight: bold;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #1B365D;
    border-bottom: 1.4pt solid #1B365D;
    padding-bottom: 5pt;
    margin: 0 0 10pt 0;
}

.toc-list {
    list-style: none;
    padding: 0;
    margin: 0 0 8pt 0;
}

.toc-item-major {
    font-size: 9.0pt;
    font-weight: bold;
    margin: 2.8pt 0 0.8pt 0;
    display: flex;
    align-items: baseline;
}

.toc-item-sub {
    font-size: 8.1pt;
    font-weight: normal;
    margin: 0.55pt 0 0.55pt 15pt;
    color: #222222;
}

.toc-link {
    text-decoration: none;
    color: inherit;
    display: block;
    width: 100%;
}

.toc-link::after {
    content: " " leader('.') " " target-counter(attr(href), page);
    font-weight: normal;
    color: #444444;
}

.toc-link-roman::after {
    content: " " leader('.') " " target-counter(attr(href), page, lower-roman);
    font-weight: normal;
    color: #444444;
}

.toc-sub-block {
    margin-top: 7pt;
    border-top: 0.8pt solid #CBD5E1;
    padding-top: 6pt;
}

.toc-sub-title {
    font-size: 9.2pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #7A1216;
    margin: 0 0 3.5pt 0;
}

.toc-fig-grid {
    columns: 2;
    column-gap: 0.22in;
    font-size: 7.7pt;
    line-height: 1.32;
    color: #333333;
}

/* ==================== PAGE 4: APPENDIX & GENERAL PRELIMINARIES ==================== */
.appendix-page {
    page: appendix;
    break-after: page;
    font-size: 9.2pt;
    line-height: 1.34;
    text-align: justify;
}

.app-h2 {
    font-size: 10.5pt;
    font-weight: bold;
    color: #1B365D;
    border-bottom: 0.6pt solid #CBD5E1;
    padding-bottom: 2pt;
    margin: 10pt 0 5pt 0;
    break-after: avoid;
}

.app-table {
    width: 100%;
    border-collapse: collapse;
    border: 1.2pt solid #1B365D;
    font-size: 8.3pt;
    margin: 5pt 0 8pt 0;
    text-align: left;
    hyphens: none;
}

.app-table th {
    background: #EEF2F7;
    border: 0.7pt solid #475569;
    border-bottom: 1.1pt solid #1B365D;
    padding: 3.5pt 5pt;
    text-align: left;
    font-weight: bold;
}

.app-table td {
    border: 0.7pt solid #64748B;
    padding: 3pt 5pt;
    vertical-align: top;
    text-align: left;
}

/* ==================== PAGES 5+: IEEE TWO-COLUMN PAPER ==================== */
.ieee-body {
    page: ieee;
    columns: 2;
    column-gap: 0.24in;
    font-size: 9.6pt;
    line-height: 1.33;
    text-align: justify;
    hyphens: none;
}

.ieee-header-block {
    column-span: all;
    text-align: center;
    margin-bottom: 14pt;
    padding-bottom: 8pt;
    border-bottom: 0.7pt solid #D1D5DB;
}

.ieee-paper-title {
    font-size: 21pt;
    line-height: 1.18;
    font-weight: normal;
    color: #000000;
    margin: 0 0 10pt 0;
}

.ieee-author-name {
    font-size: 11pt;
    font-weight: normal;
    margin: 0 0 2pt 0;
}

.ieee-author-affil {
    font-size: 9.5pt;
    font-style: italic;
    line-height: 1.35;
    color: #222222;
    margin: 0;
}

.ieee-abstract {
    font-size: 8.9pt;
    line-height: 1.30;
    font-weight: bold;
    margin: 0 0 7pt 0;
    text-indent: 0;
}

.ieee-abstract em {
    font-style: italic;
}

.ieee-keywords {
    font-size: 8.8pt;
    line-height: 1.28;
    font-style: italic;
    margin: 0 0 11pt 0;
    text-indent: 0;
}

.ieee-body p {
    margin: 0 0 6pt 0;
    text-indent: 0.17in;
    orphans: 3;
    widows: 3;
}

.ieee-body p.no-indent,
.ieee-body p.bib-intro {
    text-indent: 0;
}

/* IEEE Heading 1: Centered Roman Numeral Small Caps */
.ieee-body h2 {
    font-size: 10.2pt;
    font-weight: bold;
    font-variant: small-caps;
    text-align: center;
    letter-spacing: 0.04em;
    margin: 13pt 0 6pt 0;
    color: #000000;
    break-after: avoid;
}

/* IEEE Heading 2: Left-aligned Italic Lettered */
.ieee-body h3 {
    font-size: 9.7pt;
    font-weight: normal;
    font-style: italic;
    text-align: left;
    margin: 9pt 0 4pt 0;
    color: #111111;
    break-after: avoid;
}

/* Three-Level Nested Bullet Lists */
ul.l1 {
    margin: 4pt 0 7pt 0;
    padding-left: 14pt;
    list-style-type: disc;
}

ul.l1 > li {
    margin-bottom: 3.5pt;
}

ul.l2 {
    margin: 2.5pt 0 3pt 0;
    padding-left: 13pt;
    list-style-type: circle;
}

ul.l2 > li {
    margin-bottom: 2.5pt;
}

ul.l3 {
    margin: 2pt 0 2.5pt 0;
    padding-left: 12pt;
    list-style-type: square;
    font-size: 9.1pt;
}

ul.l3 > li {
    margin-bottom: 2pt;
}

/* Numbered IEEE Equations (Table layout prevents WeasyPrint column-split bug!) */
.eq-row {
    display: table;
    width: 100%;
    margin: 7pt 0 8pt 0;
    padding: 4.5pt 5pt;
    background: #FAFAFC;
    border-left: 1.5pt solid #1B365D;
    break-inside: avoid;
    page-break-inside: avoid;
}

.eq-body {
    display: table-cell;
    vertical-align: middle;
    text-align: center;
    font-size: 9.0pt;
    line-height: 1.3;
}

.eq-num {
    display: table-cell;
    vertical-align: middle;
    text-align: right;
    width: 26pt;
    font-size: 8.8pt;
    color: #222222;
}

/* Figures, Graphs & Venn Diagrams (Caption strictly below) */
.fig-wide {
    column-span: all;
    margin: 10pt 0 11pt 0;
    padding: 6pt 8pt;
    border: 0.5pt solid #E2E8F0;
    background: #FFFFFF;
    text-align: center;
    break-inside: avoid;
}

.fig-wide img {
    max-width: 96%;
    max-height: 3.80in;
    height: auto;
    display: block;
    margin: 0 auto 5pt auto;
}

.fig-cap {
    font-size: 8.4pt;
    line-height: 1.28;
    text-align: justify;
    color: #1F2937;
    padding: 2pt 6pt 0 6pt;
}

.standalone-wide {
    page: ieee;
}

/* IEEE Tables (Full Grid Borders & Caption strictly below each table!) */
.table-wide {
    column-span: all;
    margin: 10pt 0 11pt 0;
    break-inside: avoid;
}

.table-wide table {
    width: 100%;
    border-collapse: collapse;
    border: 1.2pt solid #1B365D;
    font-size: 8.3pt;
    line-height: 1.28;
    text-align: left;
    hyphens: none;
}

.table-wide th {
    border: 0.7pt solid #475569;
    border-bottom: 1.1pt solid #1B365D;
    background: #EEF2F7;
    padding: 4.5pt 6pt;
    text-align: left;
    font-weight: bold;
}

.table-wide td {
    border: 0.7pt solid #64748B;
    padding: 4pt 6pt;
    vertical-align: top;
    text-align: left;
}

.table-cap {
    font-size: 8.4pt;
    line-height: 1.28;
    text-align: center;
    color: #1F2937;
    margin-top: 4.5pt;
}

/* IEEE Bracketed References & Bibliography */
ol.refs-list {
    list-style: none;
    counter-reset: ref-idx;
    padding-left: 0;
    margin: 4pt 0 10pt 0;
    font-size: 8.3pt;
    line-height: 1.28;
    text-align: justify;
}

ol.refs-list li {
    counter-increment: ref-idx;
    padding-left: 20pt;
    text-indent: -20pt;
    margin-bottom: 3.5pt;
}

ol.refs-list li::before {
    content: "[" counter(ref-idx) "] ";
    display: inline-block;
    width: 20pt;
    text-indent: 0;
}

ul.bib-list {
    padding-left: 14pt;
    margin: 4pt 0 8pt 0;
    font-size: 8.4pt;
    line-height: 1.30;
    list-style-type: square;
    text-align: justify;
}

ul.bib-list li {
    margin-bottom: 3.5pt;
}
"""


def build_html() -> str:
    part2 = get_part2_html(fig_uri)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Redefining Tractability: The Impact of Quantum Computing and BQP on the P vs. NP Landscape</title>
<style>{CSS}</style>
</head>
<body>

<!-- ====================================================================== -->
<!-- PAGE 1: FRONT / COVER PAGE (IIT MADRAS)                                -->
<!-- ====================================================================== -->
<section class="cover-page">
  <div class="cover-inner">
    <div>
      <div class="cover-title">Redefining Tractability: The Impact of Quantum Computing and BQP on the P vs. NP Landscape</div>
      <div class="cover-rule"></div>
      <p class="cover-submitted">A Research Paper Submitted by</p>
      <p class="cover-author">Ramrup Satpati</p>
      <p class="cover-dept">BS in Data Science and Applications</p>
      <p class="cover-inst-short">Centre for Outreach and Digital Education (CODE)<br/>IIT Madras</p>
    </div>

    <img class="cover-logo" src="{asset_uri('iitm_logo.png')}" alt="Indian Institute of Technology Madras Logo" />

    <div class="cover-footer">
      <strong>Indian Institute of Technology Madras</strong><br/>
      IIT P.O., Chennai &ndash; 600036<br/>
      Tamil Nadu, India
    </div>
  </div>
</section>

<!-- ====================================================================== -->
<!-- PAGE 2: INTENTIONALLY BLANK PAGE                                       -->
<!-- ====================================================================== -->
<section class="blank-page">Page Intentionally left blank</section>

<!-- ====================================================================== -->
<!-- PAGE 3: TABLE OF CONTENTS                                              -->
<!-- ====================================================================== -->
<section class="toc-page">
  <h1 class="front-h1">Table of Contents</h1>

  <ul class="toc-list">
    <li class="toc-item-major"><a class="toc-link toc-link-roman" href="#appendix-prelim">Appendix and General Preliminaries</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-i">I. Introduction</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-i-a">A. Historical Motivation and the Extended Church&ndash;Turing Thesis</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-i-b">B. The P vs. NP Millennium Problem and Computational Tractability</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-i-c">C. Research Objectives and Core Contributions</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-ii">II. Foundations of Classical and Quantum Complexity Classes</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-ii-a">A. Deterministic and Nondeterministic Classes: P, NP, and NP-Completeness</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-ii-b">B. Randomized Computation and BPP</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-ii-c">C. Formal Definition of BQP and Uniform Quantum Circuit Families</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-ii-d">D. Structural Inclusions: P &sube; BPP &sube; BQP &sube; PP &sube; PSPACE</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-iii">III. Quantum Mechanics as a Computational Resource</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-iii-a">A. Superposition, Bloch Geometry, and Complex Interference</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-iii-b">B. Entanglement, Clifford Simulability, and Magic States</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-iii-c">C. Unitary Evolution, Reversibility, and Measurement Collapse</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-iii-d">D. Why Quantum Computing Is Not Simply &ldquo;Exponential Parallelism&rdquo;</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-iv">IV. Exponential Quantum Speedups and NP-Intermediate Boundaries</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-iv-a">A. Shor&rsquo;s Algorithm, Period Finding, and the Quantum Fourier Transform</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-iv-b">B. Discrete Logarithms and Abelian vs. Non-Abelian Hidden Subgroup Problems</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-iv-c">C. Asymptotic Crossover Analysis: GNFS vs. Quantum Period Finding</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-v">V. Unstructured Search, Oracle Barriers, and NP-Complete Resistance</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-v-a">A. Grover&rsquo;s Algorithm and Geometric Amplitude Amplification</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-v-b">B. The BBBV Lower Bound: Optimality of &Omega;(&radic;N) in the Black-Box Model</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-v-c">C. Relativization, Oracle Separations, and Raz&ndash;Tal (BQP vs. PH)</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-vi">VI. Structural Consequences for the P vs. NP Landscape</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-vi-a">A. Four Plausible Structural Worlds of P, NP, and BQP</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-vi-b">B. Quantum Merlin&ndash;Arthur (QMA) and the Local Hamiltonian Problem</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-vi-c">C. Sampling Complexity, BosonSampling, and Collapse of PH</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-vi-d">D. Redefining &ldquo;Feasible Computation&rdquo;: Revisiting the Extended Church&ndash;Turing Thesis</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-vii">VII. Heuristic Quantum Optimization for NP-Hard Problems in the NISQ Era</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-vii-a">A. Variational Quantum Algorithms: QAOA and VQE</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-vii-b">B. Adiabatic Quantum Computation and Quantum Annealing</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-vii-c">C. Barren Plateaus, Concentration of Measure, and Classical Dequantization</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-viii">VIII. Physical Realizability, Decoherence, and Fault-Tolerant Overhead</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-viii-a">A. Noise, Decoherence, and the NISQ Bottleneck</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-viii-b">B. Surface Codes and the Quantum Fault-Tolerance Threshold Theorem</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-viii-c">C. Physical Qubit Modalities and Resource Estimates for BQP Supremacy</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-ix">IX. Cryptographic and Applied Implications of Redefined Tractability</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-ix-a">A. Vulnerability of Public-Key Infrastructure and Harvest-Now-Decrypt-Later</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-ix-b">B. Post-Quantum Cryptography: Lattice-Based LWE, ML-KEM, and ML-DSA</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-ix-c">C. Quantum Simulation in Chemistry, Materials Science, and Machine Learning</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-x">X. Quantum Interactive Proofs, Fine-Grained Complexity, and Emerging Frontiers</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-x-a">A. From QMA to QIP = PSPACE and MIP* = RE</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-x-b">B. Fine-Grained Quantum Complexity and QSETH</a></li>
    <li class="toc-item-sub"><a class="toc-link" href="#sec-x-c">C. Open Theoretical Conjectures: Quantum PCP, QCMA vs. QMA, and Lower Bounds</a></li>

    <li class="toc-item-major"><a class="toc-link" href="#sec-xi">XI. Conclusion</a></li>
    <li class="toc-item-major"><a class="toc-link" href="#sec-refs">References</a></li>
    <li class="toc-item-major"><a class="toc-link" href="#sec-bib">Bibliography</a></li>
  </ul>

  <div class="toc-sub-block">
    <div class="toc-sub-title">List of Venn Diagrams, Graphs, Figures &amp; Tables</div>
    <div class="toc-fig-grid">
      <b>Venn Diagram 1&ndash;3:</b> Master Topology, 4 Worlds, QIP Hierarchy<br/>
      <b>Graph 1&ndash;4:</b> Scaling Regimes, GNFS/Shor, Grover, Oracle Queries<br/>
      <b>Graph 5&ndash;7:</b> QAOA/Barren Plateaus, QEC Threshold, PQC Bits<br/>
      <b>Fig 1&ndash;5:</b> Bloch Sphere, Shor QFT, FTQC Stack, Roadmap, Frontier<br/>
      <b>Table 1&ndash;7:</b> Classes, Benchmarks, Impacts, Heuristics, Qubits, PQC, QIP
    </div>
  </div>
</section>

<!-- ====================================================================== -->
<!-- PAGE 4: APPENDIX AND GENERAL PRELIMINARIES                             -->
<!-- ====================================================================== -->
<section class="appendix-page" id="appendix-prelim">
  <h1 class="front-h1">Appendix and General Preliminaries</h1>

  <h2 class="app-h2">A. Scope, Conventions, and Mathematical Notation</h2>
  <p>This monograph adheres strictly to standard theoretical computer science and IEEE mathematical conventions. Input instances are encoded as binary strings <i>x</i> &isin; {{0, 1}}<sup>*</sup> of length <i>n</i> = |<i>x</i>|. Throughout the text, logarithms default to base 2 unless denoted ln(&middot;), and asymptotic growth rates follow Bachmann&ndash;Landau notation (<i>O</i>, &Omega;, &Theta;, and &Otilde; hiding polylogarithmic factors). Quantum states are expressed in Dirac bra&ndash;ket notation on the 2<sup><i>n</i></sup>-dimensional complex Hilbert space &#x210B;<sub><i>n</i></sub> = (&Copf;<sup>2</sup>)<sup>&otimes;<i>n</i></sup> equipped with the standard inner product &langle;&phi;|&psi;&rangle;.</p>

  <h2 class="app-h2">B. List of Abbreviations and Complexity Acronyms</h2>
  <table class="app-table">
    <thead>
      <tr><th style="width:14%">Acronym</th><th style="width:36%">Full Expansion</th><th style="width:50%">Operational Meaning in This Paper</th></tr>
    </thead>
    <tbody>
      <tr><td><b>P / NP</b></td><td>Polynomial / Nondeterministic Poly-Time</td><td>Classically decidable vs. classically verifiable languages in poly(<i>n</i>).</td></tr>
      <tr><td><b>BPP</b></td><td>Bounded-Error Probabilistic Poly-Time</td><td>Decision problems solved by randomized Turing machines with error &le; 1/3.</td></tr>
      <tr><td><b>BQP</b></td><td>Bounded-Error Quantum Poly-Time</td><td>Decision problems solved by uniform poly-size quantum circuits with error &le; 1/3.</td></tr>
      <tr><td><b>PH / PSPACE</b></td><td>Polynomial Hierarchy / Poly-Space</td><td>Alternating quantifier hierarchy above NP; problems solvable in poly(<i>n</i>) memory.</td></tr>
      <tr><td><b>QMA / QIP</b></td><td>Quantum Merlin&ndash;Arthur / Interactive Proofs</td><td>Quantum witness verification and multi-round quantum interactive proofs.</td></tr>
      <tr><td><b>QFT / HSP</b></td><td>Quantum Fourier Transform / Hidden Subgroup</td><td>Unitary spectral transform enabling exponential speedups on Abelian groups.</td></tr>
      <tr><td><b>NISQ / FTQC</b></td><td>Noisy Intermediate-Scale / Fault-Tolerant QC</td><td>Uncorrected near-term processors vs. error-corrected scalable quantum machines.</td></tr>
      <tr><td><b>PQC / LWE</b></td><td>Post-Quantum Crypto / Learning With Errors</td><td>Quantum-resistant cryptographic standards anchored in lattice hardness.</td></tr>
    </tbody>
  </table>

  <h2 class="app-h2">C. Axiomatic Hierarchy of Computational Models and Gate Sets</h2>
  <ul class="l1">
    <li><b>Classical Computational Models:</b> Foundation of the Cobham&ndash;Edmonds tractability thesis.
      <ul class="l2">
        <li><i>Deterministic &amp; Probabilistic Turing Machines (DTM / PTM):</i> Sequential state transitions over finite tape alphabets.
          <ul class="l3">
            <li>Randomization augments DTM with unbiased coin-flip transitions; widely conjectured that P = BPP via derandomization.</li>
            <li>Every polynomial-size Boolean circuit family generated uniformly in poly(<i>n</i>) time is equivalent to P.</li>
          </ul>
        </li>
      </ul>
    </li>
    <li><b>Quantum Circuit Model (Universal Gate Formalism):</b> Standard physical model defining BQP.
      <ul class="l2">
        <li><i>Clifford + T Universal Basis:</i> Consists of Hadamard <i>H</i>, Phase <i>S</i>, Controlled-NOT (CNOT), and non-Clifford &pi;/8 gate <i>T</i>.
          <ul class="l3">
            <li>By the <b>Solovay&ndash;Kitaev Theorem</b>, any single-qubit unitary is approximated to precision &epsilon; using <i>O</i>(log<sup><i>c</i></sup>(1/&epsilon;)) gates.</li>
            <li>Circuits restricted solely to Clifford gates are classically simulable in polynomial time (Gottesman&ndash;Knill theorem [32]).</li>
          </ul>
        </li>
        <li><i>Measurement Postulate:</i> Projective measurement of qubit 1 in the computational basis yields outcome <i>b</i> &isin; {{0, 1}} with Born probability |&alpha;<sub><i>b</i></sub>|<sup>2</sup>.</li>
      </ul>
    </li>
  </ul>

  <h2 class="app-h2">D. Structural Organization of the Research Paper</h2>
  <p>Beginning on the following page in full two-column IEEE Transactions format, Sections I&ndash;III establish formal complexity definitions and the physical mechanics of quantum interference. Sections IV&ndash;V contrast Shor&rsquo;s exponential speedup with Grover&rsquo;s quadratic limit, the BBBV lower bound, and the Raz&ndash;Tal oracle separation. Sections VI&ndash;VIII synthesize structural consequences for P vs. NP, QMA, NISQ heuristics, and fault-tolerant surface codes, while Sections IX&ndash;XI examine post-quantum cryptography, quantum interactive proofs (QIP, MIP*), fine-grained QSETH bounds, and concluding horizons.</p>
</section>

<!-- ====================================================================== -->
<!-- PAGES 5+: FULL TWO-COLUMN IEEE RESEARCH PAPER                          -->
<!-- ====================================================================== -->
<main class="ieee-body">

  <div class="ieee-header-block">
    <div class="ieee-paper-title">Redefining Tractability: The Impact of Quantum Computing and BQP on the P vs. NP Landscape</div>
    <div class="ieee-author-name">Ramrup Satpati</div>
    <div class="ieee-author-affil">
      BS in Data Science and Applications (CODE)<br/>
      Indian Institute of Technology Madras, Chennai &ndash; 600036, Tamil Nadu, India
    </div>
  </div>

  <p class="ieee-abstract"><em>Abstract</em>&mdash;For over five decades, computational tractability has been formalized through the Cobham&ndash;Edmonds thesis and the Extended Church&ndash;Turing Thesis, equating physically feasible computation with the classical complexity class P (or its randomized extension BPP). The rise of quantum information processing and the formalization of Bounded-Error Quantum Polynomial Time (BQP) fundamentally challenge this classical boundary. This paper presents a comprehensive technical survey and structural analysis of how BQP reshapes the P vs. NP landscape without collapsing NP into P. We synthesize foundational structural inclusions (P &sube; BPP &sube; BQP &sube; PP &sube; PSPACE), dissect the physical origins of quantum speedup via Bloch geometry, constructive interference, and non-Clifford entanglement, and contrast Shor&rsquo;s exponential speedup on NP-intermediate Abelian Hidden Subgroup Problems against the Bennett&ndash;Bernstein&ndash;Brassard&ndash;Vazirani (BBBV) &Omega;(&radic;<i>N</i>) lower bound that shields unstructured NP-complete problems from polynomial-time black-box quantum solutions. Incorporating the Raz&ndash;Tal oracle separation of BQP from the Polynomial Hierarchy (PH), Quantum Merlin&ndash;Arthur (QMA) completeness, NISQ variational optimization bottlenecks, surface-code fault-tolerance thresholds, and quantum interactive proof landmarks (QIP = PSPACE and MIP* = RE), we demonstrate that quantum computing redefines tractability along an axis of exploitable algebraic and physical structure rather than erasing worst-case combinatorial intractability. Finally, we evaluate the resulting cryptographic migration to NIST lattice-based post-quantum standards and chart the redefined frontier of feasible computation.</p>

  <p class="ieee-keywords"><em>Keywords</em>&mdash;BQP, P vs. NP, quantum complexity theory, Shor&rsquo;s algorithm, Grover&rsquo;s algorithm, BBBV lower bound, Raz&ndash;Tal theorem, QMA, QIP, MIP*, fault-tolerant quantum computing, post-quantum cryptography.</p>

  <!-- ===================== SECTION I ===================== -->
  <h2 id="sec-i">I. Introduction</h2>

  <h3 id="sec-i-a">A. Historical Motivation and the Extended Church&ndash;Turing Thesis</h3>

  <p>The mathematical theory of computation originated in the 1930s with Alan Turing&rsquo;s formalization of mechanical computability and Alonzo Church&rsquo;s &lambda;-calculus, culminating in the classical Church&ndash;Turing Thesis: any function computable by an effective physical procedure is computable by a Turing machine. While the original thesis concerned <i>decidability</i> in the limit of unbounded resources, practical computer science demanded a sharper notion of <i>efficiency</i>. In the 1960s, Alan Cobham and Jack Edmonds independently proposed identifying &ldquo;feasible&rdquo; or &ldquo;tractable&rdquo; computation with deterministic polynomial time&mdash;the complexity class <b>P</b>. Combined with the observation that randomized algorithms could be modeled by probabilistic Turing machines (<b>BPP</b>), theoretical computer science crystallized the <b>Extended Church&ndash;Turing Thesis (ECTT)</b>: every physically realizable computing device can be simulated by a probabilistic Turing machine with at most a polynomial slowdown in runtime.</p>

  <p>For decades, the ECTT stood unchallenged across mechanical relays, vacuum tubes, silicon CMOS microprocessors, and massively parallel supercomputers; hardware advances altered constant factors and clock frequencies, never crossing the polynomial-versus-exponential divide. That consensus fractured in 1982 when Richard Feynman observed that simulating the quantum-mechanical evolution of <i>n</i> interacting spins appears to require exponential classical resources because the state space grows as 2<sup><i>n</i></sup> [26]. Building on Feynman&rsquo;s insight and David Deutsch&rsquo;s universal quantum Turing machine, Bernstein and Vazirani formalized the quantum complexity class <b>BQP</b> (Bounded-Error Quantum Polynomial Time) in 1993 [4], followed immediately by Peter Shor&rsquo;s 1994 discovery of polynomial-time quantum algorithms for integer factorization and discrete logarithms [5]. Overnight, problems widely assumed to be classically intractable entered the domain of physically realizable polynomial-time computation.</p>

  <h3 id="sec-i-b">B. The P vs. NP Millennium Problem and Computational Tractability</h3>

  <p>At the heart of modern complexity theory stands the <b>P vs. NP</b> problem, formally articulated by Cook [1], Karp [2], and Levin [3] in the early 1970s. Informally, P comprises decision problems whose solutions can be <i>computed</i> efficiently, whereas NP comprises decision problems whose candidate solutions can be <i>verified</i> efficiently. Karp&rsquo;s landmark identification of 21 NP-complete problems&mdash;including Boolean Satisfiability (3-SAT), the Traveling Salesperson Problem (TSP), Graph Coloring, and Clique&mdash;revealed that thousands of critical optimization, scheduling, verification, and inference tasks share identical worst-case complexity: a polynomial-time algorithm for any single NP-complete problem would immediately collapse NP into P.</p>

  <p>Public discourse frequently conflates quantum computing with a silver bullet capable of solving NP-complete problems in polynomial time by &ldquo;evaluating all 2<sup><i>n</i></sup> possibilities simultaneously.&rdquo; A rigorous complexity-theoretic examination exposes this characterization as fundamentally flawed. Measurement collapse restricts an observer to extracting at most <i>n</i> classical bits from an <i>n</i>-qubit quantum register; harnessing quantum mechanics for asymptotic speedup demands orchestrating delicate <i>constructive and destructive interference</i> across probability amplitudes. Understanding precisely where interference succeeds&mdash;and where structural or oracle barriers render it powerless&mdash;is indispensable to mapping the true impact of BQP on the P vs. NP landscape.</p>

  <h3 id="sec-i-c">C. Research Objectives and Core Contributions</h3>

  <p>This paper addresses three central research questions regarding quantum tractability and structural complexity:</p>

  <ul class="l1">
    <li><b>Structural Placement:</b> How does BQP intersect P, BPP, NP, NP-complete, PH, QMA, QIP, and PSPACE under known unconditional theorems and oracle separations?
      <ul class="l2">
        <li><i>NP-Intermediate Carving:</i> Which mathematical structures (e.g., Abelian periodicity) enable exponential separations inside NP &cap; coNP?
          <ul class="l3">
            <li>Why do non-Abelian problems such as Graph Isomorphism and lattice SVP resist direct QFT-based attacks?</li>
          </ul>
        </li>
      </ul>
    </li>
    <li><b>Barriers to NP Collapse:</b> Why do unstructured black-box lower bounds (BBBV), QSETH fine-grained limits, and spectral-gap closures in adiabatic evolution prevent BQP from subsuming NP-complete problems?</li>
    <li><b>Physical and Applied Consequences:</b> How do surface-code fault-tolerance thresholds and hardware architectures mediate the transition from asymptotic BQP theory to real-world cryptographic disruption and scientific simulation?</li>
  </ul>

  <!-- ===================== SECTION II ===================== -->
  <h2 id="sec-ii">II. Foundations of Classical and Quantum Complexity Classes</h2>

  <p>To analyze how quantum computation alters computational tractability, we establish the formal definitions and inclusion hierarchy connecting classical deterministic, probabilistic, nondeterministic, and quantum polynomial-time complexity classes.</p>

  <h3 id="sec-ii-a">A. Deterministic and Nondeterministic Classes: P, NP, and NP-Completeness</h3>

  <p>A language <i>L</i> &sube; {{0, 1}}<sup>*</sup> belongs to <b>P</b> if there exists a deterministic Turing machine <i>M</i> and a polynomial <i>p</i>(<i>n</i>) such that for every input <i>x</i> of length <i>n</i>, <i>M</i>(<i>x</i>) halts within <i>p</i>(<i>n</i>) steps and accepts if and only if <i>x</i> &isin; <i>L</i>. Classic landmarks in P include shortest paths, linear programming, and&mdash;following the breakthrough Agrawal&ndash;Kayal&ndash;Saxena (AKS) algorithm [9]&mdash;primality testing.</p>

  <p>A language <i>L</i> belongs to <b>NP</b> if there exists a polynomial-time deterministic verifier <i>V</i> and polynomial <i>q</i>(<i>n</i>) such that:</p>

  <div class="eq-row">
    <span class="eq-body"><i>x</i> &isin; <i>L</i> &nbsp;&hArr;&nbsp; &exist;<i>w</i> &isin; {{0, 1}}<sup><i>q</i>(|<i>x</i>|)</sup> : <i>V</i>(<i>x</i>, <i>w</i>) = 1</span>
    <span class="eq-num">(1)</span>
  </div>

  <p>where <i>w</i> is a polynomial-size certificate (witness). A language <i>L</i> is <b>NP-hard</b> if every language <i>A</i> &isin; NP reduces to <i>L</i> via a deterministic polynomial-time Karp reduction (<i>A</i> &le;<sub><i>p</i></sub> <i>L</i>), and <b>NP-complete</b> if additionally <i>L</i> &isin; NP. Crucially, Ladner&rsquo;s Theorem [8] proves that if P &ne; NP, there necessarily exist infinitely many <b>NP-intermediate</b> languages residing strictly in NP &setminus; (P &cup; NP-complete). Integer factorization and Graph Isomorphism [28] have long served as the premier natural candidates for this NP-intermediate stratum.</p>

  <h3 id="sec-ii-b">B. Randomized Computation and BPP</h3>

  <p>Allowing a polynomial-time Turing machine access to unbiased random bits defines <b>BPP</b> (Bounded-Error Probabilistic Polynomial Time). A language <i>L</i> lies in BPP if there exists a polynomial-time probabilistic machine <i>M</i> such that for all <i>x</i>:</p>

  <div class="eq-row">
    <span class="eq-body"><i>x</i> &isin; <i>L</i> &rArr; Pr[<i>M</i>(<i>x</i>) = 1] &ge; 2/3, &nbsp;&nbsp; <i>x</i> &notin; <i>L</i> &rArr; Pr[<i>M</i>(<i>x</i>) = 1] &le; 1/3</span>
    <span class="eq-num">(2)</span>
  </div>

  <p>By Chernoff&ndash;Hoeffding amplification, repeating <i>M</i>(<i>x</i>) <i>k</i> times and taking a majority vote suppresses error exponentially to 2<sup>&minus;&Omega;(<i>k</i>)</sup>. Under standard circuit-lower-bound assumptions (Impagliazzo&ndash;Wigderson derandomization), theoretical computer scientists widely conjecture that <b>P = BPP</b>&mdash;meaning classical randomness does not fundamentally expand the boundary of polynomial-time tractability.</p>

  <h3 id="sec-ii-c">C. Formal Definition of BQP and Uniform Quantum Circuit Families</h3>

  <p>The class <b>BQP</b> generalizes BPP by replacing stochastic probability vectors (evolving via non-negative Markov matrices) with complex quantum state vectors (evolving via norm-preserving unitary transformations). Formally, a language <i>L</i> &sube; {{0, 1}}<sup>*</sup> belongs to BQP if there exists a <b>polynomial-time uniform family</b> of quantum circuits {{<i>Q</i><sub><i>n</i></sub>}}<sub><i>n</i>&ge;1</sub> built from a finite universal gate set (e.g., {{<i>H</i>, <i>S</i>, CNOT, <i>T</i>}}) containing at most <i>p</i>(<i>n</i>) gates such that on input state |<i>x</i>&rangle; &otimes; |0<sup><i>a</i>(<i>n</i>)</sup>&rangle;, measuring the designated output qubit yields:</p>

  <div class="eq-row">
    <span class="eq-body"><i>x</i> &isin; <i>L</i> &rArr; Pr[<i>Q</i><sub>|<i>x</i>|</sub>(<i>x</i>) = 1] &ge; 2/3, &nbsp;&nbsp; <i>x</i> &notin; <i>L</i> &rArr; Pr[<i>Q</i><sub>|<i>x</i>|</sub>(<i>x</i>) = 1] &le; 1/3</span>
    <span class="eq-num">(3)</span>
  </div>

  <p>The <b>uniformity condition</b>&mdash;requiring a classical polynomial-time Turing machine to output the classical description of <i>Q</i><sub><i>n</i></sub> given 1<sup><i>n</i></sup>&mdash;is indispensable; without uniformity, non-uniform circuit families could smuggle uncomputable advice strings into the gate layout. Furthermore, the choice of universal gate set is invariant up to polylogarithmic overhead by the Solovay&ndash;Kitaev theorem.</p>

  <h3 id="sec-ii-d">D. Structural Inclusions: P &sube; BPP &sube; BQP &sube; PP &sube; PSPACE</h3>

  <p>Unconditional complexity theory firmly anchors BQP between classical randomized computation and polynomial space:</p>

  <div class="eq-row">
    <span class="eq-body">P &nbsp;&sube;&nbsp; BPP &nbsp;&sube;&nbsp; BQP &nbsp;&sube;&nbsp; AWPP &nbsp;&sube;&nbsp; PP &nbsp;&sube;&nbsp; PSPACE</span>
    <span class="eq-num">(4)</span>
  </div>

  <p>The inclusion BPP &sube; BQP follows by simulating irreversible classical gates with reversible Toffoli gates and replacing coin flips with Hadamard-prepared |+&rangle; ancillas. Conversely, the upper bound BQP &sube; PSPACE&mdash;proven by Bernstein and Vazirani [4]&mdash;uses Feynman&rsquo;s path-integral formulation: the final amplitude of outcome |<i>y</i>&rangle; after a depth-<i>D</i> circuit <i>U</i><sub><i>D</i></sub> &#x22EF; <i>U</i><sub>1</sub> is a sum over exponentially many computational paths, which a classical machine can accumulate sequentially reusing only <i>O</i>(<i>n</i> &middot; <i>D</i>) polynomial space. Fortnow and Rogers refined this bound to BQP &sube; AWPP &sube; PP. Crucially, because PSPACE &ne; P remains unproven, <i>no unconditional proof of P &ne; BQP currently exists</i>&mdash;proving P &ne; BQP unconditionally would immediately prove P &ne; PSPACE. Venn Diagram&nbsp;1 illustrates the conjectured global topology of these classes, and Table&nbsp;1 summarizes their defining resources.</p>

  <div class="fig-wide">
    <img src="{fig_uri('fig01_complexity_venn.png')}" alt="Master Complexity Class Venn Diagram" />
    <div class="fig-cap"><b>Venn Diagram 1.</b> Conjectured Venn/Euler topology of classical and quantum complexity classes within PSPACE. BQP strictly encompasses P and BPP, carves into NP via Abelian Hidden Subgroup Problems (factoring and discrete logarithms), avoids NP-complete languages, and extends outside the classical Polynomial Hierarchy (PH) while residing inside QMA and PSPACE.</div>
  </div>

  <div class="table-wide">
    <table>
      <thead>
        <tr>
          <th>Class</th>
          <th>Machine / Physical Model</th>
          <th>Acceptance Criterion</th>
          <th>Representative Complete / Canonical Problems</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><b>P</b></td>
          <td>Deterministic Turing Machine</td>
          <td>Exact (0 or 1) in poly(<i>n</i>) time</td>
          <td>Primality (AKS), Linear Programming, Circuit Value (P-complete)</td>
        </tr>
        <tr>
          <td><b>BPP</b></td>
          <td>Probabilistic Turing Machine</td>
          <td>Two-sided bounded error (&le; 1/3)</td>
          <td>Polynomial Identity Testing (PIT), Miller&ndash;Rabin Primality</td>
        </tr>
        <tr>
          <td><b>NP</b></td>
          <td>Nondeterministic TM / Poly Verifier</td>
          <td>&exist; witness accepted in poly(<i>n</i>)</td>
          <td>3-SAT, TSP, Graph 3-Coloring (NP-complete); Factoring (in NP)</td>
        </tr>
        <tr>
          <td><b>BQP</b></td>
          <td>Uniform Poly-Size Quantum Circuit</td>
          <td>Born measurement error &le; 1/3</td>
          <td>Integer Factorization, Discrete Log, Hamiltonian Simulation, Forrelation</td>
        </tr>
        <tr>
          <td><b>QMA</b></td>
          <td>Quantum Verifier + Quantum Witness</td>
          <td>&exist;|&psi;&rangle; accepted w.p. &ge; 2/3</td>
          <td><i>k</i>-Local Hamiltonian Problem (<i>k</i> &ge; 2), Quantum Circuit Equivalence</td>
        </tr>
        <tr>
          <td><b>PSPACE</b></td>
          <td>Deterministic TM (Poly Tape)</td>
          <td>Exact in poly(<i>n</i>) space</td>
          <td>True Quantified Boolean Formulas (TQBF), Generalized Chess</td>
        </tr>
      </tbody>
    </table>
    <div class="table-cap"><b>Table 1.</b> Canonical Taxonomy of Classical and Quantum Complexity Classes.</div>
  </div>

  <p>To visualize why the polynomial-versus-exponential boundary governs practical tractability across classical and quantum computational models, Graph&nbsp;1 contrasts four canonical growth regimes&mdash;Classical Brute-Force NP <i>O</i>(2<sup><i>n</i></sup>), Quantum Unstructured Search <i>O</i>(2<sup><i>n</i>/2</sup>), Classical Polynomial P <i>O</i>(<i>n</i><sup>3</sup>), and Quantum Structured BQP <i>O</i>(<i>n</i><sup>2</sup>)&mdash;against the practical classical compute threshold (~10<sup>12</sup> elementary operations).</p>

  <div class="fig-wide">
    <img src="{fig_uri('fig15_classical_vs_bqp_regimes.png')}" alt="Asymptotic Complexity Scaling: Classical vs BQP Regimes" />
    <div class="fig-cap"><b>Graph 1.</b> Asymptotic complexity scaling across classical and quantum regimes from <i>n</i> = 4 to <i>n</i> = 40 bits/variables. While Grover&rsquo;s quadratic speedup <i>O</i>(2<sup><i>n</i>/2</sup>) delays exponential blowup relative to classical brute-force <i>O</i>(2<sup><i>n</i></sup>), only structured BQP algorithms achieving polynomial scaling <i>O</i>(<i>n</i><sup>2</sup>) remain safely below the practical classical compute limit as problem size grows.</div>
  </div>

  <!-- ===================== SECTION III ===================== -->
  <h2 id="sec-iii">III. Quantum Mechanics as a Computational Resource</h2>

  <p>Why does replacing classical probabilities in BPP with complex quantum amplitudes in BQP yield an apparent exponential leap in computational power for specific problems? Answering this requires examining the mathematical geometry of Hilbert space, phase interference, and non-Clifford entanglement.</p>

  <h3 id="sec-iii-a">A. Superposition, Bloch Geometry, and Complex Interference</h3>

  <p>A single classical probabilistic bit is described by a stochastic vector (<i>p</i><sub>0</sub>, <i>p</i><sub>1</sub>)<sup><i>T</i></sup> with <i>p</i><sub>0</sub>, <i>p</i><sub>1</sub> &ge; 0 and <i>p</i><sub>0</sub> + <i>p</i><sub>1</sub> = 1 (the &ell;<sub>1</sub> simplex). A single qubit, by contrast, is a unit vector in &Copf;<sup>2</sup> normalized under the &ell;<sub>2</sub> norm and parameterized geometrically by polar angle &theta; and azimuthal phase &phi; on the Bloch sphere (Fig.&nbsp;1a):</p>

  <div class="eq-row">
    <span class="eq-body">|&psi;&rangle; = cos(&theta;/2)|0&rangle; + <i>e</i><sup><i>i&phi;</i></sup> sin(&theta;/2)|1&rangle;, &nbsp;&nbsp; |&alpha;|<sup>2</sup> + |&beta;|<sup>2</sup> = 1</span>
    <span class="eq-num">(5)</span>
  </div>

  <p>When <i>n</i> qubits are combined, their joint state occupies the tensor-product Hilbert space (&Copf;<sup>2</sup>)<sup>&otimes;<i>n</i></sup> &cong; &Copf;<sup>2<sup><i>n</i></sup></sup>, requiring 2<sup><i>n</i></sup> complex amplitudes &alpha;<sub><i>x</i></sub> to specify a general pure state |&Psi;&rangle; = &Sigma;<sub><i>x</i>&isin;{{0,1}}<sup><i>n</i></sup></sub> &alpha;<sub><i>x</i></sub> |<i>x</i>&rangle;. Crucially, because amplitudes carry relative phases, two computational paths reaching the same basis state |<i>y</i>&rangle; with opposite amplitudes +&alpha; and &minus;&alpha; cancel completely (<i>destructive interference</i>), whereas aligned paths reinforce (<i>constructive interference</i>), as contrasted against strictly non-negative classical BPP probability addition in Fig.&nbsp;1(b).</p>

  <div class="fig-wide">
    <img src="{fig_uri('fig13_bloch_interference.png')}" alt="Bloch Sphere and Constructive vs Destructive Amplitude Interference" />
    <div class="fig-cap"><b>Fig 1.</b> Geometric and wave-interference foundations of BQP. (a) Single-qubit pure-state representation on the Bloch sphere parameterized by polar angle &theta; and relative phase &phi;. (b) Contrast between quantum complex amplitude interference (enabling destructive cancellation of erroneous computational paths) and classical BPP stochastic addition (where non-negative probabilities can never cancel).</div>
  </div>

  <h3 id="sec-iii-b">B. Entanglement, Clifford Simulability, and Magic States</h3>

  <p>A multi-qubit state |&Psi;&rangle; is <b>entangled</b> if it cannot be factored as a tensor product of single-qubit states |&psi;<sub>1</sub>&rangle; &otimes; &#x22EF; &otimes; |&psi;<sub><i>n</i></sub>&rangle;. Jozsa and Linden demonstrated that any pure-state quantum circuit whose entanglement remains bounded within constant-size blocks can be simulated classically in polynomial time. However, entanglement alone is <i>not sufficient</i> for exponential quantum advantage: by the <b>Gottesman&ndash;Knill Theorem</b> [32], arbitrarily deep circuits composed solely of Clifford gates ({{<i>H</i>, <i>S</i>, CNOT}}) generate maximal multi-party entanglement yet remain efficiently simulable in classical polynomial time via stabilizer tableaux! True BQP universality requires injecting non-Clifford &ldquo;magic&rdquo; resources (such as <i>T</i>-gates), whose count governs the classical simulation cost <i>O</i>(2<sup><i>c &middot; t</i></sup>) and fault-tolerant distillation overhead.</p>

  <h3 id="sec-iii-c">C. Unitary Evolution, Reversibility, and Measurement Collapse</h3>

  <p>Closed quantum evolution is strictly linear and reversible, governed by unitary matrices satisfying <i>U</i><sup>&dagger;</sup><i>U</i> = <i>I</i>. Linearity imposes stringent constraints&mdash;including the <b>No-Cloning Theorem</b> (forbidding arbitrary state duplication |&psi;&rangle;|0&rangle; &rarr; |&psi;&rangle;|&psi;&rangle;), which prevents quantum computers from trivially copying intermediate superpositions to run parallel measurements. Upon projective measurement in the computational basis, the exponentially large superposition collapses irreversibly to a single <i>n</i>-bit string <i>x</i> sampled with Born probability |&alpha;<sub><i>x</i></sub>|<sup>2</sup>.</p>

  <h3 id="sec-iii-d">D. Why Quantum Computing Is Not Simply &ldquo;Exponential Parallelism&rdquo;</h3>

  <p>A pervasive misconception asserts that evaluating a function <i>f</i> on a uniform superposition |<i>x</i>&rangle;|0&rangle; &rarr; 2<sup>&minus;<i>n</i>/2</sup> &Sigma;<sub><i>x</i></sub> |<i>x</i>&rangle;|<i>f</i>(<i>x</i>)&rangle; allows a quantum computer to &ldquo;inspect all 2<sup><i>n</i></sup> inputs at once&rdquo; and solve NP-complete problems effortlessly. In reality, measuring this state yields a <i>single</i> uniformly random pair (<i>x</i>, <i>f</i>(<i>x</i>))&mdash;no better than flipping <i>n</i> classical coins and evaluating <i>f</i> once. By Holevo&rsquo;s Theorem, an <i>n</i>-qubit state can transmit at most <i>n</i> classical bits of accessible information. Consequently, a quantum algorithm achieves speedup <i>only</i> when it exploits global mathematical structure in <i>f</i> to steer constructive interference onto the correct answer while cancelling wrong answers prior to measurement.</p>

  <!-- ===================== SECTION IV ===================== -->
  <h2 id="sec-iv">IV. Exponential Quantum Speedups and NP-Intermediate Boundaries</h2>

  <p>The sharpest evidence that BQP genuinely expands the frontier of tractability beyond P comes from polynomial-time quantum algorithms for algebraic problems residing in NP &cap; coNP that have resisted decades of classical cryptanalytic attack.</p>

  <h3 id="sec-iv-a">A. Shor&rsquo;s Algorithm, Period Finding, and the Quantum Fourier Transform</h3>

  <p>Given an odd composite integer <i>N</i> of bit-length <i>n</i> = &lceil;log<sub>2</sub> <i>N</i>&rceil;, Peter Shor [5] showed that factoring <i>N</i> reduces in classical randomized polynomial time to finding the multiplicative <b>order</b> (period) <i>r</i> of a random coprime base <i>a</i> modulo <i>N</i>, i.e., the smallest positive integer <i>r</i> satisfying <i>a</i><sup><i>r</i></sup> &equiv; 1 (mod <i>N</i>). Whenever <i>r</i> is even and <i>a</i><sup><i>r</i>/2</sup> <span style="font-family: 'DejaVu Serif', 'STIXGeneral', 'Apple Symbols', serif;">&#x2262;</span> &minus;1 (mod <i>N</i>), computing gcd(<i>a</i><sup><i>r</i>/2</sup> &plusmn; 1, <i>N</i>) via Euclid&rsquo;s algorithm yields a non-trivial factor of <i>N</i> with probability at least 1/2.</p>

  <p>Shor&rsquo;s quantum core computes the period <i>r</i> by applying the <b>Quantum Fourier Transform (QFT)</b> over &Zopf;<sub><i>Q</i></sub> (with <i>Q</i> = 2<sup><i>t</i></sup> &gt; <i>N</i><sup>2</sup>):</p>

  <div class="eq-row">
    <span class="eq-body">QFT<sub><i>Q</i></sub> |<i>x</i>&rangle; = <i>Q</i><sup>&minus;1/2</sup> &Sigma;<sub><i>k</i>=0</sub><sup><i>Q</i>&minus;1</sup> <i>e</i><sup>2&pi;<i>i x k</i> / <i>Q</i></sup> |<i>k</i>&rangle;</span>
    <span class="eq-num">(6)</span>
  </div>

  <p>While a classical Fast Fourier Transform over a vector of dimension <i>Q</i> = 2<sup>2<i>n</i></sup> requires <i>O</i>(<i>Q</i> log <i>Q</i>) = <i>O</i>(<i>n</i> 2<sup>2<i>n</i></sup>) operations, the QFT decomposes recursively into merely <i>O</i>(<i>n</i><sup>2</sup>) Hadamard and controlled-phase gates (or <i>O</i>(<i>n</i> log <i>n</i>) approximate gates). As illustrated in Fig.&nbsp;2, the quantum circuit prepares a uniform superposition over <i>x</i> &isin; {{0, &hellip;, <i>Q</i>&minus;1}}, coherently evaluates modular exponentiation |<i>x</i>&rangle;|1&rangle; &rarr; |<i>x</i>&rangle;|<i>a</i><sup><i>x</i></sup> mod <i>N</i>&rangle;, and applies QFT<sup>&dagger;</sup> to the counting register. Periodic repetitions spaced by <i>r</i> interfere constructively at integer multiples of <i>Q</i>/<i>r</i>, allowing classical continued-fraction expansion to recover <i>r</i> in total gate complexity &Otilde;(<i>n</i><sup>2</sup>) &isin; BQP.</p>

  <div class="fig-wide">
    <img src="{fig_uri('fig04_shor_qft_circuit.png')}" alt="Quantum Circuit Architecture of Shor's Algorithm" />
    <div class="fig-cap"><b>Fig 2.</b> End-to-end quantum circuit architecture of Shor&rsquo;s order-finding routine. Hadamard gates initialize a uniform superposition over <i>t</i> &approx; 2<i>n</i> counting qubits, controlled modular exponentiation entangles periodic residues <i>a</i><sup><i>x</i></sup> mod <i>N</i>, inverse QFT concentrates probability mass at peaks near <i>sQ</i>/<i>r</i>, and classical continued fractions extract the period <i>r</i> in polynomial time.</div>
  </div>

  <h3 id="sec-iv-b">B. Discrete Logarithms and Abelian vs. Non-Abelian Hidden Subgroup Problems</h3>

  <p>Both Simon&rsquo;s problem [10], integer factorization, and elliptic-curve discrete logarithms are unified under a single algebraic framework: the <b>Hidden Subgroup Problem (HSP)</b>. Given a finitely generated group <i>G</i> and an oracle function <i>f</i> : <i>G</i> &rarr; <i>S</i> that is constant on cosets of an unknown subgroup <i>H</i> &le; <i>G</i> and distinct across different cosets, the goal is to output a generating set for <i>H</i>:</p>

  <ul class="l1">
    <li><b>Abelian HSP (In BQP):</b> When <i>G</i> is commutative (e.g., &Zopf;<sub>2</sub><sup><i>n</i></sup> for Simon&rsquo;s problem, &Zopf; for Shor&rsquo;s order finding, &Zopf;<sub><i>p</i>&minus;1</sub> &times; &Zopf;<sub><i>p</i>&minus;1</sub> for discrete logarithms), Fourier sampling over <i>G</i> recovers <i>H</i> in polynomial quantum time.
      <ul class="l2">
        <li><i>Pell&rsquo;s Equation &amp; Class Groups:</i> Hallgren extended QFT period finding to irrational periods over &Ropf;, placing Pell&rsquo;s equation and principal ideal testing into BQP.</li>
      </ul>
    </li>
    <li><b>Non-Abelian HSP (Open &amp; Resistant):</b> Extending Fourier sampling to non-commutative groups encounters fundamental representation-theoretic obstructions:
      <ul class="l2">
        <li><i>Symmetric Group S<sub>n</sub> (Graph Isomorphism):</i> Moore, Russell, and Schulman proved that standard weak Fourier sampling fails to distinguish conjugate involutions in <i>S</i><sub><i>n</i></sub>, leaving Graph Isomorphism outside known BQP algorithms (though classically in quasipolynomial time via Babai [28]).</li>
        <li><i>Dihedral Group D<sub>N</sub> (Lattice SVP / LWE):</i> Regev showed that an efficient quantum algorithm for the Dihedral HSP would solve unique-SVP on lattices. Kuperberg&rsquo;s sub-exponential 2<sup><i>O</i>(&radic;<i>n</i>)</sup> sieve remains the best known quantum attack, underpinning the security of NIST post-quantum lattice cryptography.</li>
      </ul>
    </li>
  </ul>

  <h3 id="sec-iv-c">C. Asymptotic Crossover Analysis: GNFS vs. Quantum Period Finding</h3>

  <p>The fastest known classical algorithm for factoring general <i>n</i>-bit integers is the <b>General Number Field Sieve (GNFS)</b>, whose heuristic asymptotic complexity is sub-exponential in <i>n</i>:</p>

  <div class="eq-row">
    <span class="eq-body"><i>T</i><sub>GNFS</sub>(<i>n</i>) = exp( (64/9)<sup>1/3</sup> (<i>n</i> ln 2)<sup>1/3</sup> (ln(<i>n</i> ln 2))<sup>2/3</sup> (1 + <i>o</i>(1)) )</span>
    <span class="eq-num">(7)</span>
  </div>

  <p>By contrast, Shor&rsquo;s algorithm scales polynomially as <i>O</i>(<i>n</i><sup>2</sup> log <i>n</i>) using Sch&ouml;nhage&ndash;Strassen multiplication. Graph&nbsp;2(a) contrasts these curves across <i>n</i> &isin; [128, 4096]: at RSA-2048, GNFS requires roughly 10<sup>35</sup> elementary operations&mdash;far exceeding planetary classical compute&mdash;whereas Shor&rsquo;s algorithm requires on the order of 10<sup>9</sup> logical gate operations, an exponential chasm exceeding 25 orders of magnitude. Graph&nbsp;2(b) immediately juxtaposes this with unstructured NP-complete search, where Grover&rsquo;s quadratic speedup still tracks an exponential trajectory. Table&nbsp;2 summarizes classical versus quantum scaling across canonical algorithmic families.</p>

  <div class="fig-wide">
    <img src="{fig_uri('fig02_asymptotic_scaling.png')}" alt="Asymptotic Scaling: GNFS vs Shor and Brute Force vs Grover" />
    <div class="fig-cap"><b>Graph 2.</b> Logarithmic asymptotic scaling comparison. (a) For integer factorization, Shor&rsquo;s <i>O</i>(<i>n</i><sup>2</sup> log <i>n</i>) BQP algorithm opens an exponential gap exceeding 25 orders of magnitude over the classical General Number Field Sieve (GNFS) at RSA-2048. (b) For unstructured NP-complete search over <i>N</i> = 2<sup><i>m</i></sup> assignments, Grover&rsquo;s &Theta;(2<sup><i>m</i>/2</sup>) algorithm remains firmly exponential, preserving the P vs. NP barrier.</div>
  </div>

  <div class="table-wide">
    <table>
      <thead>
        <tr>
          <th>Computational Problem</th>
          <th>Best Classical Complexity</th>
          <th>Best Quantum (BQP) Complexity</th>
          <th>Speedup Class</th>
          <th>Impact on P vs. NP</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><b>Integer Factorization</b> (<i>n</i>-bit)</td>
          <td>exp(<i>O</i>(<i>n</i><sup>1/3</sup> log<sup>2/3</sup> <i>n</i>)) (GNFS)</td>
          <td><i>O</i>(<i>n</i><sup>2</sup> log <i>n</i>) (Shor [5])</td>
          <td>Super-polynomial</td>
          <td>Places factoring in BQP &cap; NP</td>
        </tr>
        <tr>
          <td><b>Discrete Logarithm</b> (ECC / &Zopf;<sub><i>p</i></sub><sup>*</sup>)</td>
          <td><i>O</i>(2<sup><i>n</i>/2</sup>) (Pollard Rho on ECC)</td>
          <td><i>O</i>(<i>n</i><sup>3</sup>) (Shor [5])</td>
          <td>Exponential</td>
          <td>Breaks ECC / DH in BQP</td>
        </tr>
        <tr>
          <td><b>Unstructured Search</b> (<i>N</i> = 2<sup><i>m</i></sup>)</td>
          <td>&Theta;(2<sup><i>m</i></sup>)</td>
          <td>&Theta;(2<sup><i>m</i>/2</sup>) (Grover [6])</td>
          <td>Polynomial (Quadratic)</td>
          <td>No collapse of NP-complete</td>
        </tr>
        <tr>
          <td><b>3-SAT</b> (<i>m</i> variables, worst-case)</td>
          <td><i>O</i>(1.307<sup><i>m</i></sup>) (PPSZ)</td>
          <td><i>O</i>(1.143<sup><i>m</i></sup>) (Grover-PPSZ)</td>
          <td>Polynomial (Quadratic)</td>
          <td>Remains exponential in <i>m</i></td>
        </tr>
        <tr>
          <td><b>Quantum Hamiltonian Sim.</b></td>
          <td><i>O</i>(2<sup><i>n</i></sup>) (Exact diagonalization)</td>
          <td><i>O</i>(poly(<i>n</i>, <i>t</i>, 1/&epsilon;)) (Qubitization)</td>
          <td>Exponential</td>
          <td>Refutes classical ECTT</td>
        </tr>
        <tr>
          <td><b>Forrelation</b> (<i>N</i> = 2<sup><i>n</i></sup> oracle)</td>
          <td>&Omega;(&radic;<i>N</i> / log <i>N</i>) (Outside PH)</td>
          <td><b>1 Query</b> (Raz&ndash;Tal [12])</td>
          <td>Exponential (Oracle)</td>
          <td>Separates BQP from PH</td>
        </tr>
      </tbody>
    </table>
    <div class="table-cap"><b>Table 2.</b> Asymptotic Complexity Benchmarks: Best-Known Classical vs. Quantum BQP Algorithms.</div>
  </div>

  <!-- ===================== SECTION V ===================== -->
  <h2 id="sec-v">V. Unstructured Search, Oracle Barriers, and NP-Complete Resistance</h2>

  <p>Having witnessed Shor&rsquo;s dramatic exponential speedup, a natural question arises: can a similar quantum interference strategy solve 3-SAT or other NP-complete problems in polynomial time? The definitive black-box answer&mdash;established through Grover&rsquo;s algorithm and the BBBV lower bound&mdash;is a resounding <i>no</i>.</p>

  <h3 id="sec-v-a">A. Grover&rsquo;s Algorithm and Geometric Amplitude Amplification</h3>

  <p>Consider an unstructured search space of size <i>N</i> = 2<sup><i>m</i></sup> equipped with a black-box phase oracle <i>O</i><sub><i>f</i></sub> |<i>x</i>&rangle; = (&minus;1)<sup><i>f</i>(<i>x</i>)</sup> |<i>x</i>&rangle; marking <i>M</i> &ge; 1 solutions where <i>f</i>(<i>x</i>) = 1. Lov Grover [6] constructed an iterative unitary operator <i>G</i> = (2|<i>s</i>&rangle;&langle;<i>s</i>| &minus; <i>I</i>) <i>O</i><sub><i>f</i></sub> (inversion about the mean preceded by phase flip) that rotates the initial uniform superposition |<i>s</i>&rangle; = cos(&theta;)|&alpha;&rangle; + sin(&theta;)|&beta;&rangle; within the two-dimensional subspace spanned by non-solutions |&alpha;&rangle; and marked solutions |&beta;&rangle;, where sin(&theta;) = &radic;(<i>M</i>/<i>N</i>). After <i>k</i> iterations:</p>

  <div class="eq-row">
    <span class="eq-body"><i>G</i><sup><i>k</i></sup> |<i>s</i>&rangle; = cos((2<i>k</i> + 1)&theta;) |&alpha;&rangle; + sin((2<i>k</i> + 1)&theta;) |&beta;&rangle;, &nbsp;&nbsp; <i>k</i><sup>*</sup> &approx; (&pi;/4)&radic;(<i>N</i>/<i>M</i>)</span>
    <span class="eq-num">(8)</span>
  </div>

  <p>As shown in Graph&nbsp;3, each iteration advances the state vector by angle 2&theta;, driving measurement probability sin<sup>2</sup>((2<i>k</i> + 1)&theta;) arbitrarily close to 1.0 in &Theta;(&radic;<i>N</i>) queries (before over-rotating periodically). Applied generically to any NP-complete problem with <i>m</i> Boolean variables, Grover&rsquo;s algorithm accelerates brute-force search from <i>O</i>(2<sup><i>m</i></sup>) to <i>O</i>(2<sup><i>m</i>/2</sup>)&mdash;and accelerates backtracking/PPSZ solvers for 3-SAT from <i>O</i>(1.307<sup><i>m</i></sup>) to roughly <i>O</i>(1.143<sup><i>m</i></sup>). While valuable for moderate problem sizes, halving the exponent preserves exponential growth and <i>does not move NP-complete problems into BQP</i>.</p>

  <div class="fig-wide">
    <img src="{fig_uri('fig05_grover_amplitude.png')}" alt="Grover Geometric Rotation and Amplitude Oscillation" />
    <div class="fig-cap"><b>Graph 3.</b> Geometric mechanics of Grover&rsquo;s amplitude amplification. (a) Each Grover iterate <i>G</i> performs a rotation by 2&theta; in the 2D subspace spanned by unmarked states |&alpha;&rangle; and marked states |&beta;&rangle;. (b) For <i>N</i> = 256, <i>M</i> = 1, success probability peaks at <i>P</i> &approx; 0.999 after <i>k</i><sup>*</sup> = 12 iterations before oscillating due to over-rotation.</div>
  </div>

  <h3 id="sec-v-b">B. The BBBV Lower Bound: Optimality of &Omega;(&radic;N) in the Black-Box Model</h3>

  <p>Could a cleverer quantum circuit outperform Grover&rsquo;s &Theta;(&radic;<i>N</i>) scaling on unstructured search? In 1997, Bennett, Bernstein, Brassard, and Vazirani (BBBV) proved that Grover&rsquo;s quadratic speedup is <b>asymptotically optimal</b> [7]. Using the <b>hybrid argument</b>, they bounded the total Euclidean distance between the final quantum state |&psi;<sub><i>T</i></sub>&rangle; after <i>T</i> queries to the empty oracle and the state |&psi;<sub><i>T</i></sub><sup>(<i>y</i>)</sup>&rangle; when a single random item <i>y</i> is marked:</p>

  <div class="eq-row">
    <span class="eq-body">&Sigma;<sub><i>y</i>=1</sub><sup><i>N</i></sup> &Vert; |&psi;<sub><i>T</i></sub>&rangle; &minus; |&psi;<sub><i>T</i></sub><sup>(<i>y</i>)</sup>&rangle; &Vert;<sup>2</sup> &nbsp;&le;&nbsp; 4<i>T</i><sup>2</sup> &nbsp;&rArr;&nbsp; <i>T</i> = &Omega;(&radic;<i>N</i>)</span>
    <span class="eq-num">(9)</span>
  </div>

  <p>Because the sum of squared query magnitudes across all <i>N</i> basis states is conserved by unitarity (&Sigma;<sub><i>y</i></sub> |&alpha;<sub><i>t</i>,<i>y</i></sub>|<sup>2</sup> = 1), any <i>T</i>-query algorithm can distinguish a randomly hidden solution from the empty oracle with constant probability only if <i>T</i> &ge; &Omega;(&radic;<i>N</i>). This result establishes an immediate relativized corollary: <b>relative to a random oracle <i>A</i>, NP<sup><i>A</i></sup> &nsub; BQP<sup><i>A</i></sup> with probability 1</b>. Consequently, any hypothetical quantum algorithm solving NP-complete problems in polynomial time <i>must</i> be non-relativizing&mdash;it must dissect the internal Boolean-formula syntax of 3-SAT rather than treating verification as an opaque black box.</p>

  <h3 id="sec-v-c">C. Relativization, Oracle Separations, and Raz&ndash;Tal (BQP vs. PH)</h3>

  <p>Just as Baker, Gill, and Solovay [11] demonstrated that relativizing proof techniques cannot resolve P vs. NP, quantum oracle separations have illuminated the upper boundary of BQP relative to classical complexity hierarchies. For over 25 years, a celebrated open question posed by Bernstein and Vazirani [4] and Aaronson [15] asked whether BQP could even be contained inside the entire classical <b>Polynomial Hierarchy (PH)</b>.</p>

  <p>In a landmark 2019 breakthrough, Ran Raz and Avishay Tal resolved this question relative to an oracle [12] using the <b>Forrelation</b> problem: given black-box access to two Boolean functions <i>f</i>, <i>g</i> : {{&minus;1, 1}}<sup><i>n</i></sup> &rarr; {{&minus;1, 1}}, decide whether <i>f</i> is strongly correlated with the Boolean Fourier transform of <i>g</i>:</p>

  <div class="eq-row">
    <span class="eq-body">&Phi;<sub><i>f</i>,<i>g</i></sub> = 2<sup>&minus;3<i>n</i>/2</sup> &Sigma;<sub><i>x</i>,<i>y</i> &isin; {{0,1}}<sup><i>n</i></sup></sub> <i>f</i>(<i>x</i>) (&minus;1)<sup><i>x</i> &middot; <i>y</i></sup> <i>g</i>(<i>y</i>)</span>
    <span class="eq-num">(10)</span>
  </div>

  <p>A quantum computer estimates &Phi;<sub><i>f</i>,<i>g</i></sub> in a <b>single quantum query</b> via the circuit <i>H</i><sup>&otimes;<i>n</i></sup> <i>O</i><sub><i>g</i></sub> <i>H</i><sup>&otimes;<i>n</i></sup> <i>O</i><sub><i>f</i></sub> <i>H</i><sup>&otimes;<i>n</i></sup>, whereas Raz and Tal proved that constant-depth classical AC<sup>0</sup> circuits of quasipolynomial size fail to distinguish Forrelated distributions from uniform randomness&mdash;yielding an oracle <i>A</i> such that <b>BQP<sup><i>A</i></sup> &nsub; PH<sup><i>A</i></sup></b>. Graph&nbsp;4 contrasts classical and quantum query complexities across these structured and unstructured oracle landmarks, demonstrating why exponential quantum advantage depends strictly on global spectral correlation rather than raw search.</p>

  <div class="fig-wide">
    <img src="{fig_uri('fig06_query_complexity_landscape.png')}" alt="Classical vs Quantum Query Complexity Across Structured and Unstructured Oracles" />
    <div class="fig-cap"><b>Graph 4.</b> Logarithmic query complexity comparison at <i>n</i> = 20 (<i>N</i> = 2<sup>20</sup>) across six foundational oracle problems. Exponential separations arise exclusively on promise problems with global spectral/algebraic structure (Deutsch&ndash;Jozsa [27], Simon [10], Forrelation [12]), whereas total Boolean functions (Parity) and unstructured search (Grover/BBBV [7]) yield at most polynomial speedups.</div>
  </div>
</main>

{part2}
</div>
</body>
</html>
"""


def main() -> None:
    html = build_html()
    html = html.replace("__WM_NPTEL__", asset_uri("watermark_nptel.png"))
    html = html.replace("__WM_IEEE__", asset_uri("watermark_ieee.png"))
    HTML_OUT.write_text(html, encoding="utf-8")
    weasyprint.HTML(string=html, base_url=str(ROOT)).write_pdf(str(PDF_OUT))
    reader = PdfReader(str(PDF_OUT))
    print(f"Compiled {PDF_OUT.name} cleanly: {len(reader.pages)} pages ({PDF_OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
