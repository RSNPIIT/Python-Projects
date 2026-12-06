#!/usr/bin/env zsh
set -e
cd "$(dirname "$0")"
exec ../venv/bin/python main.py "$@"
