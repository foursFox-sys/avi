#!/usr/bin/env python3
"""
Упрощённый аватар виджет - без системных проверок
"""
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
import math

class SimpleAvatarWidget:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🧍 Neon Avatar")
        self.root.geometry("360x430+100+100")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#000000")
        
        self.canvas = tk.Canvas(self.root, width=360, height=430,
                               bg="#000000", highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.emotion = "happy"
        self.tick = 0.0
        self.running = True
        
        # Привязываем события
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.root.bind("<Escape>", lambda _: self.quit())
        self.root.bind("q", lambda _: self.quit())
        
        self._drag_x = 0
        self._drag_y = 0
        
    def _on_press(self, event):
        self._drag_x = event.x
        self._drag_y = event.y
    
    def _on_drag(self, event):
        x = self.root.winfo_pointerx() - self._drag_x
        y = self.root.winfo_pointery() - self._drag_y
        self.root.geometry(f"+{x}+{y}")
    
    def _draw_avatar(self):
        img = Image.new('RGBA', (360, 430), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        cyan = (0, 255, 255)
        glow = (0, 200, 255)
        
        cx, cy = 180, 215
        t = self.tick
        bob = math.sin(t * 1.7) * 4
        wave = math.sin(t * 2.6)
        
        # Голова
        head_y = cy - 150 + bob
        draw.ellipse([(cx-40, head_y-40), (cx+40, head_y+40)], outline=cyan, width=3)
        
        # Глаза
        draw.ellipse([(cx-20, head_y-14), (cx-10, head_y-6)], outline=cyan, width=2)
        draw.ellipse([(cx+10, head_y-14), (cx+20, head_y-6)], outline=cyan, width=2)
        
        # Рот - Улыбка
        if self.emotion == "happy":
            draw.arc([(cx-12, head_y+3), (cx+12, head_y+13)], 0, 180, fill=cyan, width=3)
        else:
            draw.line([(cx-8, head_y+10), (cx+8, head_y+10)], fill=cyan, width=2)
        
        # Туловище
        body_top = head_y + 40
        body_bot = cy + 60
        points = [
            (cx-20, body_top), (cx-30, body_bot-20), (cx-35, body_bot),
            (cx+35, body_bot), (cx+30, body_bot-20), (cx+20, body_top)
        ]
        draw.polygon(points, outline=cyan, width=2)
        
        # Ноги
        draw.line([(cx-12, body_bot), (cx-12-5, cy+140)], fill=cyan, width=6)
        draw.line([(cx+12, body_bot), (cx+12+5, cy+140)], fill=cyan, width=6)
        
        # Руки с волной
        arm_wave = wave * 20
        draw.line([(cx-20, body_top), (cx-35 + arm_wave, cy-60)], fill=cyan, width=4)
        draw.line([(cx+20, body_top), (cx+35 - arm_wave, cy-60)], fill=cyan, width=4)
        
        # Аура (свечение)
        for i in range(200, 140, -30):
            draw.ellipse([(cx-i, cy-i), (cx+i, cy+i)], outline=glow, width=1)
        
        return ImageTk.PhotoImage(img)
    
    def _render(self):
        if not self.running:
            return
        
        try:
            photo = self._draw_avatar()
            self.canvas.delete("all")
            self.canvas.create_image(180, 215, image=photo)
            self.canvas.image = photo
            
            self.tick += 0.016
            self.root.after(16, self._render)
        except Exception as e:
            print(f"Ошибка при отрисовке: {e}")
    
    def quit(self):
        self.running = False
        try:
            self.root.destroy()
        except:
            pass
    
    def run(self):
        print("✨ Аватар запущен!")
        print("  • Левая кнопка мыши: перемещение")
        print("  • ESC или Q: выход")
        self._render()
        self.root.mainloop()

if __name__ == "__main__":
    widget = SimpleAvatarWidget()
    widget.run()
