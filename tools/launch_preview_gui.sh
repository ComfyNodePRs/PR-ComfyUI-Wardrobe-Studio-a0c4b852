#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if command -v python3 >/dev/null 2>&1; then
    nohup python3 "$DIR/preview_generator_gui.py" >/dev/null 2>&1 &
else
    nohup python "$DIR/preview_generator_gui.py" >/dev/null 2>&1 &
fi
