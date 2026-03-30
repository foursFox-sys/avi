#!/usr/bin/env python3
"""Диагностика системы AVI"""

import subprocess
import sys
import time
import requests

def run_cmd(cmd):
    """Выполнить команду"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
        return result.stdout.strip() if result.returncode == 0 else None
    except:
        return None

# 1. Проверка Ollama
print("🔍 ДИАГНОСТИКА СИСТЕМЫ AVI")
print("="*50)

print("\n1️⃣ Ollama процесс:")
ollama_pid = run_cmd("pgrep -f 'ollama serve'")
if ollama_pid:
    print(f"  ✅ Работает (PID {ollama_pid})")
else:
    print("  ❌ НЕ ЗАПУЩЕНА - запускаю...")
    run_cmd("/usr/local/bin/ollama serve &")
    time.sleep(5)

# 2. Проверка API
print("\n2️⃣ Ollama API (порт 11434):")
try:
    resp = requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
    data = resp.json()
    models = [m["name"] for m in data.get("models", [])]
    print(f"  ✅ Работает. Моделей: {len(models)}")
    for m in models:
        print(f"     • {m}")
except Exception as e:
    print(f"  ❌ Ошибка: {e}")

# 3. Проверка phi
print("\n3️⃣ Модель phi:")
phi_exists = "phi" in run_cmd("/usr/local/bin/ollama list") if run_cmd("/usr/local/bin/ollama list") else False
if phi_exists:
    print("  ✅ Установлена")
else:
    print("  ❌ Не установлена - скачиваю...")
    run_cmd("/usr/local/bin/ollama pull phi &")

# 4. Проверка виджета
print("\n4️⃣ Виджет AVI:")
widget_pid = run_cmd("pgrep -f 'avi_widget_app'")
if widget_pid:
    print(f"  ✅ Работает (PID {widget_pid})")
else:
    print("  ❌ НЕ ЗАПУЩЕН - запускаю...")
    run_cmd("cd /Users/macbook/Desktop/avi && python3 avi_widget_app.py &")
    time.sleep(3)
    widget_pid = run_cmd("pgrep -f 'avi_widget_app'")
    if widget_pid:
        print(f"  ✅ Запущен (PID {widget_pid})")

print("\n" + "="*50)
print("✅ Диагностика завершена")
print("\nЕсли проблема сохраняется, проверьте:")
print("  tail -100 /tmp/avi_recovery.log")
print("  tail -100 /tmp/ollama_recovery.log")
