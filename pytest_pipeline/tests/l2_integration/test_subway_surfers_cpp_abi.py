"""L2 Integration Tests: Subway Surfers C++ FFI ABI + SaveManager Persistence."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

pytestmark = [pytest.mark.l2, pytest.mark.project_subway, pytest.mark.native_cpp]


def test_subway_cpp_engine_lifecycle_and_actions(project_loader) -> None:
    with project_loader("subway_surfers"):
        from cpp_core.bridge import NativeSurferCore

        core = NativeSurferCore()
        try:
            core.set_biome(0)
            core.start_run()
            assert core.tel.state == 1  # RUNNING

            # Advance 60 frames (1 second) and exercise movement controls
            core.move_left()
            for _ in range(15):
                core.step(1.0 / 60.0)
            core.jump()
            for _ in range(15):
                core.step(1.0 / 60.0)
            core.move_right()
            core.roll()
            for _ in range(30):
                core.step(1.0 / 60.0)

            tel = core.tel
            assert math.isfinite(tel.speed) and tel.speed > 0.0
            assert math.isfinite(tel.distance) and tel.distance > 0.0
            assert tel.current_lane in (0, 1, 2)

            # Pause freezes distance progression
            core.set_paused(True)
            dist_paused = core.tel.distance
            for _ in range(10):
                core.step(1.0 / 60.0)
            assert core.tel.distance == pytest.approx(dist_paused, abs=1e-5)

            core.set_paused(False)
            core.end_run_gameover()
        finally:
            core.close()


def test_subway_save_manager_roundtrip(project_loader, tmp_path: Path) -> None:
    with project_loader("subway_surfers"):
        from engine.save_manager import SaveManager

        save_file = tmp_path / "test_save.json"
        mgr = SaveManager(save_path=save_file)
        mgr.record_run(score=12500, coins=340, keys=2)
        assert save_file.exists()

        reloaded = SaveManager(save_path=save_file)
        assert reloaded.data.high_score >= 12500
        assert reloaded.data.total_coins >= 340
        assert reloaded.data.total_keys >= 2
