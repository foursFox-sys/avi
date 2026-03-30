#!/bin/bash
# Запуск полноценного голосового помощника Ави

set -e

echo "🎤 AVI - Полноценный голосовой помощник"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Проверяем Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден"
    exit 1
fi

echo "📦 Проверка зависимостей..."

# Устанавливаем необходимые пакеты
python3 -m pip install -q SpeechRecognition pyttsx3 rich 2>/dev/null || true

echo ""
echo "🚀 Запуск помощника..."
echo ""

# Запускаем помощник
cd "$(dirname "$0")"
python3 avi_voice_assistant.py

echo ""
echo "✅ Помощник выключен"
