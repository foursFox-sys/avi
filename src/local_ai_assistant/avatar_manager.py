"""
Avatar Manager
Управление 3D аватаром: загрузка, анимация, материалы
"""

import json
import os
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Dict, Any
import subprocess

# ========== CONFIG ==========
AVATAR_CONFIG = {
    "models_dir": Path(__file__).parent.parent.parent / "models",
    "blender_script": Path(__file__).parent.parent.parent / "blender_avatar_builder.py",
    "default_model": "neon_avatar.fbx",
    "format": "fbx",
    "polycount_range": (8000, 25000),
    "supported_formats": ["fbx", "glb", "gltf"],
    "animation_sources": {
        "mixamo": "https://www.mixamo.com",
        "local": "models/animations/",
    }
}

# ========== DATA CLASSES ==========
@dataclass
class AvatarMetadata:
    """Метаданные аватара"""
    name: str
    model_path: str
    polycount: int
    rig_type: str  # humanoid, biped, etc
    materials: list
    animation_slots: list
    export_timestamp: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "model_path": self.model_path,
            "polycount": self.polycount,
            "rig_type": self.rig_type,
            "materials": self.materials,
            "animation_slots": self.animation_slots,
            "export_timestamp": self.export_timestamp,
        }

@dataclass
class MaterialConfig:
    """Конфиг материала"""
    name: str
    type: str  # neon, pbr, custom
    emission_strength: float = 2.5
    wave_scale: float = 200.0
    base_color: tuple = (0.0, 0.8, 1.0)  # Cyan
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": self.type,
            "emission_strength": self.emission_strength,
            "wave_scale": self.wave_scale,
            "base_color": self.base_color,
        }

