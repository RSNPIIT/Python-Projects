"""
analyzer.py - Statistical Analysis, 2D Random Walk Coordinates, and Birthday Search Engine.
"""

import math
from typing import Dict, List, Optional, Tuple


class PiAnalyzer:
    """Analyzes the decimal expansion of Pi for statistical uniformity and pattern matching."""

    @staticmethod
    def get_digits_only(pi_str: str) -> str:
        """Strips '3.' to leave only the stream of decimal digits."""
        if "." in pi_str:
            return pi_str.split(".", 1)[1]
        return pi_str.replace("3", "", 1)

    @classmethod
    def get_digit_frequencies(cls, pi_str: str) -> Dict[str, int]:
        """Counts occurrences of each digit 0-9 in the decimal expansion."""
        digits = cls.get_digits_only(pi_str)
        counts = {str(d): 0 for d in range(10)}
        for ch in digits:
            if ch in counts:
                counts[ch] += 1
        return counts

    @classmethod
    def compute_random_walk_2d(cls, pi_str: str, max_steps: int = 5000) -> List[Tuple[float, float]]:
        """
        Translates Pi digits into a 2D random walk.
        Each digit maps to a direction angle: angle = digit * (2 * pi / 10).
        """
        digits = cls.get_digits_only(pi_str)[:max_steps]
        points = [(0.0, 0.0)]
        x, y = 0.0, 0.0
        step_len = 1.0

        for ch in digits:
            try:
                val = int(ch)
            except ValueError:
                continue
            angle = val * (2.0 * math.pi / 10.0)
            x += step_len * math.cos(angle)
            y += step_len * math.sin(angle)
            points.append((x, y))

        return points

    @classmethod
    def search_sequence(cls, pi_str: str, query: str) -> Optional[Dict[str, any]]:
        """
        Searches for a number sequence or date (e.g. birthday '1403') in Pi.
        Returns dictionary with index, match position, surrounding snippet.
        """
        query = query.strip().replace("-", "").replace("/", "").replace(" ", "")
        if not query or not query.isdigit():
            return None

        digits = cls.get_digits_only(pi_str)
        pos = digits.find(query)

        if pos == -1:
            return None

        # Extract surrounding context (15 digits before, 15 digits after)
        start = max(0, pos - 15)
        end = min(len(digits), pos + len(query) + 15)

        prefix = ("..." if start > 0 else "") + digits[start:pos]
        matched = digits[pos:pos + len(query)]
        suffix = digits[pos + len(query):end] + ("..." if end < len(digits) else "")

        return {
            "query": query,
            "position": pos + 1,  # 1-indexed decimal place
            "snippet_prefix": prefix,
            "matched": matched,
            "snippet_suffix": suffix,
            "total_searched": len(digits)
        }
