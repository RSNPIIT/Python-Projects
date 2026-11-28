"""
main.py - Entry point for The Accurate Pizza: Chudnovsky Pi Engine GUI.
"""

import os
import signal
import sys

# Silence macOS Tkinter deprecation warnings
os.environ["TK_SILENCE_DEPRECATION"] = "1"

# Trap interrupt signals in python
for sig in ("SIGINT", "SIGQUIT", "SIGTSTP"):
    if hasattr(signal, sig):
        try:
            signal.signal(getattr(signal, sig), signal.SIG_IGN)
        except Exception:
            pass

from src.ui.app import MainWindow


def main():
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
