#!/usr/bin/env bash
set -euo pipefail

# Запуск AVI — фоновый виджет с аватаром
cd "$(dirname "$0")"

echo "AVI Widget — запуск..."

# Используем локальное окружение проекта, если есть.
if [[ -x ".venv/bin/python" ]]; then
  PY_BIN=".venv/bin/python"
  PIP_BIN=".venv/bin/pip"
else
  PY_BIN="python3"
  PIP_BIN="pip3"
fi

# Убиваем старые процессы
pkill -f "avi_widget_app\|avi_final\|avi_voice_assistant" 2>/dev/null || true
sleep 0.5

# Проверяем зависимости в том же интерпретаторе.
"$PY_BIN" -c "import webview, speech_recognition, pyaudio" >/dev/null 2>&1 || {
  echo "Устанавливаем голосовые зависимости в текущее окружение..."
  "$PIP_BIN" install -q pywebview SpeechRecognition pyaudio
}

# Запускаем виджет
echo "Запуск виджета..."
exec "$PY_BIN" avi_widget_app.py
