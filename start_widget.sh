#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PY_BIN=""

if [[ -x /usr/local/opt/python@3.11/bin/python3.11 ]]; then
  if /usr/local/opt/python@3.11/bin/python3.11 -c "import tkinter" >/dev/null 2>&1; then
    PY_BIN="/usr/local/opt/python@3.11/bin/python3.11"
  fi
fi

if [[ -z "$PY_BIN" && -x /opt/homebrew/opt/python@3.11/bin/python3.11 ]]; then
  if /opt/homebrew/opt/python@3.11/bin/python3.11 -c "import tkinter" >/dev/null 2>&1; then
    PY_BIN="/opt/homebrew/opt/python@3.11/bin/python3.11"
  fi
fi

if [[ -z "$PY_BIN" ]]; then
  if [[ -d .venv ]]; then
    source .venv/bin/activate
    PY_BIN="python"
  else
    PY_BIN="python3"
  fi
fi

exec "$PY_BIN" src/local_ai_assistant/desktop_widget.py "$@"
