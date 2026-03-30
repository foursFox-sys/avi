#!/usr/bin/env python3
import subprocess
import time

# Запустить исправление
subprocess.run("python3 /Users/macbook/Desktop/avi/fix_system.py", shell=True)

# Подождать
time.sleep(10)

# Записать статус
with open('/tmp/avi_status.txt', 'w') as f:
    result = subprocess.run("ps aux | grep -E 'avi_widget|ollama' | grep -v grep", 
                          shell=True, capture_output=True, text=True)
    f.write(result.stdout)
    f.write("\nЯвляется ли виджет PID: " + (subprocess.run("pgrep -f avi_widget_app", shell=True, capture_output=True, text=True).stdout.strip() or "НЕТ"))
