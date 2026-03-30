# AVI VOICE WIDGET - QUICK START

**Актуально на:** 31 марта 2026

## 🎯 Что работает сейчас

1. ✅ Фоновый виджет с голографическим аватаром (WKWebView).
2. ✅ Голосовой ввод (микрофон) и ответы ассистента.
3. ✅ Контекст диалога сохраняется между сессиями.
4. ✅ Идентификация владельца по голосу:
   - Первый успешный голос регистрируется автоматически.
   - Можно явно сказать: **"Ави, запомни мой голос"**.
   - Нераспознанный голос не проходит блокировал.

## 🚀 Быстрый запуск

### Способ 1: Через скрипт (рекомендуется)

```bash
cd /Users/macbook/Desktop/avi
bash launch_widget.sh
```

### Способ 2: Прямо из Python

```bash
cd /Users/macbook/Desktop/avi
.venv/bin/python avi_widget_app.py
```

## 🎤 Первый запуск голоса (ВАЖНО)

1. **Проверьте микрофон:**
   ```bash
   .venv/bin/python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"
   ```
   В выводе должны появиться микрофоны, например: `['Микрофон MacBook Air', 'Динамики MacBook Air']`

2. **Откройте виджет** и нажмите кнопку 🎤 в интерфейсе.

3. **Разрешите доступ к микрофону** — появится запрос macOS (Системные настройки → Конфиденциальность и безопасность → Микрофон).

4. **Произнесите фразу:**
   ```
   Ави, запомни мой голос
   ```

5. **После регистрации попробуйте команду:**
   ```
   Ави, какая погода сегодня
   ```

## 📍 Где хранятся данные

- **История диалога:** `~/.avi_history.json`
- **Голосовые профили:** `/Users/macbook/Desktop/avi/voice_profiles.json`

## ⚙️ Как устранить распространённые проблемы

### Проблема: Микрофон не работает

1. Проверьте доступ:
   ```
   Системные настройки → Конфиденциальность и безопасность → Микрофон → разрешить для Python
   ```

2. Проверьте установку PyAudio в проекте:
   ```bash
   .venv/bin/python -c "import pyaudio; print('OK')"
   ```

3. Если ошибка — переустановите:
   ```bash
   .venv/bin/pip install --force-reinstall pyaudio
   ```

### Проблема: Голос не распознается

- Говорите четче и громче (выше 40 дБ, энергетический порог: 3000).
- Убедитесь, что нет фонового шума.
- Попробуйте еще раз: виджет должен показать "Слушаю..." в состоянии.

### Проблема: Виджет зависает после команды голосом

**[ИСПРАВЛЕНО в v1.2]** Добавлен таймаут 35 сек для LLM + защита от исключений.

**Причины и решения:**

| Причина | Решение |
|---------|---------|
| **LLM не работает** | `curl http://127.0.0.1:11434/api/tags` → должна вернуться JSON |
| **Ollama не запущена** | Запустите: `ollama serve` |
| **Модель загружается** | Дождитесь: `ollama pull qwen2.5:3b` |
| **Первый запрос медленный** | Это нормально (~30 сек). Последующие быстрее. |
| **Зависание > 35 сек** | ⚡ Автоматически вернёт "Таймаут" и продолжит слушать |

**Что делать если зависает:**

1. Перезапустите виджет:
   ```bash
   pkill -f avi_widget_app; sleep 2; bash launch_widget.sh
   ```

2. Проверьте Ollama:
   ```bash
   ps aux | grep ollama
   # Если не видно, запустите: ollama serve
   ```

3. Увеличьте таймаут в коде (если часто тайм-ауты):
   - Откройте `avi_widget_app.py`
   - Строка ~180: `response = future.result(timeout=35)`
   - Измените на `timeout=60` для 60 сек

**Логи ошибок:**
```bash
tail -50 /tmp/avi_widget.log
```

---

## 🔧 Дополнительно: система 3D аватара
|------|-----------|
| **blender_avatar_builder.py** | 🔧 Скрипт Blender для автоматического создания модели |
| **src/local_ai_assistant/avatar_manager.py** | 📊 Менеджер аватаров, анимаций и экспорта |
| **src/local_ai_assistant/avatar_integration.py** | 🔗 Интеграция в главное приложение (app.py) |
| **demo_avatar.py** | 🎬 Демонстрация и тестирование |
| **NEON_AVATAR_GUIDE.md** | 📖 Полная документация |
| **AVATAR_BUILDER_README.md** | 📝 Инструкция для скрипта Blender |

---

## 🚀 ЗАПУСК (3 способа)

### 🎨 Способ 1: Из приложения (РЕКОМЕНДУЕТСЯ)

```bash
cd /Users/macbook/Desktop/avi
python -m src.local_ai_assistant.app
```

Затем в консоли:
```
:avatar create
```

✅ Все команды:
- `:avatar create` — создать аватар
- `:avatar info` — информация
- `:avatar animation` — управлять анимациями
- `:avatar export unity` — экспорт для Unity

### 🖥️ Способ 2: Blender headless (автоматический)

```bash
blender --background --python blender_avatar_builder.py
```

Результат: `models/neon_avatar.fbx`

### 🎭 Способ 3: Blender GUI (интерактивный)

```bash
blender
# Scripting → File → Open → blender_avatar_builder.py → Alt+P (Run)
```

### 🧪 Способ 4: Демо-скрипт (для тестирования)

```bash
python demo_avatar.py
# Интерактивное меню со всеми опциями
```

---

## 🎮 ПРИМЕРЫ USE CASES

### Пример 1: Создать стандартный неон-аватар

```bash
python -m src.local_ai_assistant.app
> :avatar create
> :avatar info
```

### Пример 2: Аватар с длинными руками

