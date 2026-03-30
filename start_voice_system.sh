#!/bin/bash

# Скрипт для полноценной запуска голосовой системы Ави
# с поддержкой регистрации владельца

set -e

cd "$(dirname "$0")" || exit 1

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Функции
cleanup_old_processes() {
    echo -e "${YELLOW}→ Очистка старых процессов...${NC}"
    pkill -f "voice_widget_loop" || true
    pkill -f "desktop_widget.py" || true
    pkill -f "web_ui" || true
    sleep 1
}

start_voice_system() {
    echo -e "${BLUE}🎤 Запуск голосовой системы Ави...${NC}"
    
    # Выбираем правильный интерпретатор Python
    PYTHON=""
    if [ -x "/usr/local/opt/python@3.11/bin/python3" ]; then
        PYTHON="/usr/local/opt/python@3.11/bin/python3"
    elif [ -f ".venv/bin/python" ]; then
        PYTHON=".venv/bin/python"
    else
        PYTHON="python3"
    fi
    
    # Активируем окружение
    if [ -f ".venv/bin/activate" ]; then
        source .venv/bin/activate
    fi
    
    # Запускаем голосовой loop в фоне
    echo -e "${GREEN}✓ Запуск голосового loop...${NC}"
    $PYTHON -m src.local_ai_assistant.voice_widget_loop > /tmp/avi_voice.log 2>&1 &
    VOICE_PID=$!
    echo -e "${GREEN}✓ Голосовой loop запущен (PID: $VOICE_PID)${NC}"
    
    # Ждём инициализации
    sleep 8
    
    # Проверяем что процесс запущен
    if ! ps -p $VOICE_PID > /dev/null; then
        echo -e "${RED}✗ Ошибка: голосовой loop не запустился${NC}"
        tail -20 /tmp/avi_voice.log
        exit 1
    fi
    
    # Запускаем визуальный widget на переднем плане
    echo -e "${GREEN}✓ Запуск визуального widget...${NC}"
    if [ -x "/usr/local/opt/python@3.11/bin/python3" ]; then
        /usr/local/opt/python@3.11/bin/python3 -m src.local_ai_assistant.desktop_widget
    elif [ -f ".venv/bin/python" ]; then
        .venv/bin/python -m src.local_ai_assistant.desktop_widget
    else
        python3 -m src.local_ai_assistant.desktop_widget
    fi
}

show_usage() {
    cat << EOF
${BLUE}════════════════════════════════════════════════${NC}
${BLUE}  Голосовая система Ави${NC}
${BLUE}════════════════════════════════════════════════${NC}

${GREEN}Использование:${NC}
  ./start_voice_system.sh [КОМАНДА]

${GREEN}Команды:${NC}
  start         - Запустить систему (по умолчанию)
  stop          - Остановить систему
  status        - Показать статус
  logs          - Показать последние логи
  register      - Интерактивная регистрация владельца
  clean         - Очистить профили голоса

${GREEN}Примеры:${NC}
  ./start_voice_system.sh start
  ./start_voice_system.sh status
  ./start_voice_system.sh logs

${BLUE}════════════════════════════════════════════════${NC}

${YELLOW}Первый запуск:${NC}
  1. Скажите: "Ави, запомни мой голос"
  2. Система зарегистрирует ваш голос
  3. Теперь вы можете давать команды

${YELLOW}Примеры команд:${NC}
  "Ави, как дела?"
  "Ави, что нибудь скажи"
  "Ави, цель помоги мне"

EOF
}

show_status() {
    echo -e "${BLUE}Проверка статуса системы...${NC}"
    
    if pgrep -f "voice_widget_loop" > /dev/null; then
        PID=$(pgrep -f "voice_widget_loop")
        echo -e "${GREEN}✓ Голосовой loop запущен (PID: $PID)${NC}"
    else
        echo -e "${RED}✗ Голосовой loop не запущен${NC}"
    fi
    
    if pgrep -f "desktop_widget" > /dev/null; then
        PID=$(pgrep -f "desktop_widget")
        echo -e "${GREEN}✓ Визуальный widget запущен (PID: $PID)${NC}"
    else
        echo -e "${RED}✗ Визуальный widget не запущен${NC}"
    fi
    
    if [ -f "voice_profiles.json" ]; then
        PROFILES=$(grep -o '"name"' voice_profiles.json | wc -l)
        echo -e "${GREEN}✓ Зарегистрировано профилей голоса: $PROFILES${NC}"
    else
        echo -e "${YELLOW}⚠ Профили голоса не найдены${NC}"
    fi
}

show_logs() {
    echo -e "${BLUE}Последние 50 строк логов:${NC}"
    if [ -f "/tmp/avi_voice.log" ]; then
        tail -50 /tmp/avi_voice.log
    else
        echo -e "${YELLOW}Логи ещё не созданы${NC}"
    fi
}

stop_system() {
    echo -e "${YELLOW}→ Остановка системы...${NC}"
    pkill -f "voice_widget_loop" || true
    pkill -f "desktop_widget.py" || true
    echo -e "${GREEN}✓ Система остановлена${NC}"
}

clean_profiles() {
    echo -e "${YELLOW}→ Удаление всех профилей голоса...${NC}"
    if [ -f "voice_profiles.json" ]; then
        rm voice_profiles.json
        echo -e "${GREEN}✓ Профили удалены${NC}"
    else
        echo -e "${YELLOW}⚠ Профили не найдены${NC}"
    fi
}

# Главное меню
case "${1:-start}" in
    start)
        cleanup_old_processes
        start_voice_system
        ;;
    stop)
        stop_system
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs
        ;;
    register)
        show_usage
        ;;
    clean)
        stop_system
        clean_profiles
        ;;
    *)
        show_usage
        ;;
esac
