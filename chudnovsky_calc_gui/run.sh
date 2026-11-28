#!/bin/bash
# ==============================================================================
# run.sh - Protected Launcher for The Accurate Pizza (Chudnovsky Pi GUI)
# Traps terminal interruption signals (Ctrl+C, Ctrl+X, Ctrl+D, Ctrl+Z)
# and restores terminal sanity on exit.
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Trap interrupt signals in shell
trap '' INT QUIT TSTP

# Disable terminal interrupt characters temporarily while app is active
OLD_STTY=$(stty -g 2>/dev/null)
stty intr undef quit undef susp undef eof undef 2>/dev/null

# Select virtualenv python or system python
if [ -f "$SCRIPT_DIR/../venv/bin/python3" ]; then
    PY_BIN="$SCRIPT_DIR/../venv/bin/python3"
elif [ -f "$SCRIPT_DIR/venv/bin/python3" ]; then
    PY_BIN="$SCRIPT_DIR/venv/bin/python3"
elif command -v python3 &>/dev/null; then
    PY_BIN="python3"
else
    PY_BIN="python"
fi

echo "==> Launching The Accurate Pizza (Chudnovsky Pi Engine)..."
"$PY_BIN" main.py "$@"

EXIT_CODE=$?

# Restore original terminal state
if [ -n "$OLD_STTY" ]; then
    stty "$OLD_STTY" 2>/dev/null || stty sane 2>/dev/null
else
    stty sane 2>/dev/null
fi

exit $EXIT_CODE
