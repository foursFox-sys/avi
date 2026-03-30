# 🎭 NEON AVATAR SYSTEM - Полная инструкция

## 📋 Содержание
1. [Быстрый старт](#быстрый-старт)
2. [Архитектура системы](#архитектура-системы)
3. [Команды](#команды-avatar)
4. [Примеры использования](#примеры-использования)
5. [Расширенная кастомизация](#расширенная-кастомизация)
6. [Экспорт в движки](#экспорт-в-движки)
7. [Troubleshooting](#troubleshooting)

---

## 🚀 Быстрый старт

### Способ 1: Через приложение (рекомендуется)

```bash
cd /Users/macbook/Desktop/avi
python -m src.local_ai_assistant.app
```

Затем в консоли:
```
:avatar create
```

### Способ 2: Blender headless (автоматический)

```bash
blender --background --python blender_avatar_builder.py
```

Результат → `models/neon_avatar.fbx`

### Способ 3: Blender GUI (интерактивный)

```bash
blender
# Scripting → Open blender_avatar_builder.py → Run
```

---

## 🏗️ Архитектура системы

```
┌─────────────────────────────────────────────────────────┐
│                   app.py (Orchestrator)                  │
│                  ↓ интегрирован через:                   │
│               avatar_integration.py                       │
└──────────────────────┬──────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ↓              ↓              ↓
   avatar_manager  avatar_builder  animation_mgr
        ↓              ↓              ↓
   DB (JSON)     blender_avatar_  slots & loops
                   builder.py
```

### Компоненты:

| Файл | Назначение |
|------|-----------|
| `blender_avatar_builder.py` | Скрипт Blender (создание модели) |
| `avatar_manager.py` | Менеджер аватаров, анимаций, экспорта |
| `avatar_integration.py` | Интеграция в основное приложение |
| `app.py` | Главный интерфейс с поддержкой :avatar |

---

## 🎮 КОМАНДЫ AVATAR

### 📊 Информация

```bash
:avatar info
# → Все параметры текущего аватара

:avatar list
# → Список всех созданных аватаров

:avatar load <имя>
# → Загрузить существующий аватар
```

### 🎨 Создание и кастомизация

```bash
:avatar create
# → Создать аватар с параметрами по умолчанию

:avatar create arm_length=1.2 head_ratio=8.0
# → Создать с кастомными параметрами

:avatar customize arm_length=1.2 shoulder_width=0.35
# → Изменить параметры (требует пересоздания)
```

### 🎬 Управление анимациями

```bash
:avatar animation
# → Показать все слоты и их статус

:avatar animation idle /path/to/idle.fbx
# → Назначить анимацию на слот

:avatar animation walk /path/to/walk.fbx
# → Добавить виноходку

:avatar animation jump /path/to/jump.fbx
# :avatar animation turn_left /path/to/turn.fbx
# :avatar animation point /path/to/gesture.fbx
```

### 📤 Экспорт

```bash
:avatar export unity
# → Параметры экспорта для Unity

:avatar export unreal
# → Параметры для Unreal Engine 5

:avatar export godot
# → Параметры для Godot 4
```

---

## 💡 Примеры использования

### Пример 1: Создать стандартный аватар

```bash
:avatar create
# Ждём: ✅ AVATAR СОЗДАН УСПЕШНО!

:avatar info
# Проверяем параметры
```

### Пример 2: Создать аватар с длинными руками

```bash
:avatar create arm_length=1.25
# arm_length=1.25 → 25% длиннее

:avatar info
```

### Пример 3: Загрузить аватара из Mixamo

```bash
:avatar animation
# Видим все слоты: idle, walk, run, jump...

# Скачиваем с mixamo.com → idle.fbx
:avatar animation idle ~/Downloads/idle.fbx
# ✅ Анимация добавлена: idle

:avatar animation walk ~/Downloads/walk.fbx
:avatar animation run ~/Downloads/run.fbx

:avatar animation
# Всё назначено ✅
```

### Пример 4: Экспорт в Unity

```bash
:avatar export unity
# → видим параметры

# Затем в Unity:
# 1. Импортируешь FBX
# 2. Rig → Humanoid
# 3. Avatar → Auto
```

---

## 🎨 Расширенная кастомизация

### Изменение пропорций

В `blender_avatar_builder.py`, строка ~19-25:

```python
CONFIG = {
    "arm_length_mult": 1.15,        # длина рук +15%
    "head_ratio": 7.5,              # голова 1/7.5 от тела
    "shoulder_width": 0.35,         # ширина плеч
    "waist_width": 0.28,            # талия
    "hip_width": 0.40,              # бёдра
}
```

**Значения:**
- `head_ratio` ↓ → голова больше (6.0 = большая)
- `arm_length_mult` ↑ → руки длиннее (1.3 = очень длинные)
- `shoulder_width` ↑ → плечи шире

### Изменение неон-эффекта

Строка ~31-36:

```python
"neonsystem": {
    "emission_strength": 2.5,       # яркость (1.0-5.0)
    "wave_scale": 200.0,            # размер волн (50-300)
    "fresnel_strength": 1.8,        # сияние по краям
    "bloom_intensity": 0.9,         # свечение (0.5-1.5)
}
```

**Эффект волны:**
- `wave_scale` ↑ → волны мельче (более детально)
- `wave_scale` ↓ → волны крупнее (более плавно)

### Изменение цвета неона

Строка в `avatar_manager.py` (~80):

```python
"base_color": (0.0, 0.8, 1.0)  # (R, G, B) в диапазоне 0-1

# Примеры:
# Cyan:     (0.0, 0.8, 1.0) ✓
# Purple:   (1.0, 0.0, 1.0)
# Green:    (0.0, 1.0, 0.5)
# Pink:     (1.0, 0.2, 0.8)
# White:    (1.0, 1.0, 1.0)
```

---

## 🎮 Экспорт в движки

### Unity 2022+

1. **Экспорт из Blender:**
   ```bash
   :avatar export unity
   ```

2. **В Unity:**
   - Drag & drop `neon_avatar.fbx` в Assets
   - Выбираешь → Inspector
   - **Rig** → `Humanoid`
   - **Avatar** → `Auto`
   - Apply

3. **Использование:**
   ```csharp
   Animator animator = GetComponent<Animator>();
   animator.SetTrigger("Walk");
   ```

### Unreal Engine 5

1. **В Unreal:**
   - Content Browser → Import FBX
   - **Skeletal Mesh:** ✓
   - **Skeleton:** humanoid (или создай новый)
   - Import All
   
2. **Retarget:**
   - Animate → Retarget Manager
   - Select Source Skeleton
   - Auto-retarget

### Godot 4

1. **Экспорт в GLB:**
   ```python
   # Модифицировать export_fbx() на export_glb()
   ```

2. **В Godot:**
   - Import → Gltf
   - Scene → AnimationPlayer для анимаций

---

## 🔧 Troubleshooting

### ❌ "Blender not found in PATH"

**Решение:**
```bash
# macOS (Homebrew)
brew install blender

# Или укажи полный путь
/Applications/Blender.app/Contents/MacOS/Blender --python blender_avatar_builder.py
```

### ❌ "File not found: neon_avatar.fbx"

**Проверка:**
```bash
ls -la models/neon_avatar.fbx
```

**Решение:**
- Ждalumpy 600 секунд (может быть медленно)
- Проверь доступ к `models/`
- Запусти вручную в GUI

### ❌ Неон не светится в игре

**Unity:**
- Материал → Emission → HDR mode
- Bloom включён в Post-processing

**Unreal:**
- Material → Emissive Color → увеличь значение
- Bloom → Bloom Threshold ↓

### ❌ Аватар выглядит странно при импорте

**Проверки:**
1. Scale правильный? (должен быть ~2м)
2. Rotation правильный? (Y-up)
3. Armature экспортирован? (проверь в FBX)

**Решение в Blender:**
```python
# В скрипте, перед export:
bpy.ops.object.transform_apply(scale=True, rotation=True)
```

---

## 📊 Спецификация

| Параметр | Значение |
|----------|----------|
| Polycount | 8k–25k tris |
| Rig | Humanoid (Universal) |
| Формат | FBX (+ GLB экспорт опционально) |
| Материалы | 1x Neon (Emission + Wave) |
| Текстуры | процедурные (нет файлов) |
| Размер | ~2м |
| UV | Автоматический |
| Деформация | Automatic weights |

---

## 🎯 Следующие шаги

1. **Создай аватар:**
   ```bash
   :avatar create
   ```

2. **Скачай анимации с Mixamo:**
   - Перейди на mixamo.com
   - Выбери Humanoid
   - Скачай: Idle, Walk, Run, Jump

3. **Добавь в аватар:**
   ```bash
   :avatar animation idle ~/Downloads/Idle.fbx
   :avatar animation walk ~/Downloads/Walking.fbx
   # ... и т.д.
   ```

4. **Экспортируй для движка:**
   ```bash
   :avatar export unity
   # → Следуй инструкциям
   ```

5. **Используй в игре!** 🎮

---

## 📚 Дополнительные ресурсы

- **Mixamo (анимации):** https://www.mixamo.com
- **Blender Humanoid Rig:** https://rigify.readthedocs.io
- **Unity Import Settings:** https://docs.unity3d.com/Manual/FBXImporter-Rig.html
- **Unreal Retargeting:** https://docs.unrealengine.com/4.27/en-US/AnimatingCharacters/SkeletalMeshAnimation/Retargeting/

---

📧 Вопросы? Проверь консоль на ошибки: `--verbose` флаг при запуске
