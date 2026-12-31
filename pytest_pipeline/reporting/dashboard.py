"""Self-contained Executive HTML Dashboard generator for the Pytest L4 Pipeline."""

from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path
from typing import Any


def generate_html_dashboard(report_json_path: Path, output_html_path: Path) -> Path:
    data: dict[str, Any] = json.loads(report_json_path.read_text(encoding="utf-8"))
    totals = data["totals"]
    levels = data["levels"]
    tests = data["tests"]

    ts_str = dt.datetime.fromtimestamp(data["timestamp_epoch"]).strftime("%Y-%m-%d %H:%M:%S")
    overall_pass = totals["overall_gate"] == "PASS"
    badge_cls = "badge-pass" if overall_pass else "badge-fail"

    level_meta = {
        "L0": "Static Syntax, AST & Artifact Integrity",
        "L1": "Deterministic Isolated Unit Tests",
        "L2": "Cross-Module Integration & C++ ABI",
        "L3": "Property-Based (Hypothesis) & Fuzzing",
        "L4": "Performance SLAs, Soak & Native Gates",
    }

    level_rows_html = []
    for lvl in ("L0", "L1", "L2", "L3", "L4"):
        info = levels.get(lvl, {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "pass_rate": 100.0, "duration_ms": 0.0, "gate_status": "PASS"})
        st_cls = "badge-pass" if info["gate_status"] == "PASS" else "badge-fail"
        level_rows_html.append(
            f"""
            <tr>
              <td><strong>{lvl}</strong></td>
              <td>{html.escape(level_meta[lvl])}</td>
              <td>{info['total']}</td>
              <td class="num-pass">{info['passed']}</td>
              <td class="num-fail">{info['failed']}</td>
              <td>{info['skipped']}</td>
              <td>{info['pass_rate']:.1f}%</td>
              <td>{info['duration_ms']:.1f} ms</td>
              <td><span class="badge {st_cls}">{info['gate_status']}</span></td>
            </tr>
            """
        )

    sla_rows_html = []
    for t in tests:
        for k, v in t.get("sla_metrics", {}).items():
            label = k.replace("sla_", "").replace("_ms", "")
            st_cls = "badge-pass" if t["outcome"] == "passed" else "badge-fail"
            sla_rows_html.append(
                f"""
                <tr>
                  <td><code>{html.escape(label)}</code></td>
                  <td>{html.escape(t['project'])}</td>
                  <td><strong>{v} ms</strong></td>
                  <td><span class="badge {st_cls}">{t['outcome'].upper()}</span></td>
                </tr>
                """
            )
    if not sla_rows_html:
        sla_rows_html.append('<tr><td colspan="4" class="muted">No L4 SLA metrics recorded in this run.</td></tr>')

    test_rows_html = []
    for t in tests:
        out = t["outcome"].upper()
        st_cls = "badge-pass" if out == "PASSED" else ("badge-skip" if out == "SKIPPED" else "badge-fail")
        err_block = f"<pre class='err'>{html.escape(t['longrepr'])}</pre>" if t.get("longrepr") else ""
        test_rows_html.append(
            f"""
            <tr>
              <td><span class="pill">{html.escape(t['level'])}</span></td>
              <td>{html.escape(t['project'])}</td>
              <td><code>{html.escape(t['nodeid'])}</code>{err_block}</td>
              <td>{t['duration_ms']:.2f} ms</td>
              <td><span class="badge {st_cls}">{out}</span></td>
            </tr>
            """
        )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Pytest L4 Software Testing Pipeline — Quality Gate Report</title>
