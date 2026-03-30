#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "🚀 Local AI Assistant - Realtime Voice Mode"
echo ""

# Check if .venv exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Run setup first."
    exit 1
fi

# Activate venv
source .venv/bin/activate

echo "✅ Virtual environment active"
echo "📡 Starting realtime voice interface..."
echo ""
echo "🌐 Open browser: http://127.0.0.1:8787"
echo "🎤 Click 'Голос' button for realtime voice streaming"
echo ""

python -m src.local_ai_assistant.web_ui_realtime
