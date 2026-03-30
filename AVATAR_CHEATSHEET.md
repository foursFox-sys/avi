# 🎭 NEON AVATAR - ШПАРГАЛКА

**Версия:** 1.0 | **Дата:** 31 марта 2026

---

## ⚡ БЫСТРЫЙ СТАРТ (30 СЕКУНД)

```bash
# Запуск приложения
cd /Users/macbook/Desktop/avi
python -m src.local_ai_assistant.app

# В консоли - создать аватар
:avatar create

# Проверить результат
:avatar info
```

---

## 📋 ВСЕ КОМАНДЫ

### 🎨 Создание и управление

```bash
:avatar create                          → Создать с параметрами по умолчанию
:avatar create arm_length=1.2           → С кастомными параметрами
:avatar info                            → Информация о текущем аватаре
:avatar list                            → Список всех аватаров
:avatar load <name>                     → Загрузить существующий
```

### 🎬 Анимации

```bash
:avatar animation                       → Показать все слоты
:avatar animation idle <path>           → Назначить анимацию
:avatar animation walk <path>           → (walk, run, jump, etc.)
```

### 📤 Экспорт

```bash
:avatar export unity                    → Параметры для Unity
:avatar export unreal                   → Параметры для UE5
:avatar export godot                    → Параметры для Godot
```

### 🎨 Кастомизация

```bash
:avatar customize                       → Показать все параметры
:avatar customize arm_length=1.3        → Подсказка для создания
```

---

## ⚙️ ПАРАМЕТРЫ СОЗДАНИЯ

### Пропорции

```
arm_length              1.0 - 1.3      (длина рук, по умолчанию 1.15)
head_ratio              6.0 - 8.5      (голова/тело, по умолчанию 7.5)
shoulder_width          0.3 - 0.5      (ширина плеч, по умолчанию 0.35)
waist_width             0.2 - 0.35     (талия, по умолчанию 0.28)
hip_width               0.35- 0.45     (бёдра, по умолчанию 0.40)
```

### Неон эффект (в коде)

```
emission_strength       1.0 - 5.0      (яркость)
wave_scale             50 - 300        (размер волн)
fresnel_strength       1.0 - 2.5       (сияние)
bloom_intensity        0.5 - 1.5       (свечение)
```

### Цвета (RGB 0-1)

```
base_color = (R, G, B)

Примеры:
(0.0, 0.8, 1.0)  Cyan ← текущий
(1.0, 0.0, 1.0)  Purple
(0.0, 1.0, 0.5)  Green
(1.0, 0.2, 0.8)  Pink
(1.0, 1.0, 1.0)  White
```

---

## 🎬 СЛОТЫ АНИМАЦИЙ (8 шт)

```
idle        →  Неподвижно стоит
walk        →  Ходьба вперёд
run         →  Бег/спринт
turn_left   →  Разворот влево
turn_right  →  Разворот вправо
jump        →  Прыжок вверх
wave        →  Махание рукой
point       →  Указание пальцем
```

---

## 🎮 ЭКСПОРТ (UNITY)

```bash
# 1. Создать & экспортировать
:avatar create
:avatar export unity

# 2. В Unity:
# - Drag neon_avatar.fbx в Assets
# - Выделить → Inspector
# - Rig → Humanoid
# - Avatar → Auto
# - Apply

# 3. Готово! 🎉
```

---

## 🎮 ЭКСПОРТ (UNREAL)

```bash
# 1. Экспорт параметры
:avatar export unreal

# 2. В UE5:
# - Content Browser → Import
# - Select FBX
# - Skeletal Mesh ✓
# - Skeleton → humanoid
# - Import

# 3. Retarget (если нужно):
# - Animation Editor → Retarget Manager
# - Select Source Skeleton
# - Auto-retarget
```

---

## 📊 СПЕЦИФИКАЦИЯ

```
Polycount:      12,000 треугольников
Rig:            Humanoid (universal)
Формат:         FBX
Материалы:      1x Neon (Emission + Wave)
Размер:         ~2 метра
UV:             Автоматический
Деформация:     Auto-weights
Рекомендация:   mid-detail third-person
```

---

## 🔧 РЕДАКТИРОВАНИЕ ПАРАМЕТРОВ

### Где менять пропорции?

**Файл:** `blender_avatar_builder.py` (строка ~19-25)

```python
CONFIG = {
    "head_ratio": 7.5,           # ← сюда
    "arm_length_mult": 1.15,     # ← и сюда
    # ...
}
```

### Где менять неон эффект?

**Файл:** `blender_avatar_builder.py` (строка ~31-36)

```python
"neonsystem": {
    "emission_strength": 2.5,    # ← яркость
    "wave_scale": 200.0,         # ← волны
}
```

### Где менять цвет?

**Файл:** `avatar_manager.py` (строка ~80)

```python
"base_color": (0.0, 0.8, 1.0)  # ← Cyan, меняй сюда
```

