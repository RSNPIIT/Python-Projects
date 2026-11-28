"""
chudnovsky.py - High-precision Chudnovsky Pi Algorithm implementations.
Features both the fast recurrence formulation and the user's classical factorial formula,
with cancellation tokens, step callbacks, and validation.
"""

import decimal as dc
import math as m
import time
from typing import Callable, Optional, Tuple

# First 100 known digits of Pi for instant validation
KNOWN_PI_100 = (
    "3.14159265358979323846264338327950288419716939937510"
    "58209749445923078164062862089986280348253421170679"
)


class ChudnovskyCalculator:
    """Calculates Pi to thousands of digits using Chudnovsky algorithms."""

    @staticmethod
    def calculate_fast(
        digits: int,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None
    ) -> Tuple[str, float, int]:
        """
        Fast recurrence-based Chudnovsky algorithm.
        Returns: (pi_string, elapsed_seconds, iterations_count)
        """
        start_time = time.perf_counter()

        # Allocate extra precision guard digits to prevent rounding errors
        guard_digits = 12
        dc.getcontext().prec = digits + guard_digits

        # Constant C = 426880 * sqrt(10005)
        C = dc.Decimal(426880) * dc.Decimal(10005).sqrt()

        # Initial recurrence values for k = 0
        M = 1
        L = 13591409
        X = 1
        K = 6
        S = dc.Decimal(L)

        # 14.18 digits per iteration
        iterations = (digits // 14) + 2

        if progress_callback:
            progress_callback(0, iterations, "Initializing Chudnovsky constants...")

        for k in range(1, iterations):
            if cancel_check and cancel_check():
                raise InterruptedError("Calculation cancelled by user.")

            # Recurrence updates
            M = (K**3 - 16 * K) * M // (k**3)
            L += 545140134
            X *= -262537412640768000
            term = dc.Decimal(M * L) / dc.Decimal(X)
            S += term
            K += 12

            if progress_callback and (k % max(1, iterations // 50) == 0 or k == iterations - 1):
                progress_callback(k, iterations, f"Iterating term k = {k} of {iterations}...")

        # Truncate without roundoff by taking extra precision then slicing
        dc.getcontext().prec = digits + guard_digits
        pi_val = C / S
        pi_str = str(+pi_val)

        # Ensure exact format "3.1415..." with requested number of decimal digits
        if "." in pi_str:
            parts = pi_str.split(".")
            pi_str = parts[0] + "." + parts[1][:digits]

        elapsed = time.perf_counter() - start_time
        return pi_str, elapsed, iterations

    @staticmethod
    def calculate_classic_factorial(
        digits: int,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None
    ) -> Tuple[str, float, int]:
        """
        User's original explicit factorial Chudnovsky formulation:
        pi_v = sum((-1)^k * (6k)! * (13591409 + 545140134k) / ((3k)! * (k!)^3 * 640320^(3k)))
        """
        start_time = time.perf_counter()

        guard_digits = 12
        dc.getcontext().prec = digits + guard_digits

        chud_cons = (digits // 14) + 1
        pi_v = dc.Decimal(0)

        for k in range(chud_cons):
            if cancel_check and cancel_check():
                raise InterruptedError("Calculation cancelled by user.")

            num = ((-1) ** k) * m.factorial(6 * k) * (13591409 + 545140134 * k)
            den = m.factorial(3 * k) * (m.factorial(k) ** 3) * (640320 ** (3 * k))
            pi_v += dc.Decimal(num) / dc.Decimal(den)

            if progress_callback and (k % max(1, chud_cons // 20) == 0 or k == chud_cons - 1):
                progress_callback(k + 1, chud_cons, f"Computing factorial term k = {k}...")

        const_for_cal = dc.Decimal(426880) * (dc.Decimal(10005).sqrt())
        pi_val = const_for_cal / pi_v

        # Truncate without roundoff
        dc.getcontext().prec = digits + guard_digits
        pi_str = str(+pi_val)

        if "." in pi_str:
            parts = pi_str.split(".")
            pi_str = parts[0] + "." + parts[1][:digits]

        elapsed = time.perf_counter() - start_time
        return pi_str, elapsed, chud_cons
