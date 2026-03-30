#!/usr/bin/env python3
"""
Avatar Voice Integration
Запускает неон-аватар синхронизированный с голосовой моделью
"""

import sys
from pathlib import Path
import json
import threading
import time

# Добавляем src в PATH
sys.path.insert(0, str(Path(__file__).parent / "src"))

from local_ai_assistant.avatar_neon_widget import NeonAvatarWidget
from local_ai_assistant.avatar_manager import AvatarManager

def create_avatar_if_needed():
    """Создаёт аватар если его нет"""
    models_dir = Path(__file__).parent / "models"
    model_path = models_dir / "neon_avatar.fbx"
    
    if model_path.exists():
        print(f"✅ Аватар уже создан: {model_path}")
        return True
    
    print("\n🎬 Создание аватара...")
    manager = AvatarManager()
    
    custom_config = {
        "arm_length": 1.18,
        "head_ratio": 7.5,
        "shoulder_width": 0.32,
        "waist_width": 0.25,
        "hip_width": 0.40,
    }
    
    result = manager.create_neon_avatar(custom_config=custom_config)
    return result["status"] == "success"

def setup_voice_integration(avatar: NeonAvatarWidget):
    """Настраивает интеграцию голоса с аватаром"""
    emotion_file = Path("/tmp/avi_emotion.json")
    last_mtime = 0
    
    def emotion_monitor():
        """Мониторит изменения эмоций"""
        nonlocal last_mtime
        
        while True:
            if emotion_file.exists():
                try:
                    stat = emotion_file.stat()
                    if stat.st_mtime > last_mtime:
                        data = json.loads(emotion_file.read_text())
                        emotion = data.get("emotion", "neutral")
                        
                        # Применяем эмоцию к аватару
                        avatar.set_emotion(emotion)
                        
                        # Если речь - установим флаг
                        if emotion == "speaking":
                            avatar.set_speaking(True)
                        
                        last_mtime = stat.st_mtime
                except Exception as e:
                    print(f"Ошибка при чтении эмоции: {e}")
            
            time.sleep(0.2)
    
    # Запускаем монитор в отдельном потоке
    monitor_thread = threading.Thread(target=emotion_monitor, daemon=True)
    monitor_thread.start()

def main():
    print("\n" + "="*70)
    print("🎭 NEON AVATAR VOICE INTEGRATION")
    print("="*70)
    
    # Создаём аватар если его нет
    print("\n[1/3] Проверка аватара...")
    if not create_avatar_if_needed():
        print("⚠️  Не удалось создать аватар. Продолжу с виджетом.")
    
    # Создаём и запускаем виджет
    print("\n[2/3] Запуск видео-виджета...")
    print("      - Окно будет всегда сверху")
    print("      - Перетащите мышью для перемещения")
    print("      - Правая кнопка мыши для переключения эмоций")
    print("      - ESC или Q для выхода")
    
    avatar = NeonAvatarWidget(scale=1.0)
    
    # Интегрируем голос
    print("\n[3/3] Подключение голосовой интеграции...")
    setup_voice_integration(avatar)
    
    print("\n✅ ГОТОВО! Аватар ожидает команд голосовой модели...")
    print("="*70)
    
    # Запускаем widget
    try:
        avatar.run()
    except KeyboardInterrupt:
        print("\n\n👋 До встречи!")
        avatar.quit()
        sys.exit(0)

if __name__ == "__main__":
    main()
