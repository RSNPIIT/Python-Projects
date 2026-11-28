"""
main.py - Entry point for The Accurate Pizza: Chudnovsky Pi Engine GUI.
"""

import os
import sys

# Silence macOS Tkinter deprecation warnings
os.environ["TK_SILENCE_DEPRECATION"] = "1"

from src.ui.app import MainWindow


def main():
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
