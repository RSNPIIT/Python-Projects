"""
test_ui.py - Automated Headless & GUI Integration Tests for Chudnovsky Calculator.
Verifies callback signatures, read-only protection on output text,
tab switching, and digit safety caps.
"""

import unittest
import tkinter as tk
from src.ui.app import MainWindow
from src.ui.tab_pizza import MAX_SAFE_DIGITS


class TestUIIntegration(unittest.TestCase):
    """Verifies GUI integrity and bug fixes."""

    def setUp(self):
        self.app = MainWindow()
        self.app.withdraw()  # Hide window during automated test

    def tearDown(self):
        try:
            self.app.destroy()
        except Exception:
            pass

    def test_output_widget_is_read_only(self):
        """Display area must be disabled so user cannot edit digits or show text cursor."""
        txt_widget = self.app.tab_pizza.txt_output
        self.assertEqual(str(txt_widget["state"]), "disabled")
        self.assertEqual(str(txt_widget["cursor"]), "arrow")

    def test_computation_success_callback(self):
        """Verifies _on_pi_computed handles 4 arguments without TypeError."""
        tab_pizza = self.app.tab_pizza
        dummy_pi = "3.1415926535"
        # Call _on_computation_success directly
        tab_pizza._on_computation_success(dummy_pi, 10, 0.001, 1, "Binary Recurrence")
        # Ensure app received computed pi
        self.assertEqual(self.app.computed_pi, dummy_pi)
        # Ensure output widget was updated while remaining disabled
        self.assertEqual(str(tab_pizza.txt_output["state"]), "disabled")
        content = tab_pizza.txt_output.get("1.0", "end").strip()
        self.assertTrue(content.startswith("3.1415"))

    def test_tab_navigation(self):
        """All 5 tabs switch cleanly without exceptions."""
        for idx in range(5):
            self.app.select_tab(idx)
            self.assertEqual(self.app.current_tab_index, idx)

    def test_safety_digit_cap(self):
        """Verifies safety cap constant is set to 5000 to prevent CPU/memory freezing."""
        self.assertEqual(MAX_SAFE_DIGITS, 5000)


if __name__ == "__main__":
    unittest.main()
