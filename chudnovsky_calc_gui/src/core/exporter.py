"""
exporter.py - Export computed Pi digits and analytics to text, JSON, and CSV.
"""

import datetime
import json
import os
from typing import Dict, Optional


class PiExporter:
    """Formats and writes Pi results to external files."""

    @staticmethod
    def format_grouped(pi_str: str, group_size: int = 10, line_size: int = 50) -> str:
        """
        Formats Pi into neat blocks of digits with decimal place annotations.
        Example:
        3.
        Line 0001: 1415926535 8979323846 2643383279 5028841971 6939937510
        """
        if "." not in pi_str:
            return pi_str

        whole, dec = pi_str.split(".", 1)
        lines = [f"{whole}."]

        idx = 0
        total_len = len(dec)
        line_num = 1

        while idx < total_len:
            chunk = dec[idx:idx + line_size]
            # Split chunk into small groups
            groups = [chunk[g:g + group_size] for g in range(0, len(chunk), group_size)]
            line_str = " ".join(groups)
            lines.append(f"[{idx + 1:05d}]: {line_str}")
            idx += line_size
            line_num += 1

        return "\n".join(lines)

    @classmethod
    def save_to_text(cls, filepath: str, pi_str: str, digits: int, elapsed: float, algo: str) -> None:
        header = (
            "========================================================================\n"
            " THE ACCURATE PIZZA // CHUDNOVSKY HIGH-PRECISION PI COMPUTATION REPORT\n"
            f" Computed on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f" Decimal Digits: {digits}\n"
            f" Elapsed Time: {elapsed:.4f} seconds ({digits / max(0.0001, elapsed):.1f} digits/sec)\n"
            f" Algorithm: {algo}\n"
            " (C) Ramrup Satpati (RSNPIIT) | IIT Madras - GNU GPL-3 Copyleft\n"
            "========================================================================\n\n"
        )
        body = cls.format_grouped(pi_str)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(header + body + "\n")

    @classmethod
    def save_to_json(cls, filepath: str, pi_str: str, digits: int, elapsed: float, algo: str, frequencies: Optional[Dict[str, int]] = None) -> None:
        data = {
            "meta": {
                "title": "The Accurate Pizza - Chudnovsky Pi Engine",
                "author": "Ramrup Satpati (RSNPIIT)",
                "institution": "IIT Madras",
                "license": "GNU GPL-3 Copyleft",
                "timestamp": datetime.datetime.now().isoformat(),
                "digits_requested": digits,
                "elapsed_seconds": elapsed,
                "digits_per_second": round(digits / max(0.0001, elapsed), 2),
                "algorithm": algo
            },
            "frequencies": frequencies or {},
            "pi": pi_str
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def save_frequencies_csv(cls, filepath: str, frequencies: Dict[str, int]) -> None:
        total = sum(frequencies.values())
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("Digit,Count,Percentage\n")
            for d in range(10):
                cnt = frequencies.get(str(d), 0)
                pct = (cnt / max(1, total)) * 100.0
                f.write(f"{d},{cnt},{pct:.3f}%\n")