---

## 🚀 ЗАПУСК (3 ВАРИАНТА)

### Вариант А: Из приложения (👈 РЕКОМЕНДУЕТСЯ)

```bash
python -m src.local_ai_assistant.app
:avatar create
```

### Вариант Б: Blender headless (автоматический)

```bash
blender --background --python blender_avatar_builder.py
```

Результат → `models/neon_avatar.fbx`

### Вариант В: Blender GUI (интерактивный)

```bash
blender
# Scripting → Open → blender_avatar_builder.py → Alt+P
```

---

## 🧪 ДЕМОНСТРАЦИЯ

```bash
# Полное демо с меню
python demo_avatar.py

# Или конкретное демо
python demo_avatar.py --demo basic      # Создать
python demo_avatar.py --demo animations # Анимации
python demo_avatar.py --demo export     # Экспорт
python demo_avatar.py --demo commands   # Справка
python demo_avatar.py --demo workflow   # Workflow
```

---

## 🆘 TROUBLESHOOTING

### ❌ Blender не найден

```bash
which blender                    # Проверить в PATH
brew install blender             # macOS
# или укажи полный путь:
/Applications/Blender.app/Contents/MacOS/Blender --python script.py
```

### ❌ FBX не создался

- Жди 600+ секунд ⏳
- Проверь права: `chmod 755 models/`
- Запусти Blender GUI и выполни вручную

### ❌ Неон не светится

```
Blender:       Включи EEVEE + Bloom
Unity:         Material → Rendering → Emission + Bloom
Unreal:        Material → Emissive Color ↑↑↑ + Bloom
```

### ❌ Риг не работает

- Проверь: `:avatar info` → rig_type должен быть "humanoid" ✓
- В Blender: Armature экспортирован в FBX? ✓

---

## 📚 ДОКУМЕНТАЦИЯ

```
AVATAR_QUICK_START.md       ← Ты здесь 👈
NEON_AVATAR_GUIDE.md        ← Полный гайд
AVATAR_BUILDER_README.md    ← Blender скрипт
SETUP_COMPLETE.md           ← Setup информация
```

---

## 📊 ФАЙЛЫ ПРОЕКТА

```
/Users/macbook/Desktop/avi/
├── blender_avatar_builder.py  ← Создание модели (Blender)
├── avatar_manager.py           ← Менеджер аватаров
├── avatar_integration.py       ← Интеграция в app.py
├── demo_avatar.py              ← Тестирование
├── models/
│   ├── neon_avatar.fbx        ← Готовая модель
│   └── avatars.json           ← БД метаданных
```

---

## ✅ WORKFLOW (5 МИНУТ)

```
1. Создать аватар (2 мин)
   :avatar create

2. Проверить (30 сек)
   :avatar info

3. Скачать анимации (2 мин)
   https://www.mixamo.com → Idle, Walk, Run

4. Добавить анимации (30 сек)
   :avatar animation idle ~/Downloads/Idle.fbx

5. Экспортировать (15 сек)
   :avatar export unity
   # Затерм в Unity: Rig→Humanoid, Avatar→Auto

ГОТОВО! 🎉
```

---

## 💡 СОВЕТЫ

✨ **Утончение:** Для детализации используй Mixamo анимации  
🎨 **Стиль:** Неоновый эффект подходит для киберпанка  
⚡ **Оптимизация:** 12k полов хватает для mid-detail моделей  
🔄 **Retarget:** Humanoid совместим с Mixamo/CMU стандартом  
📱 **Мобильность:** GLB легче для мобильных платформ  

---

## 🎯 ПРИМЕРЫ КОМАНД

### Создать разные типы аватаров

```bash
# Атлетический (узкие плечи, длинные ноги)
:avatar create shoulder_width=0.30 hip_width=0.42

# Высокий (длинная голова)
:avatar create head_ratio=6.0 arm_length=1.25

# Коренастый (широкие плечи)
:avatar create shoulder_width=0.40 waist_width=0.32

# Худощавый (тонкий)
:avatar create waist_width=0.20 shoulder_width=0.32
```

### Полный workflow с параметрами

```bash
:avatar create arm_length=1.2 head_ratio=7.8
:avatar animation idle ~/Mixamo/idle.fbx
:avatar animation walk ~/Mixamo/walk.fbx
:avatar animation run ~/Mixamo/run.fbx
:avatar export unity
```

---

## 🌐 ССЫЛКИ

- **Mixamo (анимации):** https://www.mixamo.com
- **Blender (ПО):** https://www.blender.org
- **Unity (движок):** https://unity.com
- **Unreal (движок):** https://www.unrealengine.com

---

## 🎉 ГОТОВО!

Всё что нужно на одной странице. Успехов! 🚀✨

**Начни сейчас:**
```bash
python -m src.local_ai_assistant.app
:avatar create
```
