# 🎬 Neon Avatar Builder - Инструкция

## Быстрый старт

### Вариант 1: Автоматически (рекомендуется)
```bash
blender --python blender_avatar_builder.py
```

### Вариант 2: Вручную в Blender UI
1. `Blender` → `Scripting`
2. Откроешь файл `blender_avatar_builder.py`
3. `Alt+P` (или кнопка **Run**)
4. Скрипт создаёт все автоматически → экспортирует `neon_avatar.fbx`

---

## 📊 Что делает скрипт?

| Шаг | Действие | Результат |
|-----|---------|-----------|
| 1 | Создание body parts | голова, туловище, руки, ноги |
| 2 | Humanoid rigging | 30+ костей с иерархией |
| 3 | Auto-weights | деформация привязана к костям |
| 4 | Neon материал | волновая текстура + Emission |
| 5 | EEVEE Bloom | неон светится как на фото |
| 6 | FBX экспорт | game-ready формат |

---

## ⚙️ Параметры (в коде)

```python
CONFIG = {
    "arm_length_mult": 1.15,        # Длина рук: +15%
    "emission_strength": 2.5,       # Яркость неона
    "wave_scale": 200.0,            # Размер волн
    "bloom_intensity": 0.9,         # Интенсивность свечения
}
```

### Как менять пропорции?
```python
"head_ratio": 7.5,      # голова ↔ тело (уменьша́й → больше голова)
"shoulder_width": 0.35, # ширина плеч
"arm_length_mult": 1.2, # +20% длины рук
```

---

## 🎮 Интеграция в Unity / Unreal

### Unity
1. Импортируешь `neon_avatar.fbx`
2. **Rig** → `Humanoid`
3. **Avatar** → `Auto`
4. Анимации ретарджет через Humanoid

### Unreal Engine 5
1. FBX → Skeleton → `Humanoid`
2. Retarget Manager → выбираешь существующий скелет
3. Используешь существующие анимации

---

## 🔧 Troubleshooting

| Проблема | Решение |
|----------|---------|
| Неон не светится | Включи EEVEE, проверь Bloom |
| Части не соединены | Скрипт их соединяет в Join |
| Rigging криво | Увеличь полиcount (`"polycount": "high"`) |
| FBX не импортируется | Проверь путь экспорта |

---

## 📌 Отсюда дальше

- **Детализация**: Sculpt Mode → добавь мускулатуру
- **Анимации**: Mixamo → загрузи FBX → скачай анимации
- **Одежда**: Добавь дополнительные объекты, привяжи к костям
- **Текстуры**: Используй Substance Painter на базе неона

---

## 📦 Выходной формат

```
models/
  ├── neon_avatar.fbx          ← Game model
  ├── neon_avatar_anim.fbx     ← С анимациями (если добавишь)
  └── neon_avatar_material.blend ← Source для редактирования
```

**Полихаунт**: ~12,000 треугольников (под mid-detail third-person)  
**Материалы**: 1 (Neon_Master)  
**Риг**: Humanoid compatible ✅
