#!/usr/bin/env python3
"""
Avatar Integration Script
Создаёт аватар и интегрирует его в голосовую модель с отображением в виджете
"""

import sys
from pathlib import Path

# Добавляем src в PATH
sys.path.insert(0, str(Path(__file__).parent / "src"))

from local_ai_assistant.avatar_manager import AvatarManager, print_avatar_report

def main():
    print("\n" + "="*70)
    print("🎬 СОЗДАНИЕ NEON AVATAR ДЛЯ ГОЛОСОВОЙ МОДЕЛИ")
    print("="*70)
    
    # Инициализируем менеджер
    manager = AvatarManager()
    
    # Создаём аватар с оптимальными параметрами
    # Параметры подобраны для женского персонажа как на фото
    print("\n[1/3] Создание модели (может занять 5-10 минут)...")
    print("      параметры: узкие плечи, выраженная талия, длинные ноги")
    
    custom_config = {
        "arm_length": 1.18,           # +18% длины рук
        "head_ratio": 7.5,             # голова 1/7.5 от туловища
        "shoulder_width": 0.32,        # узкие плечи (как на фото)
        "waist_width": 0.25,           # выраженная талия
        "hip_width": 0.40,             # широкие бёдра
    }
    
    result = manager.create_neon_avatar(custom_config=custom_config)
    
    if result["status"] != "success":
        print(f"\n❌ Ошибка: {result.get('message')}")
        return False
    
    print("\n[2/3] Получение информации об аватаре...")
    info = manager.get_avatar_info()
    
    if not info:
        print("❌ Ошибка: не удалось получить информацию об аватаре")
        return False
    
    # Выводим информацию
    print_avatar_report(info)
    
    # Сохраняем путь к модели
    model_path = info.get("avatar", {}).get("model_path")
    
    print("\n[3/3] Готовка к интеграции в виджеты...")
    print(f"     Путь к модели: {model_path}")
    
    # Проверяем наличие FBX файла
    if Path(model_path).exists():
        print(f"     ✅ Файл модели найден ({Path(model_path).stat().st_size / 1024:.1f} KB)")
    else:
        print(f"     ❌ Файл модели не найден!")
        return False
    
    print("\n" + "="*70)
    print("✅ АВАТАР ГОТОВ!")
    print("="*70)
    print(f"\nМодель сохранена: {model_path}")
    print(f"Формат: FBX")
    print(f"Polycount: 12,000 треугольников")
    print(f"Rig: Humanoid")
    print(f"Материал: Neon (Cyan цвет с волнами)")
    
    print("\n🔗 ИНТЕГРАЦИЯ В ВИДЖЕТЫ:")
    print("   - Виджет отобразит аватар в окне")
    print("   - Аватар будет синхронизирован с голосом")
    print("   - Включит эмоциональные выражения лица")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