# ========== AVATAR BUILDER ==========
class AvatarBuilder:
    """Управляет созданием и экспортом аватара"""
    
    def __init__(self, blender_path: str = "blender"):
        self.blender_path = blender_path
        self.models_dir = AVATAR_CONFIG["models_dir"]
        self.script_path = AVATAR_CONFIG["blender_script"]
        self.models_dir.mkdir(parents=True, exist_ok=True)
    
    def build_avatar(self, name: str = "neon_avatar", use_script: bool = True) -> Dict[str, Any]:
        """Создаёт аватар через Blender"""
        print(f"\n🎬 Создание аватара: {name}")
        
        if not use_script:
            print("⚠️  Запусти скрипт вручную в Blender:")
            print(f"   blender --python {self.script_path}")
            return {"status": "waiting", "message": "Ожидание экспорта из Blender"}
        
        try:
            # Запуск Blender headless
            cmd = [
                self.blender_path,
                "--background",
                "--python", str(self.script_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            
            if result.returncode == 0:
                model_path = self.models_dir / f"{name}.fbx"
                if model_path.exists():
                    print(f"✅ Аватар успешно создан: {model_path}")
                    return {
                        "status": "success",
                        "model_path": str(model_path),
                        "model_name": name,
                        "format": "fbx",
                    }
            
            print(f"❌ Ошибка Blender:\n{result.stderr}")
            return {"status": "error", "message": result.stderr}
        
        except FileNotFoundError:
            print("⚠️  Blender не найден. Запусти вручную или добавь в PATH")
            return {"status": "error", "message": "Blender not found in PATH"}
        except subprocess.TimeoutExpired:
            return {"status": "error", "message": "Build timeout (600s)"}
    
    def validate_model(self, model_path: str) -> Dict[str, Any]:
        """Проверяет модель на соответствие спецификации"""
        path = Path(model_path)
        
        if not path.exists():
            return {"valid": False, "errors": [f"File not found: {model_path}"]}
        
        checks = {
            "file_exists": path.exists(),
            "format_correct": path.suffix.lower() == ".fbx",
            "size_reasonable": path.stat().st_size > 100000,  # > 100KB
        }
        
        errors = []
        for check_name, passed in checks.items():
            if not passed:
                errors.append(f"Check failed: {check_name}")
        
        return {
            "valid": all(checks.values()),
            "checks": checks,
            "errors": errors,
            "model_info": {
                "size_mb": path.stat().st_size / 1024 / 1024,
                "path": str(path),
            }
        }

# ========== ANIMATION MANAGER ==========
class AnimationManager:
    """Управляет анимациями для аватара"""
    
    ANIMATION_SLOTS = {
        "idle": "neutral stance",
        "walk": "forward movement",
        "run": "sprint",
        "turn_left": "rotation",
        "turn_right": "rotation",
        "jump": "vertical movement",
        "wave": "gesture",
        "point": "gesture",
    }
    
    def __init__(self, avatar_metadata: AvatarMetadata):
        self.avatar = avatar_metadata
        self.animations: Dict[str, str] = {}
    
    def get_animation_sources(self) -> Dict[str, str]:
        """Возвращает источники анимаций"""
        return AVATAR_CONFIG["animation_sources"]
    
    def add_animation(self, slot: str, animation_path: str) -> bool:
        """Добавляет анимацию в слот"""
        if slot not in self.ANIMATION_SLOTS:
            print(f"❌ Unknown animation slot: {slot}")
            return False
        
        if not Path(animation_path).exists():
            print(f"❌ Animation file not found: {animation_path}")
            return False
        
        self.animations[slot] = animation_path
        print(f"✅ Анимация добавлена: {slot}")
        return True
    
    def list_available_slots(self) -> Dict[str, str]:
        """Возвращает доступные слоты"""
        return self.ANIMATION_SLOTS.copy()
    
    def get_assigned_animations(self) -> Dict[str, str]:
        """Возвращает назначенные анимации"""
        return self.animations.copy()

# ========== INTEGRATION WITH APP ==========
class AvatarManager:
    """Главный менеджер для управления аватаром в приложении"""
    
    def __init__(self, app_config: Optional[Dict[str, Any]] = None):
        self.config = app_config or {}
        self.builder = AvatarBuilder()
        self.current_avatar: Optional[AvatarMetadata] = None
        self.animation_manager: Optional[AnimationManager] = None
        self.avatars_db = self._load_avatars_database()
    
    def _load_avatars_database(self) -> Dict[str, Dict[str, Any]]:
        """Загружает БД созданных аватаров"""
        db_path = AVATAR_CONFIG["models_dir"] / "avatars.json"
        if db_path.exists():
            with open(db_path, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_avatars_database(self):
        """Сохраняет БД"""
        db_path = AVATAR_CONFIG["models_dir"] / "avatars.json"
        with open(db_path, 'w') as f:
            json.dump(self.avatars_db, f, indent=2)
    
    def create_neon_avatar(self, custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Создаёт неон аватар с опциональной кастомизацией"""
        print("\n" + "="*60)
        print("🎨 СОЗДАНИЕ NEON AVATAR")
        print("="*60)
        
        # Build
        result = self.builder.build_avatar(name="neon_avatar")
        if result["status"] != "success":
            return result
        
        # Validate
        validation = self.builder.validate_model(result["model_path"])
        if not validation["valid"]:
            return {"status": "error", "errors": validation["errors"]}
        
        # Create metadata
        avatar = AvatarMetadata(
            name="Neon Avatar",
            model_path=result["model_path"],
            polycount=12000,
            rig_type="humanoid",
            materials=["Neon_Master"],
            animation_slots=list(AnimationManager.ANIMATION_SLOTS.keys()),
            export_timestamp="",
        )
        
        self.current_avatar = avatar
        self.animation_manager = AnimationManager(avatar)
        
        # Save to DB
        self.avatars_db[avatar.name] = avatar.to_dict()
        self._save_avatars_database()
        
        print("\n✅ Avatar готов к использованию!")
        return {
            "status": "success",
            "avatar": avatar.to_dict(),
            "animation_slots": list(AnimationManager.ANIMATION_SLOTS.keys()),
        }
    
    def get_avatar_info(self) -> Optional[Dict[str, Any]]:
        """Возвращает информацию о текущем аватаре"""
        if not self.current_avatar:
            return None
        
        anim_info = {}
        if self.animation_manager:
            anim_info = {
                "assigned": self.animation_manager.get_assigned_animations(),
                "available_slots": self.animation_manager.list_available_slots(),
            }
        
        return {
            "avatar": self.current_avatar.to_dict(),
            "animations": anim_info,
        }
    
    def list_all_avatars(self) -> Dict[str, Dict[str, Any]]:
        """Список всех созданных аватаров"""
        return self.avatars_db.copy()
    
    def load_avatar(self, avatar_name: str) -> bool:
        """Загружает существующий аватар"""
        if avatar_name not in self.avatars_db:
            print(f"❌ Avatar not found: {avatar_name}")
            return False
        
        avatar_data = self.avatars_db[avatar_name]
        self.current_avatar = AvatarMetadata(**avatar_data)
        self.animation_manager = AnimationManager(self.current_avatar)
        
        print(f"✅ Загружен аватар: {avatar_name}")
        return True

# ========== EXPORT PRESETS ==========
class ExportPresets:
    """Пресеты экспорта для разных движков"""
    
    UNITY = {
        "format": "fbx",
        "options": {
            "apply_scale": True,
            "deform_bones_only": True,
            "bake_animation": False,
            "axis_forward": "-Y",
            "axis_up": "Z",
        },
        "import_settings": {
            "rig": "Humanoid",
            "avatar": "Auto",
        }
    }
    
    UNREAL = {
        "format": "fbx",
        "options": {
            "apply_scale": True,
            "deform_bones_only": True,
            "global_scale": 1.0,
            "axis_forward": "-Y",
            "axis_up": "Z",
        },
        "import_settings": {
            "skeleton": "Humanoid",
            "use_t0_as_ref": True,
        }
    }
    
    GODOT = {
        "format": "glb",
        "options": {
            "export_morph": True,
            "export_skins": True,
        }
    }
    
    @staticmethod
    def get_preset(engine: str) -> Dict[str, Any]:
        """Получает пресет для движка"""
        presets = {
            "unity": ExportPresets.UNITY,
            "unreal": ExportPresets.UNREAL,
            "godot": ExportPresets.GODOT,
        }
        return presets.get(engine.lower(), ExportPresets.UNITY)

# ========== UTILS ==========
def print_avatar_report(avatar_info: Dict[str, Any]):
    """Красивый вывод информации об аватаре"""
    avatar = avatar_info.get("avatar", {})
    
    print("\n" + "="*60)
    print(f"📊 {avatar.get('name', 'Unknown')} - REPORT")
    print("="*60)
    print(f"Model: {avatar.get('model_path')}")
    print(f"Polycount: {avatar.get('polycount'):,}")
    print(f"Rig Type: {avatar.get('rig_type')}")
    print(f"Materials: {', '.join(avatar.get('materials', []))}")
    print(f"Animation Slots: {len(avatar.get('animation_slots', []))}")
    print("="*60 + "\n")

if __name__ == "__main__":
    # Test
    manager = AvatarManager()
    result = manager.create_neon_avatar()
    
    if result["status"] == "success":
        info = manager.get_avatar_info()
        print_avatar_report(info)
    else:
        print(f"Error: {result.get('message')}")
