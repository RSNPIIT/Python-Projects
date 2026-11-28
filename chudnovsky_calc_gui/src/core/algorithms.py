"""
algorithms.py - Comparative Pi Algorithms (Leibniz, Nilakantha, Archimedes, Monte Carlo).
"""

import math
import random
from typing import Generator, List, Tuple


class HistoricalAlgorithms:
    """Provides step-by-step generators for classical Pi estimation techniques."""

    @staticmethod
    def leibniz_series(steps: int) -> Generator[Tuple[int, float, float], None, None]:
        """
        Leibniz formula: pi/4 = 1 - 1/3 + 1/5 - 1/7 + ...
        Yields (step, approx_pi, error)
        """
        val = 0.0
        for k in range(steps):
            term = ((-1) ** k) / (2 * k + 1)
            val += term
            approx = val * 4.0
            error = abs(approx - math.pi)
            yield (k + 1, approx, error)

    @staticmethod
    def nilakantha_series(steps: int) -> Generator[Tuple[int, float, float], None, None]:
        """
        Nilakantha series: pi = 3 + 4/(2*3*4) - 4/(4*5*6) + 4/(6*7*8) - ...
        Faster convergence than Leibniz.
        """
        val = 3.0
        sign = 1
        for k in range(1, steps + 1):
            i = 2 * k
            term = 4.0 / (i * (i + 1) * (i + 2))
            val += sign * term
            sign = -sign
            error = abs(val - math.pi)
            yield (k, val, error)

    @staticmethod
    def archimedes_polygons(doublings: int = 15) -> List[Tuple[int, float, float, float]]:
        """
        Archimedes Method of Inscribed and Circumscribed Polygons.
        Starts with a hexagon (n=6) and doubles sides up to n = 6 * 2^doublings.
        Returns list of (sides, lower_bound, upper_bound, average_pi)
        """
        results = []
        n = 6
        # Initial semi-perimeters for n=6
        a = n * math.tan(math.pi / n)  # Circumscribed upper bound
        b = n * math.sin(math.pi / n)  # Inscribed lower bound

        for _ in range(doublings):
            lower = b
            upper = a
            avg = (lower + upper) / 2.0
            results.append((n, lower, upper, avg))

            # Recurrence for 2n-gon semi-perimeters
            a = (2.0 * a * b) / (a + b)
            b = math.sqrt(a * b)
            n *= 2

        return results

    @staticmethod
    def monte_carlo_step(total_darts: int, rng: Optional[random.Random] = None) -> Tuple[int, int, float, List[Tuple[float, float, bool]]]:
        """
        Throws random darts into a 1x1 quadrant.
        Returns: (inside_circle_count, total_count, approx_pi, sample_points)
        """
        if rng is None:
            rng = random.Random()

        inside = 0
        points = []
        for _ in range(total_darts):
            x = rng.random()
            y = rng.random()
            is_in = (x * x + y * y) <= 1.0
            if is_in:
                inside += 1
            if len(points) < 300:  # Cap visual points to avoid lagging
                points.append((x, y, is_in))

        approx = (4.0 * inside) / max(1, total_darts)
        return inside, total_darts, approx, points
