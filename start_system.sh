#!/bin/bash
# Запуск через screen для избежания проблем с терминалом

cd /Users/macbook/Desktop/avi

# Убейте всё старое
killall python3 2>/dev/null
killall ollama 2>/dev/null

sleep 3

# Запустите Ollama
/usr/local/bin/ollama serve &
OLLAMA_PID=$!

sleep 10

# Убедитесь что phi есть
/usr/local/bin/ollama list | grep -q phi || /usr/local/bin/ollama pull phi

# Запустите виджет
python3 avi_widget_app.py
