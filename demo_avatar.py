#!/usr/bin/env python3
"""
Quick Test & Demo Script
Быстрая демонстрация системы управления аватаром

Запуск:
    python demo_avatar.py
"""

import sys
from pathlib import Path

# Добавляем src в PATH
sys.path.insert(0, str(Path(__file__).parent / "src"))

from local_ai_assistant.avatar_manager import (
    AvatarManager,
    AnimationManager,
    ExportPresets,
    print_avatar_report,
)

def demo_basic():
    """Демо: Базовое создание аватара"""
    print("\n" + "="*70)
    print("🎬 DEMO 1: Создание базового аватара")
    print("="*70)
    
    manager = AvatarManager()
    
    print("\n[1/3] Создание модели...")
    print("      (это может занять несколько минут...)")
    
    result = manager.create_neon_avatar()
    
    if result["status"] == "success":
        print("\n[2/3] Получение информации...")
        info = manager.get_avatar_info()
        
        print("\n[3/3] Вывод отчёта...")
        print_avatar_report(info)
    else:
        print(f"❌ Ошибка: {result.get('message')}")

def demo_animations():
    """Демо: Управление анимациями"""
    print("\n" + "="*70)
    print("🎬 DEMO 2: Управление анимациями")
    print("="*70)
    
    manager = AvatarManager()
    
    # Загружаем или создаём
    if not manager.avatar_manager.current_avatar:
        print("Загружаю существующий аватар...")
        avatars = manager.list_all_avatars()
        if avatars:
            avatar_name = list(avatars.keys())[0]
            manager.load_avatar(avatar_name)
    
    if manager.animation_manager:
        anim_mgr = manager.animation_manager
        
        print("\nДоступные слоты анимаций:")
        slots = anim_mgr.list_available_slots()
        for i, (slot, desc) in enumerate(slots.items(), 1):
            print(f"  {i}. {slot}: {desc}")
        
        print("\n⚠️  Для добавления анимаций нужны FBX файлы от Mixamo")
        print("   Можешь скачать с: https://www.mixamo.com")

def demo_export():
    """Демо: Экспорт для разных движков"""
    print("\n" + "="*70)
    print("🎬 DEMO 3: Экспорт для игровых движков")
    print("="*70)
    
    engines = ["unity", "unreal", "godot"]
    
    for engine in engines:
        preset = ExportPresets.get_preset(engine)
        
        print(f"\n📤 {engine.upper()}:")
        print(f"   Формат: {preset['format']}")
        print(f"   Опции:")
        for key, val in preset["options"].items():
            print(f"     • {key}: {val}")

def demo_commands():
    """Демо: Показывает все доступные команды"""
    print("\n" + "="*70)
    print("🎬 DEMO 4: Справка по командам")
    print("="*70)
    
    commands = {
        ":avatar create": "Создать новый аватар",
        ":avatar create arm_length=1.2": "Создать с пользовательскими параметрами",
        ":avatar info": "Показать информацию о текущем аватаре",
        ":avatar list": "Список всех созданных аватаров",
        ":avatar load <name>": "Загрузить существующий аватар",
        ":avatar animation": "Показать слоты анимаций",
        ":avatar animation idle <path>": "Добавить анимацию на слот",
        ":avatar customize <params>": "Показать параметры кастомизации",
        ":avatar export unity": "Параметры экспорта для Unity",
        ":avatar export unreal": "Параметры экспорта для UE5",
    }
    
    print("\nДоступные команды (запусти в главном приложении):\n")
    for cmd, desc in commands.items():
        print(f"  {cmd:<45} → {desc}")
    
    print("\n💡 Пример использования:")
    print("   1. python -m src.local_ai_assistant.app")
    print("   2. :avatar create")
    print("   3. :avatar info")
    print("   4. :avatar animation")

def demo_workflow():
    """Демо: Полный workflow"""
    print("\n" + "="*70)
    print("🎬 DEMO 5: Полный workflow создания аватара для игры")
    print("="*70)
    
    workflow = """
    Шаг 1: СОЗДАНИЕ МОДЕЛИ
    ━━━━━━━━━━━━━━━━━━━━
    
    Опция A (автоматический):
    $ python -m src.local_ai_assistant.app
    > :avatar create
    
    Опция B (Blender GUI):
    $ blender
    > Scripting → File → blender_avatar_builder.py → Run
    
    
    Шаг 2: СКАЧИВАНИЕ АНИМАЦИЙ
    ━━━━━━━━━━━━━━━━━━━━━━━━
    
    1. Перейди на https://www.mixamo.com
    2. Выбери модель (humanoid)
    3. Скачай анимации:
       - Idle
       - Walking Forward
       - Running
       - Jumping
    
    
    Шаг 3: ДОБАВЛЕНИЕ АНИМАЦИЙ В АВАТАР
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
    > :avatar animation idle ~/Downloads/Idle.fbx
    > :avatar animation walk ~/Downloads/Walking.fbx
    > :avatar animation run ~/Downloads/Running.fbx
    > :avatar animation jump ~/Downloads/Jump.fbx
    
    Проверка:
    > :avatar animation
    
    
    Шаг 4: ЭКСПОРТ В ДВИЖОК
    ━━━━━━━━━━━━━━━━━━━━
    
    Для Unity:
    > :avatar export unity
    # Затем в Unity: FBX → Rig=Humanoid → Avatar=Auto
    
    Для Unreal:
    > :avatar export unreal
    # Затем в UE5: Import → Skeleton → Retarget
    
    
    Шаг 5: GEBRUIK В ИГРЕ 🎮
    ━━━━━━━━━━━━━━━━━━━━
    
    Unity:
    var animator = GetComponent<Animator>();
    animator.SetTrigger("idle");
    animator.SetTrigger("walk");
    
    Unreal:
    PlayMontage(IdleAnimation);
    PlayMontage(WalkAnimation);
    """
    
    print(workflow)

def menu():
    """Интерактивное меню"""
    print("\n" + "="*70)
    print("🎭 NEON AVATAR SYSTEM - DEMO")
    print("="*70)
    
    options = {
        "1": ("Создать аватар (может быть долго)", demo_basic),
        "2": ("Управление анимациями", demo_animations),
        "3": ("Экспорт для движков", demo_export),
        "4": ("Справка по командам", demo_commands),
        "5": ("Полный workflow", demo_workflow),
        "0": ("Выход", lambda: None),
    }
    
    print("\nВыбери опцию:\n")
    for key, (desc, _) in options.items():
        print(f"  {key}. {desc}")
    
    choice = input("\n> ").strip()
    
    if choice in options:
        title, func = options[choice]
        if choice != "0":
            func()
            input("\n[Нажми Enter для продолжения]")
    else:
        print("❌ Неизвестный выбор")

def main():
    """Главная функция"""
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                   🎭 NEON AVATAR SYSTEM                              ║
║                                                                      ║
║  Быстрое тестирование и демонстрация системы управления 3D аватаром  ║
╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    while True:
        menu()
        choice = input("\nПродолжить? (y/n) ").strip().lower()
        if choice != 'y':
            break
    
    print("\n✅ Спасибо за использование! До встречи! 👋\n")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Neon Avatar Demo")
    parser.add_argument(
        "--demo",
        choices=["basic", "animations", "export", "commands", "workflow"],
        help="Запустить конкретное демо"
    )
    
    args = parser.parse_args()
    
    if args.demo == "basic":
        demo_basic()
    elif args.demo == "animations":
        demo_animations()
    elif args.demo == "export":
        demo_export()
    elif args.demo == "commands":
        demo_commands()
    elif args.demo == "workflow":
        demo_workflow()
    else:
        main()