```bash
:avatar create arm_length=1.25
```

### Пример 3: Добавить анимации (из Mixamo)

```bash
# Сначала скачай с https://www.mixamo.com

:avatar animation idle ~/Downloads/Idle.fbx
:avatar animation walk ~/Downloads/Walking.fbx
:avatar animation run ~/Downloads/Running.fbx

:avatar animation  # проверка
```

### Пример 4: Экспорт в Unity

```bash
:avatar export unity
# Затем в Unity: FBX → Rig=Humanoid → Avatar=Auto
```

---

## 📊 СПЕЦИФИКАЦИЯ

```
✓ Polycount:        8k–25k tris (mid-detail)
✓ Rig:              Humanoid (совместим с retarget)
✓ Формат:          FBX + опционально GLB
✓ Материалы:       1x Neon (Emission + Wave)
✓ Текстуры:        Процедурные (нет файлов)
✓ Размер модели:   ~2м
✓ Деформация:      Automatic weights
✓ Анимации:        8 слотов готовых (idle, walk, run...)
```

---

## 🎨 ПАРАМЕТРЫ КАСТОМИЗАЦИИ

### Пропорции тела

```bash
:avatar create \
  arm_length=1.2 \
  head_ratio=7.8 \
  shoulder_width=0.35
```

**Значения:**
- `arm_length` (1.0-1.3): длина рук
- `head_ratio` (6.0-8.5): пропорция голова/тело
- `shoulder_width` (0.3-0.5): ширина плеч
- `hip_width` (0.35-0.45): ширина бёдер

### Эффект неона

В коде `blender_avatar_builder.py`, строка ~32:

```python
"neonsystem": {
    "emission_strength": 2.5,    # яркость: 1.0-5.0
    "wave_scale": 200.0,         # волны: 50-300
    "fresnel_strength": 1.8,     # свечение: 1.0-2.5
    "bloom_intensity": 0.9,      # bloom: 0.5-1.5
}
```

### Цвет неона

В `src/local_ai_assistant/avatar_manager.py`, строка ~80:

```python
"base_color": (0.0, 0.8, 1.0)  # R, G, B (0-1)

# Предустановки:
# Cyan:   (0.0, 0.8, 1.0) ← текущий
# Purple: (1.0, 0.0, 1.0)
# Green:  (0.0, 1.0, 0.5)
# Pink:   (1.0, 0.2, 0.8)
```

---

## 🎮 ЭКСПОРТ В ДВИЖКИ

### Unity 2022+

```bash
:avatar export unity
```

В Unity:
1. Drag FBX в Assets
2. Inspector → Rig = **Humanoid**
3. Inspector → Avatar = **Auto**

### Unreal Engine 5

```bash
:avatar export unreal
```

В UE5:
1. Content → Import FBX
2. Skeletal Mesh ✓
3. Skeleton → humanoid
4. Retarget Manager (если нужно)

### Godot 4

```bash
:avatar export godot
```

(Требуется экспорт в GLB формате)

---

## ⚙️ АРХИТЕКТУРА

```
📁 /Users/macbook/Desktop/avi/
├── blender_avatar_builder.py    ← Создание модели
├── demo_avatar.py               ← Тестирование
├── src/
│   └── local_ai_assistant/
│       ├── app.py               ← Главный интерфейс (:avatar команды)
│       ├── avatar_manager.py     ← Менеджер (CRUD, экспорт)
│       ├── avatar_integration.py ← Интеграция с app.py
│       └── ... другие модули
└── models/
    ├── neon_avatar.fbx          ← Готовая модель
    └── avatars.json             ← БД метаданных
```

---

## 🔍 ПРОВЕРКА РАБОТЫ

```bash
# 1. Проверить что файлы созданы
ls -la blender_avatar_builder.py src/local_ai_assistant/avatar_manager.py

# 2. Запустить демо
python demo_avatar.py

# 3. Запустить приложение
python -m src.local_ai_assistant.app

# 4. Создать аватар
:avatar create

# 5. Проверить
:avatar info
```

---

## 🆘 ЧАСТЫЕ ПРОБЛЕМЫ

| Проблема | Решение |
|----------|---------|
| Blender не найден | `brew install blender` или укажи полный путь |
| Medialoud создания (600s) | Нормально для первого раза, терпение 🙂 |
| FBX не создался | Проверь права на `models/` и прохождение скрипта |
| Неон не светится | Включи EEVEE и Bloom в Blender/движке |
| Риг не работает | Проверь что rig_type = "humanoid" |

---

## 📚 ДОКУМЕНТАЦИЯ

- **Полный гайд:** `NEON_AVATAR_GUIDE.md`
- **Blender скрипт:** `AVATAR_BUILDER_README.md`
- **API/Код:** Смотри docstrings в `src/local_ai_assistant/avatar_manager.py`

---

## ✅ СЛЕДУЮЩИЕ ШАГИ

1. **Создать первого аватара:**
   ```bash
   python -m src.local_ai_assistant.app
   :avatar create
   ```

2. **Скачать анимации:** https://www.mixamo.com

3. **Добавить анимации:**
   ```bash
   :avatar animation idle ~/Downloads/Idle.fbx
   ```

4. **Экспортировать:** `:avatar export unity`

5. **Использовать в игре!** 🎮

---

## 📞 КОНТАКТЫ & ПОДДЕРЖКА

- Проверь консоль на ошибки
- Смотри документацию в `NEON_AVATAR_GUIDE.md`
- Используй `:avatar list` для просмотра созданных аватаров

---

## 🎉 ГОТОВО!

Система полностью настроена и готова к использованию.

**Начни с:**
```bash
python demo_avatar.py
```

или

```bash
python -m src.local_ai_assistant.app
:avatar create
```

Удачи! 🚀✨
