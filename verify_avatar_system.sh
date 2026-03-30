#!/bin/bash
# 🎭 AVATAR SYSTEM SETUP VERIFICATION
# Проверяет что всё создано и готово к использованию

set -e

PROJECT_DIR="/Users/macbook/Desktop/avi"
REQUIRED_FILES=(
    "blender_avatar_builder.py"
    "avatar_manager.py"
    "avatar_integration.py"
    "demo_avatar.py"
    "AVATAR_QUICK_START.md"
    "AVATAR_CHEATSHEET.md"
    "NEON_AVATAR_GUIDE.md"
    "AVATAR_BUILDER_README.md"
    "AVATAR_SYSTEM_INDEX.md"
)

echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║           🎭 NEON AVATAR SYSTEM - VERIFICATION                    ║"
echo "║                                                                    ║"
echo "║  Проверка что всё необходимое создано и готово к использованию    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Check project directory
echo "🔍 Проверка директории проекта..."
if [ -d "$PROJECT_DIR" ]; then
    echo "   ✅ Директория найдена: $PROJECT_DIR"
else
    echo "   ❌ Директория не найдена: $PROJECT_DIR"
    exit 1
fi

echo ""
echo "📋 Проверка файлов..."

MISSING=0
for file in "${REQUIRED_FILES[@]}"; do
    filepath="$PROJECT_DIR/$file"
    if [ -f "$filepath" ]; then
        size_kb=$(du -k "$filepath" | cut -f1)
        echo "   ✅ $file ($size_kb KB)"
    else
        echo "   ❌ $file (НЕ НАЙДЕН)"
        ((MISSING++))
    fi
done

echo ""

if [ $MISSING -eq 0 ]; then
    echo "✅ ВСЕ ФАЙЛЫ НА МЕСТЕ"
else
    echo "⚠️  Отсутствует $MISSING файлов"
fi

# Check Python environment
echo ""
echo "🐍 Проверка Python окружения..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "   ✅ Python найден: $PYTHON_VERSION"
else
    echo "   ❌ Python3 не найден в PATH"
fi

# Check if src directory exists
echo ""
echo "📁 Проверка структуры src..."
if [ -d "$PROJECT_DIR/src/local_ai_assistant" ]; then
    echo "   ✅ Директория src/local_ai_assistant найдена"
    
    # Check for avatar modules
    if [ -f "$PROJECT_DIR/src/local_ai_assistant/avatar_manager.py" ]; then
        echo "   ✅ avatar_manager.py установлен"
    fi
    
    if [ -f "$PROJECT_DIR/src/local_ai_assistant/avatar_integration.py" ]; then
        echo "   ✅ avatar_integration.py установлен"
    fi
else
    echo "   ❌ Директория src/local_ai_assistant не найдена"
fi

# Check models directory
echo ""
echo "📦 Проверка директории models..."
if [ -d "$PROJECT_DIR/models" ]; then
    echo "   ✅ Директория models существует"
    
    # Check if models are writable
    if [ -w "$PROJECT_DIR/models" ]; then
        echo "   ✅ Права на запись: OK"
    else
        echo "   ⚠️  Нет прав на запись в models/"
    fi
else
    echo "   ⚠️  Директория models не существует (создастся при первом запуске)"
fi

# Quick stats
echo ""
echo "📊 СТАТИСТИКА"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

TOTAL_FILES=$(find "$PROJECT_DIR" -maxdepth 1 -type f | wc -l)
TOTAL_SIZE=$(du -sh "$PROJECT_DIR" | cut -f1)
PYTHON_FILES=$(find "$PROJECT_DIR" -maxdepth 1 -name "*.py" | wc -l)
MD_FILES=$(find "$PROJECT_DIR" -maxdepth 1 -name "*.md" | wc -l)

echo "  📄 Всего файлов в проекте: $TOTAL_FILES"
echo "  🐍 Python файлов: $PYTHON_FILES"
echo "  📖 документальных файлов: $MD_FILES"
echo "  💾 Размер проекта: $TOTAL_SIZE"

# Quick reference
echo ""
echo "🚀 БЫСТРЫЙ СТАРТ"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  1️⃣  Запусти приложение:"
echo "     cd $PROJECT_DIR"
echo "     python -m src.local_ai_assistant.app"
echo ""
echo "  2️⃣  В консоли создай аватар:"
echo "     :avatar create"
echo ""
echo "  3️⃣  Или запусти демонстрацию:"
echo "     python demo_avatar.py"
echo ""

# Documentation roadmap
echo ""
echo "📚 ДОКУМЕНТАЦИЯ"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  👉 Начни отсюда: AVATAR_QUICK_START.md"
echo "     Быстрый старт за 30 секунд"
echo ""
echo "  📖 Полная инструкция: NEON_AVATAR_GUIDE.md"
echo "     Все возможности и параметры"
echo ""
echo "  ⚡ Шпаргалка: AVATAR_CHEATSHEET.md"
echo "     Все команды и параметры на одной странице"
echo ""
echo "  🔍 Индекс: AVATAR_SYSTEM_INDEX.md"
echo "     Ориентирование в системе"
echo ""

# Check if blender is available
echo ""
echo "🎬 ПРОВЕРКА BLENDER"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if command -v blender &> /dev/null; then
    BLENDER_VERSION=$(blender --version 2>&1 | head -1)
    echo "  ✅ Blender найден: $BLENDER_VERSION"
    BLENDER_AVAILABLE=1
else
    echo "  ⚠️  Blender НЕ найден в PATH"
    echo "     Установи: brew install blender"
    BLENDER_AVAILABLE=0
fi

# Final summary
echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"

if [ $MISSING -eq 0 ] && [ $BLENDER_AVAILABLE -eq 1 ]; then
    echo "║  ✅ СИСТЕМА ПОЛНОСТЬЮ ГОТОВА К ИСПОЛЬЗОВАНИЮ!                   ║"
elif [ $MISSING -eq 0 ]; then
    echo "║  ⚠️  Систем готова, но Blender не найден                         ║"
    echo "║     Установи: brew install blender                              ║"
else
    echo "║  ❌ НАЙДЕНЫ ПРОБЛЕМЫ - проверь лог выше                          ║"
fi

echo "║                                                                    ║"
echo "║  Начни с: python -m src.local_ai_assistant.app                    ║"
echo "║  Затем: :avatar create                                            ║"
echo "║                                                                    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""
