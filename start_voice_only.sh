#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

# 1) Запускаем voice-only цикл (без HTTP API)
if [[ -d .venv ]]; then
  source .venv/bin/activate
fi

(pkill -f "voice_widget_loop" || true)
python -m src.local_ai_assistant.voice_widget_loop >/tmp/avi_voice_loop.log 2>&1 &

# 2) Запускаем визуальный виджет-персонаж
exec ./start_widget.sh "$@"
