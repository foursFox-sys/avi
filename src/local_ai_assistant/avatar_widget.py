"""
Avatar Widget Renderer
Отображение 3D аватара в виджете без фона
"""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageDraw, ImageTk
from pathlib import Path
import json
from typing import Optional, Dict, Any
import threading
import time

class AvatarWidgetRenderer:
    """Отображает аватар в виджете с поддержкой прозрачного фона"""
    
    def __init__(self, master: tk.Widget, width: int = 400, height: int = 500):
        """
        Args:
            master: Parent widget
            width: Ширина окна аватара
            height: Высота окна аватара
        """
        self.master = master
        self.width = width
        self.height = height
        
        # Создаём frame для аватара
        self.frame = tk.Frame(
            master,
            width=width,
            height=height,
            bg='#000000',  # чёрный фон (потом будет прозрачный)
            relief=tk.FLAT,
            bd=0
        )
        self.frame.pack_propagate(False)
        
        # Canvas для отображения аватара
        self.canvas = tk.Canvas(
            self.frame,
            width=width,
            height=height,
            bg='#000000',
            highlightthickness=0,
            relief=tk.FLAT,
            bd=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Текущее состояние
        self.is_speaking = False
        self.emotion = "neutral"  # neutral, happy, surprised, sad, angry
        self.glow_intensity = 0.5
        self.animation_frame = 0
        
        # Загружаем метаданные аватара
        self.avatar_metadata = self._load_avatar_metadata()
        
        # Анимационный цикл
        self.animation_running = True
        self.animation_thread = threading.Thread(target=self._animation_loop, daemon=True)
        self.animation_thread.start()
    
    def _load_avatar_metadata(self) -> Dict[str, Any]:
        """Загружает метаданные аватара"""
        db_path = Path(__file__).parent.parent.parent / "models" / "avatars.json"
        
        if db_path.exists():
            with open(db_path, 'r') as f:
                data = json.load(f)
                if data:
                    return list(data.values())[0]  # Первый аватар
        
        return {"model_path": "", "name": "Neon Avatar"}
    
    def _draw_avatar_placeholder(self, emotion: str = "neutral") -> Image.Image:
        """Рисует placeholder/silhouette аватара (пока нет поддержки 3D)"""
        
        # Создаём изображение с прозрачностью
        img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Цвета неона
        neon_cyan = (0, 255, 255)  # Cyan
        neon_glow = (100, 200, 255)
        
        # Параметры для рисования
        center_x = self.width / 2
        center_y = self.height / 2
        
        # Гладкость (волны)
        wave_offset = int(10 * (self.glow_intensity + 0.3))
        
        # Рисуем женский силуэт (как на фото)
        # Голова
        head_radius = 35
        self._draw_circle_with_glow(
            draw, 
            (center_x, center_y - 130 + wave_offset),
            head_radius,
            neon_cyan,
            neon_glow if self.is_speaking else None
        )
        
        # Туловище (узкое сверху, шире внизу)
        torso_top_width = 30
        torso_bottom_width = 50
        torso_height = 120
        
        # Линии рёбер с неон-эффектом
        points = [
            (center_x - torso_top_width, center_y - 100),
            (center_x - torso_bottom_width, center_y),
            (center_x + torso_bottom_width, center_y),
            (center_x + torso_top_width, center_y - 100),
        ]
        self._draw_polygon_with_glow(draw, points, neon_cyan, neon_glow if self.is_speaking else None)
        
        # Ноги (длинные, как на фото)
        leg_left = (center_x - 20, center_y)
        leg_right = (center_x + 20, center_y)
        leg_bottom_left = (center_x - 15, center_y + 150)
        leg_bottom_right = (center_x + 15, center_y + 150)
        
        draw.line([leg_left, leg_bottom_left], fill=neon_cyan, width=8)
        draw.line([leg_right, leg_bottom_right], fill=neon_cyan, width=8)
        
        # Руки (удлинённые)
        arm_left_end = (center_x - 80, center_y - 60)
        arm_right_end = (center_x + 80, center_y - 60)
        
        draw.line([(center_x - torso_top_width, center_y - 80), arm_left_end], 
                 fill=neon_cyan, width=6)
        draw.line([(center_x + torso_top_width, center_y - 80), arm_right_end], 
                 fill=neon_cyan, width=6)
        
        # Добавляем волновый эффект (неон)
        if self.is_speaking:
            self._add_wave_effect(img, neon_cyan)
        
        # Лицо (эмоции)
        if self.emotion != "neutral":
            self._draw_face_emotion(draw, (center_x, center_y - 130), emotion)
        
        return img
    
    def _draw_circle_with_glow(self, draw, center, radius, color, glow_color=None):
        """Рисует круг с эффектом свечения"""
        x, y = center
        
        # Sweat lines (свечение)
        if glow_color:
            for i in range(5, 0, -1):
                glow_r = radius + i * 3
                alpha = int(100 / (i + 1))
                draw.ellipse(
                    [(x - glow_r, y - glow_r), (x + glow_r, y + glow_r)],
                    outline=glow_color,
                    width=1
                )
        
        # Основной круг
        draw.ellipse(
            [(x - radius, y - radius), (x + radius, y + radius)],
            outline=color,
            width=3
        )
    
    def _draw_polygon_with_glow(self, draw, points, color, glow_color=None):
        """Рисует многоугольник с свечением"""
        if glow_color:
            # Внешнее свечение
            for _ in range(3):
                draw.polygon(points, outline=glow_color, width=1)
        
        draw.polygon(points, outline=color, fill=None, width=2)
    
    def _add_wave_effect(self, img: Image.Image, color):
        """Добавляет волновый эффект к изображению"""
        # Это месте ы можем добавить волновую текстуру
        # Пока это placeholder
        pass
    
    def _draw_face_emotion(self, draw, center, emotion):
        """Рисует выражение лица в зависимости от эмоции"""
        x, y = center
        eye_color = (0, 255, 255)
        
        # Глаза
        eye_radius = 4
        left_eye = (x - 10, y - 8)
        right_eye = (x + 10, y - 8)
        
        draw.ellipse(
            [(left_eye[0] - eye_radius, left_eye[1] - eye_radius),
             (left_eye[0] + eye_radius, left_eye[1] + eye_radius)],
            fill=eye_color
        )
        draw.ellipse(
            [(right_eye[0] - eye_radius, right_eye[1] - eye_radius),
             (right_eye[0] + eye_radius, right_eye[1] + eye_radius)],
            fill=eye_color
        )
        
        # Рот (эмоции)
        mouth_y = y + 12
        
        if emotion == "happy":
            draw.arc([(x - 8, mouth_y - 2), (x + 8, mouth_y + 8)],
                    0, 180, fill=eye_color, width=2)
        elif emotion == "sad":
            draw.arc([(x - 8, mouth_y + 8), (x + 8, mouth_y - 2)],
                    180, 360, fill=eye_color, width=2)
        elif emotion == "surprised":
            draw.ellipse([(x - 3, mouth_y - 3), (x + 3, mouth_y + 5)],
                        outline=eye_color, width=2)
        elif emotion == "angry":
            draw.line([(x - 8, mouth_y - 2), (x + 8, mouth_y + 2)],
                     fill=eye_color, width=2)
            draw.line([(x - 8, mouth_y + 2), (x + 8, mouth_y - 2)],
                     fill=eye_color, width=2)
    
    def _animation_loop(self):
        """Главный цикл анимации"""
        while self.animation_running:
            # Обновляем интенсивность свечения
            if self.is_speaking:
                # Пульсирующий эффект во время речи
                self.glow_intensity = 0.5 + 0.3 * (0.5 + 0.5 * abs(
                    (self.animation_frame % 20) / 10 - 1
                ))
            else:
                self.glow_intensity = 0.5
            
            self.animation_frame += 1
            
            # Перерисовываем аватар
            self._update_display()
            
            time.sleep(0.05)  # 20 FPS
    
    def _update_display(self):
        """Обновляет отображение аватара"""
        try:
            # Рисуем аватар
            avatar_img = self._draw_avatar_placeholder(self.emotion)
            
            # Конвертируем в PhotoImage
            photo = ImageTk.PhotoImage(avatar_img)
            
            # Показываем на canvas
            self.canvas.delete("all")
            self.canvas.create_image(
                self.width / 2,
                self.height / 2,
                image=photo,
                tags="avatar"
            )
            
            # Сохраняем ссылку на фото
            self.canvas.image = photo
            
            self.canvas.update_idletasks()
        except Exception as e:
            print(f"Ошибка при отображении аватара: {e}")
    
    def set_speaking(self, is_speaking: bool):
        """Устанавливает speak mode (пульсирующий эффект)"""
        self.is_speaking = is_speaking
    
    def set_emotion(self, emotion: str):
        """Устанавливает эмоцию (neutral, happy, surprised, sad, angry)"""
        if emotion in ["neutral", "happy", "surprised", "sad", "angry"]:
            self.emotion = emotion
    
    def stop(self):
        """Останавливает анимацию"""
        self.animation_running = False
    
    def get_frame(self) -> tk.Frame:
        """Возвращает frame для встраивания в другие виджеты"""
        return self.frame


class AvatarPanel(tk.Frame):
    """Panel для отображения аватара с информацией"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        # Заголовок
        header = tk.Label(
            self,
            text="🎭 Neon Avatar",
            font=("Arial", 14, "bold"),
            bg=self['bg'],
            fg="#00FFFF"
        )
        header.pack(pady=10)
        
        # Renderer аватара
        self.renderer = AvatarWidgetRenderer(self, width=300, height=400)
        self.renderer.get_frame().pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_label = tk.Label(
            self,
            text="Ready",
            font=("Arial", 10),
            bg=self['bg'],
            fg="#00FFFF"
        )
        self.status_label.pack(pady=5)
    
    def on_speech_start(self):
        """Вызывается когда начинается речь"""
        self.renderer.set_speaking(True)
        self.status_label.config(text="🎤 Speaking...")
    
    def on_speech_end(self):
        """Вызывается когда речь заканчивается"""
        self.renderer.set_speaking(False)
        self.status_label.config(text="Listening...")
    
    def set_emotion(self, emotion: str):
        """Устанавливает эмоцию"""
        self.renderer.set_emotion(emotion)
        self.status_label.config(text=f"Emotion: {emotion}")
    
    def cleanup(self):
        """Очистка ресурсов"""
        self.renderer.stop()


if __name__ == "__main__":
    # Тест виджета
    root = tk.Tk()
    root.title("Avatar Widget Test")
    root.geometry("400x600")
    root.config(bg="#1a1a1a")
    
    panel = AvatarPanel(root, bg="#1a1a1a")
    panel.pack(fill=tk.BOTH, expand=True)
    
    # Симуляция событий
    def demo_animation():
        emotions = ["neutral", "happy", "surprised", "sad"]
        idx = [0]
        
        def next_emotion():
            emotion = emotions[idx[0] % len(emotions)]
            panel.set_emotion(emotion)
            
            if idx[0] % 2 == 0:
                panel.on_speech_start()
            else:
                panel.on_speech_end()
            
            idx[0] += 1
            root.after(2000, next_emotion)
        
        next_emotion()
    
    demo_animation()
    
    try:
        root.mainloop()
    finally:
        panel.cleanup()