<style>
  :root {{
    --bg: #0b1020; --card: #121933; --border: #232f57;
    --text: #e6ecff; --muted: #8ea0d0; --pass: #22c55e; --fail: #ef4444; --skip: #f59e0b; --accent: #38bdf8;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); padding: 28px; }}
  .wrap {{ max-width: 1240px; margin: 0 auto; }}
  header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 24px; }}
  h1 {{ margin: 0; font-size: 1.65rem; letter-spacing: 0.3px; }}
  .sub {{ color: var(--muted); font-size: 0.9rem; margin-top: 4px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; margin-bottom: 26px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }}
  .kpi-label {{ color: var(--muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.8px; }}
  .kpi-val {{ font-size: 1.9rem; font-weight: 700; margin-top: 6px; }}
  h2 {{ font-size: 1.15rem; margin: 26px 0 12px; color: var(--accent); }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}
  th, td {{ padding: 11px 14px; text-align: left; border-bottom: 1px solid var(--border); font-size: 0.9rem; vertical-align: top; }}
  th {{ background: #162042; color: var(--muted); font-weight: 600; text-transform: uppercase; font-size: 0.76rem; letter-spacing: 0.6px; }}
  tr:last-child td {{ border-bottom: none; }}
  .badge {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 0.75rem; }}
  .badge-pass {{ background: rgba(34,197,94,0.16); color: var(--pass); border: 1px solid rgba(34,197,94,0.4); }}
  .badge-fail {{ background: rgba(239,68,68,0.18); color: var(--fail); border: 1px solid rgba(239,68,68,0.45); }}
  .badge-skip {{ background: rgba(245,158,11,0.16); color: var(--skip); border: 1px solid rgba(245,158,11,0.4); }}
  .pill {{ background: #1e2b58; color: var(--accent); padding: 2px 8px; border-radius: 6px; font-weight: 700; font-size: 0.75rem; }}
  .num-pass {{ color: var(--pass); font-weight: 600; }}
  .num-fail {{ color: var(--fail); font-weight: 600; }}
  .muted {{ color: var(--muted); }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.83rem; color: #cbd5ff; }}
  pre.err {{ margin: 8px 0 0; padding: 10px; background: #0a0d1a; border: 1px solid #4c1d24; border-radius: 6px; color: #fca5a5; white-space: pre-wrap; font-size: 0.78rem; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Pytest L4 Software Testing Pipeline</h1>
      <div class="sub">Workspace: <code>{html.escape(data['workspace_root'])}</code> &middot; Generated: {ts_str}</div>
    </div>
    <div><span class="badge {badge_cls}" style="font-size:1rem;padding:8px 18px;">L4 GATE: {totals['overall_gate']}</span></div>
  </header>

  <section class="grid">
    <div class="card"><div class="kpi-label">Total Checks</div><div class="kpi-val">{totals['total']}</div></div>
    <div class="card"><div class="kpi-label">Passed</div><div class="kpi-val num-pass">{totals['passed']}</div></div>
    <div class="card"><div class="kpi-label">Failed</div><div class="kpi-val num-fail">{totals['failed']}</div></div>
    <div class="card"><div class="kpi-label">Pass Rate</div><div class="kpi-val">{totals['pass_rate']:.1f}%</div></div>
    <div class="card"><div class="kpi-label">Wall Duration</div><div class="kpi-val">{data['duration_s']:.2f}s</div></div>
  </section>

  <h2>Quality Gate Matrix (L0 &ndash; L4)</h2>
  <table>
    <thead><tr><th>Level</th><th>Layer Scope</th><th>Total</th><th>Pass</th><th>Fail</th><th>Skip</th><th>Rate</th><th>Time</th><th>Gate</th></tr></thead>
    <tbody>{''.join(level_rows_html)}</tbody>
  </table>

  <h2>L4 Performance SLA Telemetry</h2>
  <table>
    <thead><tr><th>SLA Benchmark</th><th>Project</th><th>Measured Latency</th><th>Status</th></tr></thead>
    <tbody>{''.join(sla_rows_html)}</tbody>
  </table>

  <h2>Execution Ledger</h2>
  <table>
    <thead><tr><th>Level</th><th>Project</th><th>Test Node</th><th>Duration</th><th>Outcome</th></tr></thead>
    <tbody>{''.join(test_rows_html)}</tbody>
  </table>
</div>
</body>
</html>
"""
    output_html_path.parent.mkdir(parents=True, exist_ok=True)
    output_html_path.write_text(doc, encoding="utf-8")
    return output_html_path
