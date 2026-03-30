#!/usr/bin/env python3
"""
Simplest avatar test - без зависимостей
"""

import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
import math
import time

# Создаём окно
root = tk.Tk()
root.title("🧍 Simple Avatar")
root.geometry("360x430+80+80")
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-alpha", 0.96)
root.configure(bg="#000000")

canvas = tk.Canvas(root, width=360, height=430, bg="#000000", highlightthickness=0, bd=0)
canvas.pack(fill="both", expand=True)

tick = 0.0

def draw():
    global tick
    
    # Создаём изображение
    img = Image.new('RGBA', (360, 430), (0, 0, 0, 0))
    draw_obj = ImageDraw.Draw(img)
    
    # Цвета
    cyan = (0, 255, 255)
    
    # Центр
    cx, cy = 180, 215
    
    # Анимация
    t = tick
    bob = math.sin(t * 1.7) * 2
    
    # Голова
    head_y = cy - 150 + bob
    head_r = 40
    draw_obj.ellipse([(cx-head_r, head_y-head_r), (cx+head_r, head_y+head_r)], outline=cyan, width=3)
    
    # Глаза
    draw_obj.ellipse([(cx-20, head_y-10-4), (cx-10, head_y-10+4)], outline=cyan, width=2)
    draw_obj.ellipse([(cx+10, head_y-10-4), (cx+20, head_y-10+4)], outline=cyan, width=2)
    
    # Рот (улыбка)
    draw_obj.arc([(cx-12, head_y+13), (cx+12, head_y+23)], 0, 180, fill=cyan, width=3)
    
    # Туловище
    body_top = head_y + 40
    body_bot = cy + 60
    points = [
        (cx-20, body_top), (cx-30, body_bot-20), (cx-35, body_bot),
        (cx+35, body_bot), (cx+30, body_bot-20), (cx+20, body_top)
    ]
    draw_obj.polygon(points, outline=cyan, width=2)
    
    # Ноги
    draw_obj.line([(cx-12, body_bot), (cx-12-5, cy+140)], fill=cyan, width=6)
    draw_obj.line([(cx+12, body_bot), (cx+12+5, cy+140)], fill=cyan, width=6)
    
    # Руки
    wave = math.sin(t * 2.6) * 0.5
    arm_left = cx - 35 + wave * 20
    arm_right = cx + 35 - wave * 20
    arm_y = cy - 60
    
    draw_obj.line([(cx-20, body_top), (arm_left, arm_y)], fill=cyan, width=4)
    draw_obj.line([(cx+20, body_top), (arm_right, arm_y)], fill=cyan, width=4)
    
    # Преобрлзuем в PhotoImage
    photo = ImageTk.PhotoImage(img)
    
    # Показываем
    canvas.delete("all")
    canvas.create_image(180, 215, image=photo)
    canvas.image = photo
    
    # Обновляем tick
    tick += 0.016
    
    root.after(16, draw)

def on_key(event):
    root.destroy()

root.bind("<Escape>", on_key)
root.bind("q", on_key)

print("✨ Аватар запущен! Нажми ESC или Q для выхода")
print("  • Эмоция: neutral (улыбка)")
print("  • Размер: 360x430")
print("  • FPS: 60")

draw()
root.mainloop()

print("✅ Готово!")
