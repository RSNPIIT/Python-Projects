"""Root Pytest L4 Pipeline configuration, isolated project loader, and telemetry hooks."""

from __future__ import annotations

import contextlib
import importlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Iterator

import pytest
import yaml

PIPELINE_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = PIPELINE_ROOT.parent
GATES_FILE = PIPELINE_ROOT / "quality_gates.yaml"
REPORTS_DIR = PIPELINE_ROOT / "reports"

# Ensure headless SDL/Pygame execution across CI and local terminal runs
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


def load_quality_gates() -> dict[str, Any]:
    with GATES_FILE.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@contextlib.contextmanager
def isolated_project_path(project_rel_path: str) -> Iterator[Path]:
    """
    Temporarily prepend a project directory to sys.path and isolate conflicting
    top-level packages (like 'core', 'src', 'systems', 'engine', 'app') so
    multiple sibling projects in the workspace can be tested cleanly in one session.
    """
    proj_dir = (WORKSPACE_ROOT / project_rel_path).resolve()
    if not proj_dir.exists():
        raise FileNotFoundError(f"Project directory not found: {proj_dir}")

    ambiguous_roots = ("core", "src", "systems", "engine", "app", "board", "evaluate", "search", "config")
    saved_modules: dict[str, Any] = {}
    for mod_name in list(sys.modules.keys()):
        root = mod_name.split(".")[0]
        if root in ambiguous_roots:
            saved_modules[mod_name] = sys.modules.pop(mod_name)

    proj_str = str(proj_dir)
    sys.path.insert(0, proj_str)
    try:
        importlib.invalidate_caches()
        yield proj_dir
    finally:
        if proj_str in sys.path:
            sys.path.remove(proj_str)
        # Clean up modules imported from this project
        for mod_name in list(sys.modules.keys()):
            root = mod_name.split(".")[0]
            if root in ambiguous_roots:
                sys.modules.pop(mod_name, None)
        # Restore previous modules
        sys.modules.update(saved_modules)


@pytest.fixture(scope="session")
def workspace_root() -> Path:
    return WORKSPACE_ROOT


@pytest.fixture(scope="session")
def pipeline_root() -> Path:
    return PIPELINE_ROOT


@pytest.fixture(scope="session")
def quality_gates() -> dict[str, Any]:
    return load_quality_gates()


@pytest.fixture(scope="session")
def project_loader():
    return isolated_project_path


class SLATimer:
    """Context manager to assert and record execution latency against L4 SLA budgets."""

    def __init__(self, record_property=None) -> None:
        self._record_property = record_property
        self.elapsed_ms: float = 0.0

    @contextlib.contextmanager
    def measure(self, label: str, max_ms: float | None = None) -> Iterator[SLATimer]:
        t0 = time.perf_counter()
        try:
            yield self
        finally:
            self.elapsed_ms = (time.perf_counter() - t0) * 1000.0
            if self._record_property is not None:
                self._record_property(f"sla_{label}_ms", round(self.elapsed_ms, 3))
            if max_ms is not None:
                assert self.elapsed_ms <= max_ms, (
                    f"L4 SLA BREACH [{label}]: took {self.elapsed_ms:.2f}ms "
                    f"(budget: {max_ms:.2f}ms)"
                )


@pytest.fixture
def sla_timer(record_property) -> SLATimer:
    return SLATimer(record_property=record_property)


# ---------------------------------------------------------------------------
# Session Telemetry Collector for L4 JSON Report & HTML Dashboard
# ---------------------------------------------------------------------------
class _L4TelemetryPlugin:
    def __init__(self) -> None:
        self.started_at: float = time.time()
        self.results: list[dict[str, Any]] = []

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item: pytest.Item, call: pytest.CallInfo):
        outcome = yield
        rep = outcome.get_result()
        if rep.when == "call" or (rep.when == "setup" and rep.failed):
            markers = [m.name for m in item.iter_markers()]
            level = next((m.upper() for m in markers if m in ("l0", "l1", "l2", "l3", "l4")), "UNCLASSIFIED")
            project = next((m.replace("project_", "") for m in markers if m.startswith("project_")), "general")
            sla_metrics = {
                k: v for k, v in getattr(rep, "user_properties", []) if str(k).startswith("sla_")
            }
            self.results.append(
                {
                    "nodeid": item.nodeid,
                    "name": item.name,
                    "level": level,
                    "project": project,
                    "outcome": rep.outcome,
                    "duration_ms": round(rep.duration * 1000.0, 3),
                    "sla_metrics": sla_metrics,
                    "longrepr": str(rep.longrepr)[:800] if rep.failed else "",
                }
            )

    def pytest_sessionfinish(self, session: pytest.Session, exitstatus: int) -> None:
        # Skip writing telemetry from xdist worker processes; controller writes aggregate
        if hasattr(session.config, "workerinput"):
            return
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        total = len(self.results)
        passed = sum(1 for r in self.results if r["outcome"] == "passed")
        failed = sum(1 for r in self.results if r["outcome"] == "failed")
        skipped = sum(1 for r in self.results if r["outcome"] == "skipped")
        duration_s = round(time.time() - self.started_at, 3)

        by_level: dict[str, dict[str, Any]] = {}
        for lvl in ("L0", "L1", "L2", "L3", "L4"):
            lvl_rows = [r for r in self.results if r["level"] == lvl]
            lvl_pass = sum(1 for r in lvl_rows if r["outcome"] == "passed")
            lvl_fail = sum(1 for r in lvl_rows if r["outcome"] == "failed")
            lvl_skip = sum(1 for r in lvl_rows if r["outcome"] == "skipped")
            lvl_total = len(lvl_rows)
            denom = lvl_pass + lvl_fail
            pass_rate = round((lvl_pass / denom) * 100.0, 2) if denom > 0 else 100.0
            by_level[lvl] = {
                "total": lvl_total,
                "passed": lvl_pass,
                "failed": lvl_fail,
                "skipped": lvl_skip,
                "pass_rate": pass_rate,
                "duration_ms": round(sum(r["duration_ms"] for r in lvl_rows), 2),
                "gate_status": "PASS" if lvl_fail == 0 else "FAIL",
            }

        summary = {
            "pipeline_version": "1.0.0",
            "timestamp_epoch": int(time.time()),
            "workspace_root": str(WORKSPACE_ROOT),
            "exit_status": int(exitstatus),
            "duration_s": duration_s,
            "totals": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "pass_rate": round((passed / max(1, passed + failed)) * 100.0, 2),
                "overall_gate": "PASS" if failed == 0 and total > 0 else "FAIL",
            },
            "levels": by_level,
            "tests": self.results,
        }
        report_path = REPORTS_DIR / "l4_report.json"
        report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def pytest_configure(config: pytest.Config) -> None:
    if not hasattr(config, "workerinput"):
        config._l4_telemetry = _L4TelemetryPlugin()  # type: ignore[attr-defined]
        config.pluginmanager.register(config._l4_telemetry, "l4_telemetry")  # type: ignore[attr-defined]
