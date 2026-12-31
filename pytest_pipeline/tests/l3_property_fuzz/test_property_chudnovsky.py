"""L3 Property-Based Tests: Chudnovsky Pi Prefix Consistency & Digit Invariants."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

pytestmark = [pytest.mark.l3, pytest.mark.project_chudnovsky]


@settings(max_examples=15, deadline=None)
@given(
    n_small=st.integers(min_value=15, max_value=80),
    extra=st.integers(min_value=10, max_value=80),
)
def test_chudnovsky_prefix_stability(project_loader, n_small: int, extra: int) -> None:
    """Increasing requested precision must never alter previously computed leading digits."""
    with project_loader("chudnovsky_calc_gui"):
        from src.core.chudnovsky import ChudnovskyCalculator

        p_small, _, _ = ChudnovskyCalculator.calculate_fast(n_small)
        p_large, _, _ = ChudnovskyCalculator.calculate_fast(n_small + extra)
        # Compare all digits up to n_small - 2 (allowing final rounding digit)
        prefix_len = n_small
        assert p_small[:prefix_len] == p_large[:prefix_len]
