"""L4 Native Suite Gate: Orchestrates existing project-level pytest suites in subprocesses."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.l4]

NATIVE_SUITES = [
    ("2048_game", "tests/test_board.py"),
    ("chudnovsky_calc_gui", "tests/test_calc.py"),
    ("kapman_game", "tests/test_kapman.py"),
    ("flappy_bird_game", "tests/test_kflapper.py"),
]


@pytest.mark.parametrize("project_dir,test_rel", NATIVE_SUITES, ids=[p[0] for p in NATIVE_SUITES])
def test_native_project_suite_passes(workspace_root: Path, project_dir: str, test_rel: str) -> None:
    cwd = workspace_root / project_dir
    test_file = cwd / test_rel
    assert test_file.exists(), f"Native test file missing: {test_file}"

    env = os.environ.copy()
    env["SDL_VIDEODRIVER"] = "dummy"
    env["SDL_AUDIODRIVER"] = "dummy"
    env["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    env["PYTHONPATH"] = str(cwd)

    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(test_file)],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert proc.returncode == 0, (
        f"Native suite failed for {project_dir}/{test_rel} (rc={proc.returncode}):\n"
        f"STDOUT:\n{proc.stdout[-1200:]}\nSTDERR:\n{proc.stderr[-800:]}"
    )
