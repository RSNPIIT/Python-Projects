#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PY="${SCRIPT_DIR}/../venv/bin/python"

if [[ -x "${VENV_PY}" ]]; then
  PY="${VENV_PY}"
else
  PY="python3"
fi

exec "${PY}" "${SCRIPT_DIR}/run_l4.py" "$@"
