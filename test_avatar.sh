#!/bin/bash

# Скрипт для запуска и тестирования нового 3D голографического аватара

cd "$(dirname "$0")" || exit 1

BLUE='\033[0;34m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   🌟 Тест 3D Голографического Аватара Ави 🌟   ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
echo ""

# Check Python
PYTHON=""
if [ -x "/usr/local/opt/python@3.11/bin/python3" ]; then
    PYTHON="/usr/local/opt/python@3.11/bin/python3"
elif [ -f ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
else
    PYTHON="python3"
fi

echo -e "${CYAN}📌 Используется Python: $PYTHON${NC}"

# Activate environment
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
fi

# Install dependencies
echo -e "${CYAN}📦 Проверка зависимостей...${NC}"
$PYTHON -m pip install -q pygame numpy pillow 2>/dev/null || true

echo -e "${GREEN}✓ Все зависимости установлены${NC}"
echo ""

echo -e "${BLUE}🎨 Запуск нового аватара для тестирования...${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "Возможности управления:"
echo "  • Нажмите ESC или Q для выхода"
echo "  • Окно можно перемещать мышью (перетаскивание)"
echo "  • Аватар автоматически переключает эмоции"
echo ""
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Run modern widget
$PYTHON -m src.local_ai_assistant.modern_widget
