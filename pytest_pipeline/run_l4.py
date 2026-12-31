#!/usr/bin/env python3
"""Enterprise L4 Pytest Pipeline CLI Orchestrator."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from reporting.dashboard import generate_html_dashboard

PIPELINE_ROOT = Path(__file__).resolve().parent
REPORTS_DIR = PIPELINE_ROOT / "reports"
LEVEL_ORDER = ("L0", "L1", "L2", "L3", "L4")


def build_marker_expr(level: str, up_to: str | None, project: str | None) -> str | None:
    parts: list[str] = []
    if up_to:
        idx = LEVEL_ORDER.index(up_to.upper())
        lvls = [l.lower() for l in LEVEL_ORDER[: idx + 1]]
        parts.append("(" + " or ".join(lvls) + ")")
    elif level.upper() != "ALL":
        parts.append(level.lower())

    if project:
        parts.append(f"project_{project.lower()}")

    return " and ".join(parts) if parts else None


def render_summary(console: Console, report_path: Path) -> int:
    if not report_path.exists():
        console.print("[bold red]No l4_report.json generated.[/bold red]")
        return 1

    data = json.loads(report_path.read_text(encoding="utf-8"))
    totals = data["totals"]
    levels = data["levels"]

    table = Table(title="Pytest L4 Quality Gate Summary", show_lines=True)
    table.add_column("Level", style="bold cyan")
    table.add_column("Total", justify="right")
    table.add_column("Passed", justify="right", style="green")
    table.add_column("Failed", justify="right", style="red")
    table.add_column("Skipped", justify="right", style="yellow")
    table.add_column("Pass Rate", justify="right")
    table.add_column("Duration", justify="right")
    table.add_column("Gate", justify="center")

    for lvl in LEVEL_ORDER:
        row = levels.get(lvl, {})
        if row.get("total", 0) == 0:
            continue
        gate = "[bold green]PASS[/bold green]" if row["gate_status"] == "PASS" else "[bold red]FAIL[/bold red]"
        table.add_row(
            lvl,
            str(row["total"]),
            str(row["passed"]),
            str(row["failed"]),
            str(row["skipped"]),
            f"{row['pass_rate']:.1f}%",
            f"{row['duration_ms']:.1f} ms",
            gate,
        )

    console.print()
    console.print(table)

    overall = totals["overall_gate"]
    color = "green" if overall == "PASS" else "red"
    console.print(
        Panel(
            f"[bold {color}]OVERALL L4 GATE: {overall}[/bold {color}]  |  "
            f"Passed: {totals['passed']}/{totals['total']} ({totals['pass_rate']:.1f}%)  |  "
            f"Duration: {data['duration_s']:.2f}s\n"
            f"JUnit XML : {REPORTS_DIR / 'junit.xml'}\n"
            f"JSON Data : {report_path}\n"
            f"Dashboard : {REPORTS_DIR / 'l4_dashboard.html'}",
            border_style=color,
        )
    )
    return 0 if overall == "PASS" else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Pytest L4 Multi-Layer Testing Pipeline.")
    parser.add_argument("--level", default="ALL", choices=["ALL", "L0", "L1", "L2", "L3", "L4"], help="Single test level or ALL")
    parser.add_argument("--up-to", default=None, choices=["L0", "L1", "L2", "L3", "L4"], help="Run cumulatively from L0 up to level")
    parser.add_argument("--project", default=None, help="Filter by project tag (e.g., subway, 2048, chess, chudnovsky, causal)")
    parser.add_argument("--parallel", action="store_true", help="Run tests in parallel using pytest-xdist (-n auto)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose pytest output")
    parser.add_argument("--no-html", action="store_true", help="Skip generating HTML dashboard")
    args = parser.parse_args()

    console = Console()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    junit_path = REPORTS_DIR / "junit.xml"
    report_json = REPORTS_DIR / "l4_report.json"
    dashboard_html = REPORTS_DIR / "l4_dashboard.html"

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        f"--junitxml={junit_path}",
    ]
    if args.verbose:
        cmd.append("-vv")
    if args.parallel:
        cmd.extend(["-n", "auto"])

    marker_expr = build_marker_expr(args.level, args.up_to, args.project)
    if marker_expr:
        cmd.extend(["-m", marker_expr])

    console.print(f"[bold cyan]Executing L4 Pipeline:[/bold cyan] {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(PIPELINE_ROOT))

    if report_json.exists() and not args.no_html:
        generate_html_dashboard(report_json, dashboard_html)

    gate_rc = render_summary(console, report_json)
    return proc.returncode if proc.returncode != 0 else gate_rc


if __name__ == "__main__":
    raise SystemExit(main())
