# 🔧 СРОЧНОЕ ВОССТАНОВЛЕНИЕ СИСТЕМЫ

## Проблема
Виджет не обрабатывает голос, всегда ответ "Занята попробуй ещё раз"

## Решение (выполните вручную в Terminal)

### Шаг 1: Убийте все процессы
```bash
killall python3 ollama 2>/dev/null
sleep 3
```

### Шаг 2: Запустите Ollama
```bash
/usr/local/bin/ollama serve
```
**Оставьте этот терминал открытым. Откройте новый терминал для шага 3.**

### Шаг 3: Проверьте что phi установлена
```bash
ollama list
# Должна быть: phi:latest
```

Если нет - скачайте:
```bash
ollama pull phi
```

### Шаг 4: Запустите виджет (в новом терминале)
```bash
cd /Users/macbook/Desktop/avi
python3 avi_widget_app.py
```

---

## ⚡ Краткая команда (одна строка)

Если хотите всё сразу - скопируйте **в новом терминале**:

```bash
killall python3 ollama 2>/dev/null; \
sleep 3; \
/usr/local/bin/ollama serve &
OLLAMA_PID=$!; \
sleep 8; \
/usr/local/bin/ollama list | grep -q phi || /usr/local/bin/ollama pull phi; \
sleep 5; \
cd /Users/macbook/Desktop/avi && python3 avi_widget_app.py
```

---

## 🎯 Проверка

После запуска виджета:
1. Говорите: "Привет"
2. Должен ответить за 5-6 сек (не "Занята")
3. Попробуйте команду: "Какого ты цвета?"

---

## 📊 Если всё ещё не работает

Проверьте логи:
```bash
# Логи Ollama
tail -100 /tmp/ollama_recovery.log

# Логи виджета  
tail -100 /tmp/avi_fixed.log
```

---

## 🚨 САМАЯ ЧАСТАЯ ОШИБКА

**Ollama не запущена!** Проверьте:
```bash
ps aux | grep ollama
# Должно быть: /usr/local/bin/ollama serve
```

Если нет - запустите в отдельном терминале и **оставьте открытым**.
