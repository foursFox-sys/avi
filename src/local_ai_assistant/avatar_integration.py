"""
Avatar Integration for AssistantOrchestrator
Интеграция управления 3D аватаром в основной ассистент
"""

from typing import Dict, Any, Optional
from .avatar_manager import AvatarManager, AnimationManager
import json

class AvatarController:
    """Контроллер для управления аватаром через команды ассистента"""
    
    def __init__(self, orchestrator):
        """
        Args:
            orchestrator: AssistantOrchestrator instance
        """
        self.orchestrator = orchestrator
        self.avatar_manager = AvatarManager()
        self._register_commands()
    
    def _register_commands(self):
        """Регистрирует команды для управления аватаром"""
        commands = {
            "avatar create": self.create_avatar,
            "avatar build": self.create_avatar,
            "avatar info": self.get_avatar_info,
            "avatar list": self.list_avatars,
            "avatar load": self.load_avatar,
            "avatar animation": self.manage_animation,
            "avatar export": self.export_avatar,
            "avatar customize": self.customize_avatar,
        }
        self.commands = commands
    
    def handle_command(self, command: str, args: str = "") -> str:
        """
        Обрабатывает команду аватара
        
        Args:
            command: название команды (например, "avatar create")
            args: дополнительные аргументы
        
        Returns:
            ответ в текстовом формате
        """
        cmd_handler = self.commands.get(command)
        if not cmd_handler:
            return f"❌ Неизвестная команда: {command}\nДоступные: {', '.join(self.commands.keys())}"
        
        try:
            result = cmd_handler(args)
            return result
        except Exception as e:
            return f"⚠️  Ошибка: {str(e)}"
    
    def create_avatar(self, args: str = "") -> str:
        """Создаёт нового аватара"""
        print("\n🎬 Инициация создания аватара...")
        
        config = {}
        if args:
            # Парсим дополнительные параметры
            # Пример: "arm_length=1.2 emission=3.0"
            try:
                parts = args.split()
                for part in parts:
                    if "=" in part:
                        key, val = part.split("=")
                        config[key.strip()] = float(val)
            except Exception as e:
                return f"⚠️  Ошибка парсинга параметров: {e}"
        
        result = self.avatar_manager.create_neon_avatar(custom_config=config)
        
        if result["status"] == "success":
            avatar = result.get("avatar", {})
            message = f"""
✅ AVATAR СОЗДАН УСПЕШНО!

📊 Параметры:
  • Имя: {avatar.get('name')}
  • Модель: {avatar.get('model_path')}
  • Поликонт: {avatar.get('polycount'):,}
  • Риг: {avatar.get('rig_type')}
  • Материалы: {', '.join(avatar.get('materials', []))}
  
🎬 Доступные слоты анимации:
  {', '.join(avatar.get('animation_slots', []))}

Далее: :avatar animation idle <path_to_anim> (для добавления анимаций)
            """
            return message.strip()
        else:
            return f"❌ Ошибка создания: {result.get('message')}"
    
    def get_avatar_info(self, args: str = "") -> str:
        """Получает информацию о текущем аватаре"""
        info = self.avatar_manager.get_avatar_info()
        
        if not info:
            return "❌ Аватар не загружен. Сначала создай: :avatar create"
        
        avatar = info.get("avatar", {})
        animations = info.get("animations", {})
        
        message = f"""
📊 ИНФОРМАЦИЯ ОБ АВАТАРЕ

🧍 Основное:
  • Имя: {avatar.get('name')}
  • Путь: {avatar.get('model_path')}
  • Поликонт: {avatar.get('polycount'):,}
  • Тип рига: {avatar.get('rig_type')}

🎨 Материалы:
  {chr(10).join(f'  • {m}' for m in avatar.get('materials', []))}

🎬 Анимации:
  Доступные слоты: {len(animations.get('available_slots', {}))}
  Назначено: {len(animations.get('assigned', {}))}
  
  Слоты: {', '.join(animations.get('available_slots', {}).keys())}
        """
        return message.strip()
    
    def list_avatars(self, args: str = "") -> str:
        """Список всех созданных аватаров"""
        avatars = self.avatar_manager.list_all_avatars()
        
        if not avatars:
            return "📭 Аватаров ещё не создано. Создай первого: :avatar create"
        
        message = "📋 СОЗДАННЫЕ АВАТАРЫ:\n\n"
        for name, data in avatars.items():
            message += f"""  🧍 {name}
    Поликонт: {data.get('polycount'):,}
    Путь: {data.get('model_path')}
    
"""
        return message.strip()
    
    def load_avatar(self, args: str) -> str:
        """Загружает существующий аватар"""
        avatar_name = args.strip()
        
        if not avatar_name:
            avatars = self.avatar_manager.list_all_avatars()
            return f"Укажи имя аватара. Доступные: {', '.join(avatars.keys())}"
        
        if self.avatar_manager.load_avatar(avatar_name):
            return f"✅ Аватар '{avatar_name}' загружен"
        else:
            return f"❌ Аватар '{avatar_name}' не найден"
    
    def manage_animation(self, args: str) -> str:
        """Управляет анимациями аватара"""
        
        if not self.avatar_manager.animation_manager:
            return "❌ Сначала создай или загрузи аватар: :avatar create"
        
        anim_mgr = self.avatar_manager.animation_manager
        
        # Парсим: "idle <path>" или просто список
        parts = args.strip().split(" ", 1)
        slot = parts[0] if parts else ""
        anim_path = parts[1] if len(parts) > 1 else ""
        
        if not slot:
            # Показываем список
            available = anim_mgr.list_available_slots()
            assigned = anim_mgr.get_assigned_animations()
            
            message = "🎬 ANIMATION SLOTS:\n\n"
            for slot_name, description in available.items():
                status = "✅" if slot_name in assigned else "⬜"
                message += f"  {status} {slot_name}: {description}\n"
            
            message += "\nИспользование: :avatar animation <slot> <path_to_fbx>"
            return message
        
        if not anim_path:
            return f"Укажи путь к анимации: :avatar animation {slot} /path/to/anim.fbx"
        
        if anim_mgr.add_animation(slot, anim_path):
            return f"✅ Анимация добавлена: {slot}"
        else:
            return f"❌ Ошибка при добавлении анимации"
    
    def export_avatar(self, args: str) -> str:
        """Экспортирует аватар для игрового движка"""
        
        if not self.avatar_manager.current_avatar:
            return "❌ Аватар не загружен"
        
        engine = args.strip().lower() or "unity"
        
        from .avatar_manager import ExportPresets
        preset = ExportPresets.get_preset(engine)
        
        message = f"""
📤 ЭКСПОРТ ДЛЯ {engine.upper()}

Параметры:
"""
        for key, value in preset.get("options", {}).items():
            message += f"  • {key}: {value}\n"
        
        message += f"\nПримечание: ручной экспорт через Blender\n"
        message += f"Текущий аватар: {self.avatar_manager.current_avatar.model_path}"
        
        return message.strip()
    
    def customize_avatar(self, args: str) -> str:
        """Кастомизация характеристик аватара"""
        
        if not self.avatar_manager.current_avatar:
            return "❌ Аватар не загружен"
        
        # Пример: "arm_length=1.2 head_ratio=8"
        params = {}
        if args:
            try:
                for param in args.split():
                    if "=" in param:
                        key, val = param.split("=")
                        params[key.strip()] = float(val)
            except:
                return "⚠️  Неверный формат. Пример: arm_length=1.2 head_ratio=8"
        
        if not params:
            return """
🎨 КАСТОМИЗАЦИЯ АВАТАРА

Доступные параметры:
  • arm_length: множитель длины рук (1.0-1.3)
  • head_ratio: пропорция голова/тело (6.0-8.5)
  • shoulder_width: ширина плеч (0.3-0.5)
  
Пример: :avatar customize arm_length=1.2 head_ratio=7.8
            """
        
        message = f"""
✏️  ПАРАМЕТРЫ ДЛЯ ПЕРЕСОЗДАНИЯ:

{json.dumps(params, indent=2)}

Для применения: :avatar create {' '.join(f'{k}={v}' for k, v in params.items())}
        """
        return message.strip()

# ========== HELPER FUNCTIONS ==========
def integrate_avatar_to_orchestrator(orchestrator):
    """
    Добавляет управление аватаром в AssistantOrchestrator
    
    Использование в app.py:
        from .avatar_integration import integrate_avatar_to_orchestrator
        
        assistant = AssistantOrchestrator(settings)
        controller = integrate_avatar_to_orchestrator(assistant)
    """
    controller = AvatarController(orchestrator)
    orchestrator.avatar_controller = controller
    
    # Перехват команд в handle()
    original_handle = orchestrator.handle
    
    def handle_with_avatar(text: str) -> str:
        """handle() с поддержкой аватара"""
        if text.startswith(":avatar"):
            parts = text.split(" ", 2)
            command = f"{parts[0]} {parts[1]}" if len(parts) > 1 else ":avatar"
            args = parts[2] if len(parts) > 2 else ""
            return controller.handle_command(command, args)
        
        return original_handle(text)
    
    orchestrator.handle = handle_with_avatar
    return controller

if __name__ == "__main__":
    # Test
    controller = AvatarController(None)
    print(controller.create_avatar())
