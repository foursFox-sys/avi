#!/usr/bin/env python3
"""Автоматическое исправление системы AVI"""

import subprocess
import time
import os

os.chdir('/Users/macbook/Desktop/avi')

def run(cmd, wait=False):
    """Выполнить команду"""
    if wait:
        subprocess.run(cmd, shell=True)
    else:
        subprocess.Popen(cmd, shell=True)

print("🔧 Исправление системы...")

# 1. Убиваем всё
run("killall python3 2>/dev/null")
run("killall ollama 2>/dev/null")
time.sleep(2)

# 2. Запускаем Ollama
print("Запускаю Ollama...")
run("nohup /usr/local/bin/ollama serve > /tmp/ollama_fix.log 2>&1 &")
time.sleep(8)

# 3. Проверяем phi
print("Проверяю phi модель...")
result = subprocess.run("/usr/local/bin/ollama list", shell=True, capture_output=True, text=True)
if "phi" not in result.stdout:
    print("Скачиваю phi модель...")
    run("nohup /usr/local/bin/ollama pull phi >> /tmp/ollama_fix.log 2>&1 &", wait=True)

# 4. Запускаем виджет
print("Запускаю виджет AVI...")
run("nohup python3 avi_widget_app.py > /tmp/avi_fixed.log 2>&1 &")
time.sleep(3)

print("✅ Система восстановлена")
print("\nПроверьте:")
print("  ps aux | grep avi_widget_app")
print("  tail -50 /tmp/avi_fixed.log")
