"""
Neon Avatar Desktop Widget
Отображает неон-аватар в desktop режиме с поддержкой эмоций и голоса
"""

import tkinter as tk
from pathlib import Path
import json
import math
import time
from typing import Optional
from PIL import Image, ImageDraw, ImageTk
import threading

class NeonAvatarWidget:
    """Неон-аватар для desktop-режима (без фона, всегда сверху)"""
    
    def __init__(self, width: int = 360, height: int = 430, scale: float = 1.0):
        self.width = int(width * scale)
        self.height = int(height * scale)
        self.scale = scale
        
        # Создаём окно
        self.root = tk.Tk()
        self.root.title("🧍 Neon Avatar")
        self.root.geometry(f"{self.width}x{self.height}+80+80")
        self.root.overrideredirect(True)  # Без декораций
        self.root.attributes("-topmost", True)  # Всегда сверху
        self.root.attributes("-alpha", 0.96)  # Слегка прозрачное
        self.root.configure(bg="#000000")  # Чёрный фон
        
        # Canvas для отображения
        self.canvas = tk.Canvas(
            self.root,
            width=self.width,
            height=self.height,
            bg="#000000",
            highlightthickness=0,
            bd=0
        )
        self.canvas.pack(fill="both", expand=True)
        
        # Состояние
        self.emotion = "neutral"
        self.is_speaking = False
        self.animation_frame = 0
        self._tick = 0.0
        
        # Drag-drop
        self._drag_x = 0
        self._drag_y = 0
        
        # Привязываем события
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.root.bind("<Escape>", lambda _: self.quit())
        self.root.bind("q", lambda _: self.quit())
        self.root.bind("<Button-3>", self._next_emotion)
        
        # Запускаем цикл отрисовки
        self._animation_running = True
        self._render_loop()
        self._emotion_poll_loop()
    
    def _on_press(self, event: tk.Event):
        """Начало drag"""
        self._drag_x = event.x
        self._drag_y = event.y
    
    def _on_drag(self, event: tk.Event):
        """Перетаскивание окна"""
        x = self.root.winfo_pointerx() - self._drag_x
        y = self.root.winfo_pointery() - self._drag_y
        self.root.geometry(f"+{x}+{y}")
    
    def _next_emotion(self, _: tk.Event):
        """Переключение эмоций (правая кнопка мыши)"""
        emotions = ["neutral", "happy", "thinking", "excited", "concerned", "listening", "speaking"]
        idx = emotions.index(self.emotion) if self.emotion in emotions else 0
        self.emotion = emotions[(idx + 1) % len(emotions)]
    
    def _emotion_poll_loop(self):
        """Проверяет файл эмоций в /tmp/avi_emotion.json"""
        emotion_file = Path("/tmp/avi_emotion.json")
        if emotion_file.exists():
            try:
                data = json.loads(emotion_file.read_text())
                emotion = data.get("emotion", "neutral")
                
                # Маппируем эмоции из существующей системы
                emotion_map = {
                    "speaking": "speaking",
                    "listening": "listening",
                    "thinking": "thinking",
                    "happy": "happy",
                    "excited": "excited",
                    "concerned": "concerned",
                    "neutral": "neutral",
                }
                
                if emotion in emotion_map:
                    self.emotion = emotion_map[emotion]
                    
                    # Специальный флаг для говорения
                    if emotion in ["speaking"]:
                        self.is_speaking = True
                    else:
                        self.is_speaking = False
            except Exception:
                pass
        
        self.root.after(500, self._emotion_poll_loop)
    
    def _draw_neon_avatar(self):
        """Рисует неон-аватар"""
        # Создаём изображение
        img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Цвета неона
        neon_cyan = (0, 255, 255)
        neon_glow = (0, 200, 255)
        neon_pink = (255, 0, 150)
        
        # Центр
        cx = self.width / 2
        cy = self.height / 2
        
        # Анимация
        t = self._tick
        wave = math.sin(t * 2.6)
        bob = math.sin(t * 1.7)
        
        # Body bob (подпрыгивание)
        body_bob = 0
        if self.emotion == "excited":
            body_bob = bob * 8
        elif self.emotion == "happy":
            body_bob = bob * 4
        elif self.emotion == "speaking":
            body_bob = bob * 6
        else:
            body_bob = bob * 2
        
        # Голова
        head_y = cy - 150 + body_bob
        head_radius = 40
        self._draw_circle_glow(draw, (cx, head_y), head_radius, neon_cyan)
        
        # Глаза
        eye_left = (cx - 15, head_y - 10)
        eye_right = (cx + 15, head_y - 10)
        
        eye_open = 0.9
        if self.emotion == "thinking":
            eye_open = 0.6
        elif self.emotion == "speaking":
            eye_open = 1.0
        
        draw.ellipse([
            (eye_left[0] - 5, eye_left[1] - 4*eye_open),
            (eye_left[0] + 5, eye_left[1] + 4*eye_open)
        ], outline=neon_cyan, width=2)
        
        draw.ellipse([
            (eye_right[0] - 5, eye_right[1] - 4*eye_open),
            (eye_right[0] + 5, eye_right[1] + 4*eye_open)
        ], outline=neon_cyan, width=2)
        
        # Рот (эмоции)
        mouth_y = head_y + 15
        
        if self.emotion == "happy":
            draw.arc([(cx - 12, mouth_y - 2), (cx + 12, mouth_y + 8)],
                    0, 180, fill=neon_cyan, width=3)
        elif self.emotion == "speaking":
            mouth_open = 5 + 3 * abs(math.sin(t * 12))
            draw.ellipse([(cx - 4, mouth_y - mouth_open),
                         (cx + 4, mouth_y + mouth_open)],
                        outline=neon_cyan, width=2)
        elif self.emotion == "thinking":
            draw.line([(cx - 8, mouth_y), (cx + 8, mouth_y)],
                     fill=neon_cyan, width=2)
        elif self.emotion == "concerned":
            draw.arc([(cx - 12, mouth_y + 8), (cx + 12, mouth_y - 2)],
                    180, 360, fill=neon_cyan, width=3)
        
        # Туловище (узкое сверху)
        body_top_y = head_y + 40
        body_bottom_y = cy + 60
        
        # Женские формы
        points = [
            (cx - 20, body_top_y),          # левое плечо
            (cx - 30, body_bottom_y - 20),  # талия узкая
            (cx - 35, body_bottom_y),       # широкие бёдра
            (cx + 35, body_bottom_y),
            (cx + 30, body_bottom_y - 20),
            (cx + 20, body_top_y),
        ]
        
        draw.polygon(points, outline=neon_cyan, width=2)
        
        # Неон-линии на теле
        glow_color = neon_glow if self.is_speaking else None
        
        # Линии рёбер
        draw.line([(cx - 5, body_top_y), (cx - 10, body_bottom_y - 10)],
                 fill=neon_cyan, width=1)
        draw.line([(cx + 5, body_top_y), (cx + 10, body_bottom_y - 10)],
                 fill=neon_cyan, width=1)
        
        # Ноги (длинные, как на фото)
        leg_width = 6
        leg_left_x = cx - 12
        leg_right_x = cx + 12
        leg_top_y = body_bottom_y
        leg_bottom_y = cy + 140
        
        draw.line([(leg_left_x, leg_top_y), (leg_left_x - 5, leg_bottom_y)],
                 fill=neon_cyan, width=leg_width)
        draw.line([(leg_right_x, leg_top_y), (leg_right_x + 5, leg_bottom_y)],
                 fill=neon_cyan, width=leg_width)
        
        # Руки (удлинённые)
        arm_wave_val = wave * 0.5
        
        if self.emotion == "excited":
            arm_wave_val = wave * 1.2
        elif self.emotion == "happy":
            arm_wave_val = wave * 0.7
        elif self.emotion == "speaking":
            arm_wave_val = wave * 0.35
        
        arm_left_x = cx - 35 + arm_wave_val * 20
        arm_right_x = cx + 35 - arm_wave_val * 20
        arm_y = cy - 60
        
        draw.line([(cx - 20, body_top_y), (arm_left_x, arm_y)],
                 fill=neon_cyan, width=4)
        draw.line([(cx + 20, body_top_y), (arm_right_x, arm_y)],
                 fill=neon_cyan, width=4)
        
        # Аура вокруг (свечение)
        if self.is_speaking or self.emotion == "excited":
            aura_size = 150 + 10 * math.sin(t * 2)
            aura_alpha = int(50 * (1 + math.sin(t * 2.5)))
            
            for i in range(5, 0, -1):
                alpha = int(aura_alpha / (i + 1))
                self._draw_circle_outline(draw, (cx, cy), aura_size + i * 2,
                                        neon_glow, width=1)
        
        # Волновый эффект (неон линии по телу)
        if self.is_speaking:
            for wave_i in range(3):
                wave_offset = (t + wave_i * 0.3) * math.pi * 2
                wave_x = 20 * math.sin(wave_offset)
                
                # Вертикальная волна
                for y in range(int(body_top_y), int(body_bottom_y), 10):
                    x = cx + wave_x
                    draw.point((x, y), fill=neon_glow)
        
        # Переводим PIL изображение в PhotoImage
        return ImageTk.PhotoImage(img)
    
    def _draw_circle_glow(self, draw, center, radius, color, glow_layers=3):
        """Рисует круг с эффектом свечения"""
        x, y = center
        
        # Слои свечения
        for i in range(glow_layers, 0, -1):
            r = radius + i * 3
            draw.ellipse([(x - r, y - r), (x + r, y + r)],
                        outline=color, width=1)
        
        # Основной круг
        draw.ellipse([(x - radius, y - radius), (x + radius, y + radius)],
                    outline=color, width=3)
    
    def _draw_circle_outline(self, draw, center, radius, color, width=1):
        """Рисует контур круга"""
        x, y = center
        draw.ellipse([(x - radius, y - radius), (x + radius, y + radius)],
                    outline=color, width=width)
    
    def _render_loop(self):
        """Главный цикл отрисовки"""
        if not self._animation_running:
            return
        
        try:
            # Рисуем аватара
            photo = self._draw_neon_avatar()
            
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
            
            # Обновляем tick
            self._tick += 0.016  # ~60 FPS
            
            self.root.after(16, self._render_loop)  # 60 FPS
        except Exception as e:
            print(f"Ошибка при отрисовке: {e}")
    
    def set_speaking(self, is_speaking: bool):
        """Устанавливает режим говорения"""
        self.is_speaking = is_speaking
        if is_speaking:
            self.emotion = "speaking"
    
    def set_emotion(self, emotion: str):
        """Устанавливает эмоцию"""
        emotions = ["neutral", "happy", "thinking", "excited", "concerned", "listening", "speaking"]
        if emotion in emotions:
            self.emotion = emotion
    
    def quit(self):
        """Закрытие окна"""
        self._animation_running = False
        self.root.destroy()
    
    def run(self):
        """Запуск окна"""
        self.root.mainloop()


def main():
    """Test"""
    widget = NeonAvatarWidget(scale=1.0)
    widget.run()


if __name__ == "__main__":
    main()
