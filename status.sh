#!/bin/bash
# Quick status and info script for Avi voice system

cd "$(dirname "$0")" || exit 1

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}═══════════════════════════════════════════════${NC}"
echo -e "${BLUE}     📊 Статус Голосовой Системы Ави${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════${NC}"
echo ""

# Check processes
echo -e "${YELLOW}🔍 Проверка процессов:${NC}"

if pgrep -f "voice_widget_loop" > /dev/null 2>&1; then
    PID=$(pgrep -f "voice_widget_loop" | head -1)
    echo -e "${GREEN}  ✓ Голосовой loop (PID: $PID)${NC}"
else
    echo -e "${RED}  ✗ Голосовой loop не запущен${NC}"
fi

if pgrep -f "desktop_widget" > /dev/null 2>&1; then
    PID=$(pgrep -f "desktop_widget" | head -1)
    echo -e "${GREEN}  ✓ Визуальный widget (PID: $PID)${NC}"
else
    echo -e "${RED}  ✗ Визуальный widget не запущен${NC}"
fi

echo ""
echo -e "${YELLOW}📁 Профили голоса:${NC}"

if [ -f "voice_profiles.json" ]; then
    COUNT=$(grep -o '"name"' voice_profiles.json 2>/dev/null | wc -l)
    echo -e "${GREEN}  ✓ Найдено профилей: $COUNT${NC}"
    
    # Show profile names
    if [ $COUNT -gt 0 ]; then
        echo -e "    ${BLUE}Профили:${NC}"
        grep -o '"name": "[^"]*"' voice_profiles.json | cut -d'"' -f4 | while read name; do
            echo -e "      - $name"
        done
    fi
else
    echo -e "${YELLOW}  ⚠ Профили не созданы (создадутся при первом использовании)${NC}"
fi

echo ""
echo -e "${YELLOW}🎯 Быстрые команды:${NC}"
echo -e "  ${BLUE}./run_avi.sh${NC}              - Запустить систему"
echo -e "  ${BLUE}./start_voice_system.sh start${NC}  - Альтернативный запуск"
echo -e "  ${BLUE}./start_voice_system.sh logs${NC}   - Показать последние логи"
echo -e "  ${BLUE}./start_voice_system.sh clean${NC}  - Очистить профили"

echo ""
echo -e "${BLUE}═══════════════════════════════════════════════${NC}"
