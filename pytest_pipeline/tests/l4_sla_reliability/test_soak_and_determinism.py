"""L4 Reliability Gate: Memory Leak Guard (tracemalloc) & Seeded Determinism."""

from __future__ import annotations

import gc
import tracemalloc

import pytest

pytestmark = [pytest.mark.l4]


@pytest.mark.project_subway
@pytest.mark.native_cpp
def test_subway_cpp_create_destroy_soak_no_memory_leak(project_loader, quality_gates) -> None:
    max_growth_mb = float(quality_gates["soak_limits"]["max_memory_growth_mb"])
    with project_loader("subway_surfers"):
        from cpp_core.bridge import NativeSurferCore

        gc.collect()
        tracemalloc.start()
        snap_before = tracemalloc.take_snapshot()

        for _ in range(40):
            core = NativeSurferCore()
            core.start_run()
            for _ in range(30):
                core.step(1.0 / 60.0)
            core.close()

        gc.collect()
        snap_after = tracemalloc.take_snapshot()
        tracemalloc.stop()

        diff_bytes = sum(stat.size_diff for stat in snap_after.compare_to(snap_before, "lineno") if stat.size_diff > 0)
        growth_mb = diff_bytes / (1024 * 1024)
        assert growth_mb < max_growth_mb, f"Memory grew by {growth_mb:.2f} MB (limit {max_growth_mb} MB)"


@pytest.mark.project_chudnovsky
def test_chudnovsky_strict_determinism(project_loader) -> None:
    with project_loader("chudnovsky_calc_gui"):
        from src.core.chudnovsky import ChudnovskyCalculator

        results = {ChudnovskyCalculator.calculate_fast(250)[0] for _ in range(5)}
        assert len(results) == 1, "Non-deterministic Pi calculation detected!"
