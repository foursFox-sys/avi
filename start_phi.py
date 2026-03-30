#!/usr/bin/env python3
"""Запуск phi + виджета - просто"""
import subprocess
import time
import os

os.chdir('/Users/macbook/Desktop/avi')

# 1. Убей всё
subprocess.call("killall -9 python3 ollama 2>/dev/null", shell=True)
time.sleep(2)

# 2. Запусти Ollama
print("🚀 Запускаю Ollama с phi...")
subprocess.Popen("/usr/local/bin/ollama serve", shell=True, 
                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(15)

# 3. Запусти виджет
print("🎯 Запускаю виджет AVI...")
subprocess.Popen("python3 avi_widget_app.py", shell=True,
                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(3)

print("✅ ГОТОВО!")
print("  • Ollama: http://127.0.0.1:11434")
print("  • Модель: phi")
print("  • Виджет: открыт на вашем экране")
print("")
print("💬 Говорите в микрофон!")
