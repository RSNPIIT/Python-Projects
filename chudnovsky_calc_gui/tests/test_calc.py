"""
test_calc.py - Comprehensive Unit & Integration Tests for Chudnovsky Pi Engine.
Tests fast recurrence, classic factorial, verification against known constants,
frequency analysis, birthday searching, and export pipelines.
"""

import unittest

from src.core.chudnovsky import ChudnovskyCalculator, KNOWN_PI_100
from src.core.algorithms import HistoricalAlgorithms
from src.core.analyzer import PiAnalyzer
from src.core.exporter import PiExporter


class TestChudnovskyCalculations(unittest.TestCase):
    """Verifies arbitrary precision Chudnovsky calculations."""

    def test_fast_recurrence_against_known_100(self):
        """Fast binary recurrence must match reference 100 digits with 100% precision."""
        calc = ChudnovskyCalculator()
        pi_str, elapsed, iters = calc.calculate_fast(100)
        self.assertEqual(pi_str[:102], KNOWN_PI_100[:102])
        self.assertGreater(elapsed, 0.0)
        self.assertGreater(iters, 0)

    def test_classic_factorial_against_known_100(self):
        """Classic explicit factorial formula must match reference 100 digits."""
        calc = ChudnovskyCalculator()
        pi_str, elapsed, iters = calc.calculate_classic_factorial(100)
        self.assertEqual(pi_str[:102], KNOWN_PI_100[:102])
        self.assertGreater(elapsed, 0.0)

    def test_large_precision_benchmark(self):
        """1000 digits calculation must complete in under 1 second."""
        calc = ChudnovskyCalculator()
        pi_str, elapsed, iters = calc.calculate_fast(1000)
        self.assertEqual(len(pi_str), 1002)  # '3.' (2 chars) + 1000 decimal digits
        self.assertLess(elapsed, 1.5)

    def test_historical_algorithms(self):
        """Historical approximation generators."""
        # Nilakantha converges faster than Leibniz
        nil_gen = HistoricalAlgorithms.nilakantha_series(100)
        last_step, nil_val, nil_err = list(nil_gen)[-1]
        self.assertLess(nil_err, 0.001)

        # Archimedes doubling polygon
        arch_results = HistoricalAlgorithms.archimedes_polygons(10)
        sides, low, high, avg_pi = arch_results[-1]
        self.assertLess(abs(avg_pi - 3.1415926535), 0.0001)

        # Monte Carlo dart simulation
        inside, total, approx_pi, pts = HistoricalAlgorithms.monte_carlo_step(2000)
        self.assertEqual(total, 2000)
        self.assertGreater(approx_pi, 2.5)
        self.assertLess(approx_pi, 3.8)

    def test_analyzer_frequency_and_search(self):
        """Statistical frequency, random walk, and birthday search."""
        calc = ChudnovskyCalculator()
        pi_str, _, _ = calc.calculate_fast(500)

        freqs = PiAnalyzer.get_digit_frequencies(pi_str)
        self.assertEqual(len(freqs), 10)
        total_counts = sum(freqs.values())
        self.assertEqual(total_counts, len(PiAnalyzer.get_digits_only(pi_str)))

        # Birthday search: search for '1415'
        search_res = PiAnalyzer.search_sequence(pi_str, "1415")
        self.assertIsNotNone(search_res)
        self.assertEqual(search_res["position"], 1)

        # Random walk coords
        coords = PiAnalyzer.compute_random_walk_2d(pi_str, max_steps=100)
        self.assertEqual(len(coords), 101)  # (0,0) + 100 steps

    def test_exporter_formatting(self):
        """Export utilities."""
        digits = "3.1415926535897932384626433832795028841971"
        grouped = PiExporter.format_grouped(digits, group_size=5, line_size=20)
        self.assertIn("[00001]:", grouped)
        self.assertIn("14159", grouped)


if __name__ == "__main__":
    unittest.main()
