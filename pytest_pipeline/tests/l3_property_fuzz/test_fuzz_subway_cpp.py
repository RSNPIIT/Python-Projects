"""L3 Fuzz Tests: 3,000-Tick Randomized Action Fuzzing against C++ Subway Surfers Core."""

from __future__ import annotations

import math
import random

import pytest

pytestmark = [pytest.mark.l3, pytest.mark.project_subway, pytest.mark.native_cpp]


def test_subway_cpp_3000_tick_randomized_fuzz(project_loader, quality_gates) -> None:
    ticks = int(quality_gates["soak_limits"]["subway_fuzz_ticks"])
    rng = random.Random(20261231)

    with project_loader("subway_surfers"):
        from cpp_core.bridge import NativeSurferCore

        core = NativeSurferCore()
        try:
            core.set_biome(rng.randint(0, 3))
            core.start_run()

            for step_i in range(ticks):
                r = rng.random()
                if r < 0.08:
                    core.move_left()
                elif r < 0.16:
                    core.move_right()
                elif r < 0.22:
                    core.jump()
                elif r < 0.27:
                    core.roll()
                elif r < 0.29:
                    core.activate_hoverboard()

                dt = rng.uniform(1.0 / 120.0, 1.0 / 30.0)
                core.step(dt)
                tel = core.tel

                # Auto-revive or restart if crashed so fuzzing stays active
                if tel.state == 3:  # GAMEOVER
                    core.set_biome(rng.randint(0, 3))
                    core.start_run()
                    tel = core.tel

                # Strict numerical & domain invariants on every single tick
                assert math.isfinite(tel.player_x), f"NaN/Inf player_x at tick {step_i}"
                assert math.isfinite(tel.player_y), f"NaN/Inf player_y at tick {step_i}"
                assert math.isfinite(tel.player_z), f"NaN/Inf player_z at tick {step_i}"
                assert math.isfinite(tel.speed) and tel.speed >= 0.0
                assert math.isfinite(tel.distance) and tel.distance >= 0.0
                assert tel.current_lane in (0, 1, 2), f"OOB lane {tel.current_lane}"
                assert -10.0 <= tel.player_x <= 10.0
                assert -5.0 <= tel.player_y <= 60.0
        finally:
            core.close()
