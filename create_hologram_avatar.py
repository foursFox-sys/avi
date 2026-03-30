#!/usr/bin/env python3
"""
Улучшенный неон-аватар с голографическими эффектами
Более реалистичный и подробный
"""

from PIL import Image, ImageDraw
import math

def create_hologram_avatar(emotion="neutral", width=360, height=430):
    """Создаёт голографический аватар с волнистыми эффектами"""
    
    img = Image.new('RGBA', (width, height), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Цвета
    cyan = (0, 255, 255, 255)
    cyan_bright = (100, 255, 255, 200)
    glow_color = (50, 200, 255, 100)
    
    cx = width / 2
    cy = height / 2
    
    # === ГОЛОВА ===
    head_y = cy - 130
    head_radius = 35
    
    # Голова с свечением
    for i in range(3, 0, -1):
        r = head_radius + i * 2
        draw.ellipse([(cx-r, head_y-r), (cx+r, head_y+r)], outline=glow_color, width=1)
    
    draw.ellipse([(cx-head_radius, head_y-head_radius), (cx+head_radius, head_y+head_radius)], 
                outline=cyan, width=3)
    
    # Волнистые линии на голове (голографический эффект)
    for wave_i in range(4):
        wave_y = head_y - head_radius + (wave_i * head_radius * 0.5)
        points = []
        for x_offset in range(-head_radius, head_radius+5, 5):
            wave = 2 * math.sin((x_offset / head_radius) * math.pi)
            x = cx + x_offset
            y = wave_y + wave
            points.append((x, y))
        
        if len(points) > 1:
            draw.line(points, fill=glow_color, width=1)
    
    # === ГЛАЗА ===
    eye_left = (cx - 12, head_y - 8)
    eye_right = (cx + 12, head_y - 8)
    
    # Глаза с эффектом
    for eye in [eye_left, eye_right]:
        draw.ellipse([
            (eye[0] - 6, eye[1] - 4),
            (eye[0] + 6, eye[1] + 4)
        ], outline=cyan_bright, width=2)
        # Зрачок
        draw.ellipse([
            (eye[0] - 2, eye[1] - 2),
            (eye[0] + 2, eye[1] + 2)
        ], fill=cyan)
    
    # === РОТ ===
    mouth_y = head_y + 12
    if emotion == "happy":
        draw.arc([(cx-10, mouth_y), (cx+10, mouth_y+10)], 0, 180, fill=cyan, width=2)
    elif emotion == "speaking":
        draw.ellipse([(cx-3, mouth_y-2), (cx+3, mouth_y+6)], outline=cyan, width=2)
    else:
        draw.line([(cx-8, mouth_y), (cx+8, mouth_y)], fill=cyan, width=2)
    
    # === ШЕЯ ===
    neck_top = head_y + head_radius
    draw.line([(cx-8, neck_top), (cx-8, neck_top+15)], fill=cyan, width=3)
    draw.line([(cx+8, neck_top), (cx+8, neck_top+15)], fill=cyan, width=3)
    
    # === ТУЛОВИЩЕ (женский силуэт) ===
    body_top = neck_top + 15
    body_mid = cy - 20
    body_bot = cy + 50
    
    # Плечи узкие, талия узкая, бёдра широкие
    body_points = [
        (cx - 18, body_top),      # левое плечо
        (cx - 22, body_mid - 30), # верх груди
        (cx - 25, body_mid),      # грудь
        (cx - 20, body_mid + 15), # талия
        (cx - 38, body_bot),      # широкие бёдра налево
        (cx + 38, body_bot),      # широкие бёдра направо
        (cx + 20, body_mid + 15), # талия
        (cx + 25, body_mid),      # грудь
        (cx + 22, body_mid - 30), # верх груди
        (cx + 18, body_top),      # правое плечо
    ]
    
    # Туловище
    draw.polygon(body_points, outline=cyan, width=3)
    
    # Волнистые линии на теле (голографический эффект)
    for wave_i in range(6):
        y = body_top + (wave_i * (body_bot - body_top) / 6)
        wave_points = []
        for x in range(int(cx-40), int(cx+40), 3):
            wave = 3 * math.sin((x - cx) / 30 * math.pi)
            wave_points.append((x, y + wave))
        
        if len(wave_points) > 1:
            draw.line(wave_points, fill=glow_color, width=1)
    
    # Грудь (две линии для формы)
    draw.line([(cx - 5, body_mid - 20), (cx - 5, body_mid)], fill=cyan, width=2)
    draw.line([(cx + 5, body_mid - 20), (cx + 5, body_mid)], fill=cyan, width=2)
    
    # Талия (анатомия)
    draw.line([(cx - 3, body_mid + 10), (cx - 3, body_mid + 25)], fill=cyan, width=1)
    draw.line([(cx + 3, body_mid + 10), (cx + 3, body_mid + 25)], fill=cyan, width=1)
    
    # === РУКИ ===
    # Левая рука
    arm_left_top = (cx - 18, body_top + 5)
    arm_left_bot = (cx - 50, body_mid)
    
    # Волнистая кривая для руки
    arm_left_points = []
    for i in range(20):
        t = i / 20
        x = arm_left_top[0] + (arm_left_bot[0] - arm_left_top[0]) * t
        y = arm_left_top[1] + (arm_left_bot[1] - arm_left_top[1]) * t
        wave = 2 * math.sin(t * math.pi)
        arm_left_points.append((x + wave, y))
    
    draw.line(arm_left_points, fill=cyan, width=6)
    
    # Правая рука
    arm_right_top = (cx + 18, body_top + 5)
    arm_right_bot = (cx + 50, body_mid)
    
    arm_right_points = []
    for i in range(20):
        t = i / 20
        x = arm_right_top[0] + (arm_right_bot[0] - arm_right_top[0]) * t
        y = arm_right_top[1] + (arm_right_bot[1] - arm_right_top[1]) * t
        wave = 2 * math.sin(t * math.pi)
        arm_right_points.append((x + wave, y))
    
    draw.line(arm_right_points, fill=cyan, width=6)
    
    # === НОГИ === (длинные, как в голограмме)
    leg_top = body_bot
    leg_bot = cy + 140
    
    # Левая нога
    leg_left_points = []
    for i in range(30):
        t = i / 30
        x = cx - 18 + 2 * math.sin(t * math.pi * 4)
        y = leg_top + (leg_bot - leg_top) * t
        leg_left_points.append((x, y))
    
    draw.line(leg_left_points, fill=cyan, width=5)
    
    # Правая нога
    leg_right_points = []
    for i in range(30):
        t = i / 30
        x = cx + 18 + 2 * math.sin(t * math.pi * 4)
        y = leg_top + (leg_bot - leg_top) * t
        leg_right_points.append((x, y))
    
    draw.line(leg_right_points, fill=cyan, width=5)
    
    # === АУРА (голографический эффект) ===
    for i in range(200, 100, -20):
        alpha = int(30 * (1 - (200 - i) / 100))
        color = (0, 200, 255, alpha)
        draw.ellipse([(cx-i, cy-i), (cx+i, cy+i)], outline=color, width=1)
    
    # === ВОЛНИСТЫЕ ЛИНИИ ПО ВСЕМУ ТЕЛУ ===
    if emotion == "speaking":
        for line_i in range(3):
            offset = line_i * 0.3
            wave_radius = 120 + line_i * 15
            
            # Концентрические волны
            points = []
            for angle in range(0, 360, 10):
                rad = math.radians(angle)
                r = wave_radius + 3 * math.sin((angle + offset * 360) / 30)
                x = cx + r * math.cos(rad)
                y = cy + r * math.sin(rad)
                points.append((x, y))
            
            if points:
                points.append(points[0])
                draw.line(points, fill=glow_color, width=1)
    
    return img

# Создаём улучшенные аватары
print("🎭 Создание голографических аватаров...")
print("")

emotions = ["neutral", "happy", "thinking", "excited", "concerned", "listening", "speaking"]

for emotion in emotions:
    img = create_hologram_avatar(emotion=emotion)
    filename = f"avatar_hologram_{emotion}.png"
    img.save(filename)
    print(f"  ✨ {emotion:12} → {filename}")

print("")
print("✅ Голографические аватары созданы!")
print("   Сравни с предыдущими версиями - намного детальнее!")
