"""L1 Unit Tests: Chudnovsky Pi Calculator, Historical Algorithms & PiAnalyzer."""

from __future__ import annotations

import math

import pytest

pytestmark = [pytest.mark.l1, pytest.mark.project_chudnovsky]

KNOWN_PI_50 = "3.14159265358979323846264338327950288419716939937510"


def test_chudnovsky_fast_matches_reference_50_digits(project_loader) -> None:
    with project_loader("chudnovsky_calc_gui"):
        from src.core.chudnovsky import ChudnovskyCalculator

        pi_str, elapsed, terms = ChudnovskyCalculator.calculate_fast(50)
        assert elapsed >= 0.0 and terms >= 1
        assert pi_str.startswith(KNOWN_PI_50)


def test_chudnovsky_classic_agrees_with_fast(project_loader) -> None:
    with project_loader("chudnovsky_calc_gui"):
        from src.core.chudnovsky import ChudnovskyCalculator

        fast_str, _, _ = ChudnovskyCalculator.calculate_fast(40)
        classic_str, _, _ = ChudnovskyCalculator.calculate_classic_factorial(40)
        assert fast_str[:40] == classic_str[:40]


def test_historical_algorithms_converge_to_pi(project_loader) -> None:
    with project_loader("chudnovsky_calc_gui"):
        from src.core.algorithms import HistoricalAlgorithms

        nilakantha_last = list(HistoricalAlgorithms.nilakantha_series(200))[-1]
        archimedes_last = list(HistoricalAlgorithms.archimedes_polygons(10))[-1]
        n_val = nilakantha_last[1] if isinstance(nilakantha_last, tuple) else nilakantha_last
        a_val = archimedes_last[1] if isinstance(archimedes_last, tuple) else archimedes_last
        assert abs(float(n_val) - math.pi) < 1e-3
        assert abs(float(a_val) - math.pi) < 1e-3


def test_pi_analyzer_search_and_frequency(project_loader) -> None:
    with project_loader("chudnovsky_calc_gui"):
        from src.core.analyzer import PiAnalyzer
        from src.core.chudnovsky import ChudnovskyCalculator

        pi_str, _, _ = ChudnovskyCalculator.calculate_fast(100)
        digits = PiAnalyzer.get_digits_only(pi_str)
        assert len(digits) >= 100
        assert digits.startswith("1415926535")

        match = PiAnalyzer.search_sequence(pi_str, "14159")
        assert match is not None and match["position"] == 1

        freqs = PiAnalyzer.get_digit_frequencies(pi_str)
        assert sum(freqs.values()) == len(digits)
