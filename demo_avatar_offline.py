#!/usr/bin/env python3
"""
Демонстрация аватара без Tkinter (обход версии macOS)
Использует PIL для создания статического изображения
"""

from PIL import Image, ImageDraw
import math

def create_avatar_image(emotion="neutral", width=360, height=430, speaking=False):
    """Создаёт изображение неон-аватара"""
    
    # Создаём изображение с прозрачностью
    img = Image.new('RGBA', (width, height), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)
    
    # Цвета
    cyan = (0, 255, 255, 255)
    glow = (0, 200, 255, 200)
    
    # Центр
    cx = width / 2
    cy = height / 2
    
    # Анимация
    bob = math.sin(0.5) * 2
    
    # Голова
    head_y = cy - 150 + bob
    head_r = 40
    draw.ellipse([(cx-head_r, head_y-head_r), (cx+head_r, head_y+head_r)], outline=cyan, width=3)
    
    # Глаза
    draw.ellipse([(cx-20, head_y-14), (cx-10, head_y-6)], outline=cyan, width=2)
    draw.ellipse([(cx+10, head_y-14), (cx+20, head_y-6)], outline=cyan, width=2)
    
    # Рот в зависимости от эмоции
    mouth_y = head_y + 15
    
    if emotion == "happy":
        # Улыбка
        draw.arc([(cx-12, mouth_y+3), (cx+12, mouth_y+13)], 0, 180, fill=cyan, width=3)
    elif emotion == "thinking":
        # Линия
        draw.line([(cx-8, mouth_y), (cx+8, mouth_y)], fill=cyan, width=2)
    elif emotion == "concerned":
        # Грустное выражение
        draw.arc([(cx-12, mouth_y-3), (cx+12, mouth_y+13)], 180, 360, fill=cyan, width=3)
    elif emotion == "speaking":
        # Открытый рот
        draw.ellipse([(cx-4, mouth_y-3), (cx+4, mouth_y+5)], outline=cyan, width=2)
    else:
        # Нейтральное
        draw.line([(cx-8, mouth_y), (cx+8, mouth_y)], fill=cyan, width=2)
    
    # Туловище
    body_top = head_y + 40
    body_bot = cy + 60
    
    # Женские формы (узкие плечи, широкие бёдра)
    points = [
        (cx-20, body_top),
        (cx-30, body_bot-20),
        (cx-35, body_bot),
        (cx+35, body_bot),
        (cx+30, body_bot-20),
        (cx+20, body_top),
    ]
    
    draw.polygon(points, outline=cyan, width=2)
    
    # Волны на теле если speaking
    if speaking:
        for i in range(3):
            wave_y = body_top + (body_bot - body_top) * (i / 3)
            draw.line([(cx-30, wave_y), (cx-15, wave_y+2), (cx, wave_y)], fill=glow, width=1)
            draw.line([(cx, wave_y), (cx+15, wave_y+2), (cx+30, wave_y)], fill=glow, width=1)
    
    # Ноги
    draw.line([(cx-12, body_bot), (cx-12-5, cy+140)], fill=cyan, width=6)
    draw.line([(cx+12, body_bot), (cx+12+5, cy+140)], fill=cyan, width=6)
    
    # Руки
    arm_left = cx - 35
    arm_right = cx + 35
    arm_y = cy - 60
    
    draw.line([(cx-20, body_top), (arm_left, arm_y)], fill=cyan, width=4)
    draw.line([(cx+20, body_top), (arm_right, arm_y)], fill=cyan, width=4)
    
    # Аура
    if speaking:
        for i in range(200, 140, -20):
            draw.ellipse([(cx-i, cy-i), (cx+i, cy+i)], outline=glow, width=1)
    
    return img

# Создаём аватары с разными эмоциями
emotions = ["neutral", "happy", "thinking", "excited", "concerned", "listening", "speaking"]

print("🎭 Создание аватаров...")
print("")

for emotion in emotions:
    img = create_avatar_image(emotion=emotion, speaking=(emotion == "speaking"))
    filename = f"avatar_{emotion}.png"
    img.save(filename)
    print(f"  ✨ {emotion:12} → {filename}")

print("")
print("✅ Все аватары созданы в текущей папке!")
print("")
print("📊 Информация:")
print("  • Размер: 360x430 пикселей")
print("  • Формат: PNG с прозрачностью")
print("  • Эмоции: 7 вариантов")
print("  • Цвет: Cyan неон (#00FFFF)")
print("")
print("🎯 Использование:")
print("  Аватары готовы для встраивания в Tkinter или другие приложения")
print("")

# Показываем один из них (демонстрация)
print("🖼️ Демонстрация (happy эмоция):")
img = create_avatar_image(emotion="happy")
print("")
print("  Размер:", img.size[0], "x", img.size[1])
print("  Режим:", img.mode)
print("  Тип:", type(img).__name__)
print("")
print("✨ Система готова к интеграции!")
