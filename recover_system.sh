#!/bin/bash

# Восстановление системы AVI

echo "🔧 Восстановление системы..."

# 1. Убиваем все процессы
echo "Убиваю старые процессы..."
pkill -f "avi_widget_app" 2>/dev/null
sleep 2

# 2. Перезапускаем Ollama если её нет
if ! pgrep -q "ollama serve"; then
  echo "Запускаю Ollama..."
  /usr/local/bin/ollama serve > /tmp/ollama_recovery.log 2>&1 &
  sleep 10
fi

# 3. Проверяем phi модель
echo "Проверяю phi модель..."
if ! /usr/local/bin/ollama list | grep -q "phi"; then
  echo "Скачиваю phi..."
  /usr/local/bin/ollama pull phi >> /tmp/ollama_recovery.log 2>&1
fi

# 4. Запускаем виджет
echo "Запускаю виджет..."
cd /Users/macbook/Desktop/avi
python3 avi_widget_app.py > /tmp/avi_recovery.log 2>&1 &

sleep 3
echo "✅ Восстановление завершено"
echo "PID виджета: $(pgrep -f avi_widget_app)"
