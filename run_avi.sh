#!/bin/bash

# Unified starter for voice-only Avi system
# Запускает и голосовой loop, и визуальный widget

set -e

cd "$(dirname "$0")" || exit 1

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     🎤 Голосовая система Ави 🎤       ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Separate interpreters: voice can use venv, GUI must use tkinter-capable Python.
VOICE_PYTHON=""
GUI_PYTHON=""

if [ -f ".venv/bin/python" ]; then
    VOICE_PYTHON=".venv/bin/python"
else
    VOICE_PYTHON="python3"
fi

if /usr/bin/python3 -c "import tkinter" 2>/dev/null; then
    GUI_PYTHON="/usr/bin/python3"
elif [ -x "/opt/homebrew/opt/python@3.11/bin/python3.11" ] && /opt/homebrew/opt/python@3.11/bin/python3.11 -c "import tkinter" 2>/dev/null; then
    GUI_PYTHON="/opt/homebrew/opt/python@3.11/bin/python3.11"
elif [ -x "/usr/local/opt/python@3.11/bin/python3.11" ] && /usr/local/opt/python@3.11/bin/python3.11 -c "import tkinter" 2>/dev/null; then
    GUI_PYTHON="/usr/local/opt/python@3.11/bin/python3.11"
else
    GUI_PYTHON="$VOICE_PYTHON"
fi

echo -e "${CYAN}📌 Voice Python: $VOICE_PYTHON${NC}"
echo -e "${CYAN}📌 GUI Python: $GUI_PYTHON${NC}"

# Activate virtual environment
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
fi

# Ensure voice dependencies are installed in venv environment.
echo -e "${CYAN}📦 Проверка зависимостей...${NC}"
$VOICE_PYTHON -m pip install -q pygame numpy pillow 2>/dev/null || true

# Kill old processes
echo -e "${YELLOW}→ Очистка старых процессов...${NC}"
pkill -f "voice_widget_loop" 2>/dev/null || true
pkill -f "desktop_widget.py" 2>/dev/null || true
pkill -f "modern_widget" 2>/dev/null || true
sleep 1

# Start voice loop in background
echo -e "${GREEN}✓ Запуск голосового loop в фоне...${NC}"
$VOICE_PYTHON -m src.local_ai_assistant.voice_widget_loop > /tmp/avi_voice.log 2>&1 &
VOICE_PID=$!
echo -e "${GREEN}  ✓ PID: $VOICE_PID${NC}"

# Wait for initialization
echo -e "${CYAN}⏳ Инициализация системы (5 сек)...${NC}"
sleep 5

# Check that voice loop started
if ! ps -p $VOICE_PID > /dev/null 2>&1; then
    echo -e "${RED}✗ Ошибка: голосовой loop не запустился${NC}"
    echo -e "${RED}Логи:${NC}"
    tail -20 /tmp/avi_voice.log
    exit 1
fi

echo -e "${GREEN}✓ Голосовой loop успешно запущен${NC}"

# Show status
if [ -f "voice_profiles.json" ]; then
    COUNT=$(grep -o '"name"' voice_profiles.json 2>/dev/null | wc -l || echo "0")
    echo -e "${YELLOW}👤 Зарегистрировано владельцев: $COUNT${NC}"
else
    echo -e "${YELLOW}👤 Первый запуск - будет автоматическая регистрация${NC}"
fi

echo ""
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}Система готова! Запуск визуального widget...${NC}"
echo -e "${BLUE}🌟 Используется новый 3D голографический аватар${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${BLUE}🎯 Примеры команд:${NC}"
echo -e "   ${CYAN}Ави, как дела?${NC}"
echo -e "   ${CYAN}Ави, что нибудь скажи${NC}"
echo -e "   ${CYAN}Ави, открой браузер${NC}"
echo ""

echo -e "${GREEN}✓ Запуск нового Pygame-аватара...${NC}"
cd /Users/macbook/Desktop/avi
$VOICE_PYTHON -m src.local_ai_assistant.modern_widget || $GUI_PYTHON src/local_ai_assistant/desktop_widget.py --scale 1.15
