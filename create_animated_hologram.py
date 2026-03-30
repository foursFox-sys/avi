#!/usr/bin/env python3
"""
Анимированный голографический аватар
Спец-эффекты: сканирующие линии, пульсирующее свечение, волновая анимация
"""

from PIL import Image, ImageDraw
import math

def create_animated_hologram(frame=0, width=360, height=430, emotion="neutral"):
    """
    Создаёт анимированный голографический аватар
    frame: номер кадра для анимации (0-59 для 60 FPS за 1 секунду)
    """
    
    img = Image.new('RGBA', (width, height), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Цвета (яркий cyan)
    cyan = (0, 255, 255, 255)
    cyan_bright = (100, 255, 255, 220)
    glow = (50, 200, 255, 150)
    glow_faint = (30, 150, 200, 80)
    
    cx = width / 2
    cy = height / 2
    
    # Анимационные параметры
    t = frame / 60.0  # время в секундах (0-1 для одного цикла)
    
    # Сканирующая линия (движется сверху вниз)
    scan_y = height * (t % 1.0)
    
    # Пульсация свечения
    pulse = 0.5 + 0.5 * math.sin(t * math.pi * 2)
    
    # === ГОЛОВА ===
    head_y = cy - 130
    head_radius = 35
    
    # Голова с голографическим эффектом
    draw.ellipse([(cx-head_radius, head_y-head_radius), (cx+head_radius, head_y+head_radius)], 
                outline=cyan, width=3)
    
    # Голографические линии на голове
    scan_offset = (frame % 30) / 30.0
    for i in range(int(head_radius * 2 / 3)):
        y = head_y - head_radius + i * 3
        # Волнистая линия с движением
        points = []
        for x_pos in range(int(cx - head_radius), int(cx + head_radius), 2):
            angle = (x_pos - cx) / head_radius * math.pi
            wave = 1.5 * math.sin(angle + scan_offset * math.pi * 4)
            points.append((x_pos, y + wave))
        
        if len(points) > 1:
            # Яркость зависит от положения сканирующей линии
            dist_to_scan = abs(y - scan_y)
            if dist_to_scan < 20:
                alpha = int(255 * (1 - dist_to_scan / 20))
                color = (100, 255, 255, alpha)
            else:
                color = glow_faint
            
            draw.line(points, fill=color, width=1)
    
    # Глаза
    eye_left = (cx - 12, head_y - 8)
    eye_right = (cx + 12, head_y - 8)
    
    for eye in [eye_left, eye_right]:
        draw.ellipse([(eye[0]-6, eye[1]-4), (eye[0]+6, eye[1]+4)], outline=cyan_bright, width=2)
        draw.ellipse([(eye[0]-2, eye[1]-2), (eye[0]+2, eye[1]+2)], fill=cyan)
        # Отблеск в глазе (анимированный)
        glint_offset = 1 + 0.5 * math.sin(t * math.pi * 4)
        draw.ellipse([(eye[0]-1, eye[1]-1+glint_offset), (eye[0]+1, eye[1]+1+glint_offset)], fill=cyan_bright)
    
    # === ШЕЯ И ТУЛОВИЩЕ ===
    neck_top = head_y + head_radius
    body_top = neck_top + 15
    body_mid = cy - 20
    body_bot = cy + 50
    
    # Основной силуэт (женский)
    body_points = [
        (cx - 18, body_top),
        (cx - 22, body_mid - 30),
        (cx - 25, body_mid),
        (cx - 20, body_mid + 15),
        (cx - 38, body_bot),
        (cx + 38, body_bot),
        (cx + 20, body_mid + 15),
        (cx + 25, body_mid),
        (cx + 22, body_mid - 30),
        (cx + 18, body_top),
    ]
    
    # Рисуем основной контур
    draw.polygon(body_points, outline=cyan, width=3)
    
    # === ГОЛОГРАФИЧЕСКИЕ СКАНИРУЮЩИЕ ЛИНИИ ===
    # Горизонтальные линии, движущиеся снизу вверх
    line_spacing = 4
    for y in range(int(body_top), int(body_bot), line_spacing):
        # Определяем x-координаты слева и справа в этом y
        left_x = cx - 25 - (y - body_top) / (body_bot - body_top) * 15
        right_x = cx + 25 + (y - body_top) / (body_bot - body_top) * 15
        
        # Волна в линии
        amplitude = 2 + pulse * 1
        wave_y = y + amplitude * math.sin((y + frame * 2) / 30)
        
        # Яркость зависит от сканирующей линии
        dist_to_scan = abs(wave_y - scan_y)
        if dist_to_scan < 15:
            alpha = int(200 * (1 - dist_to_scan / 15))
            color = (0, 255, 255, alpha)
        else:
            color = glow_faint
        
        draw.line([(left_x, wave_y), (right_x, wave_y)], fill=color, width=1)
    
    # === РУКИ ===
    arm_wave = 5 * math.sin(t * math.pi * 2)
    
    # Левая рука
    draw.line([
        (cx - 18, body_top + 5),
        (cx - 50 + arm_wave, body_mid)
    ], fill=cyan, width=5)
    
    # Правая рука
    draw.line([
        (cx + 18, body_top + 5),
        (cx + 50 - arm_wave, body_mid)
    ], fill=cyan, width=5)
    
    # Голографические линии на руках
    for arm_i in range(3):
        t_arm = arm_i / 3.0
        arm_x = cx - 18 + ((-50 + arm_wave) - (-18)) * t_arm
        arm_y = body_top + 5 + (body_mid - body_top - 5) * t_arm
        
        draw.ellipse([
            (arm_x - 2, arm_y - 2),
            (arm_x + 2, arm_y + 2)
        ], fill=(50, 200, 255, int(150 * (1 - t_arm))))
    
    # === НОГИ ===
    leg_top = body_bot
    leg_bot = cy + 140
    
    # Левая нога (волнистая)
    leg_points = []
    for i in range(30):
        t_leg = i / 30.0
        x = cx - 18 + 3 * math.sin(t_leg * math.pi * 4 + frame / 10)
        y = leg_top + (leg_bot - leg_top) * t_leg
        leg_points.append((x, y))
    
    draw.line(leg_points, fill=cyan, width=5)
    
    # Правая нога
    leg_points = []
    for i in range(30):
        t_leg = i / 30.0
        x = cx + 18 + 3 * math.sin(t_leg * math.pi * 4 + frame / 10)
        y = leg_top + (leg_bot - leg_top) * t_leg
        leg_points.append((x, y))
    
    draw.line(leg_points, fill=cyan, width=5)
    
    # === ПУЛЬСИРУЮЩАЯ АУРА ===
    aura_colors = [
        (0, 200, 255, int(40 * pulse)),
        (0, 180, 255, int(25 * pulse)),
        (0, 150, 255, int(15 * pulse)),
    ]
    
    for i, color in enumerate(aura_colors):
        radius = 100 + i * 20 + 10 * math.sin(t * math.pi * 2)
        draw.ellipse([
            (cx - radius, cy - radius),
            (cx + radius, cy + radius)
        ], outline=color, width=2)
    
    # === СКАНИРУЮЩАЯ ЛИНИЯ (яркая) ===
    cyan_scan = (0, 255, 255, int(200 * (1 + math.sin(t * math.pi * 4))))
    draw.line([(0, scan_y), (width, scan_y)], fill=cyan_scan, width=1)
    
    # === ВОЛНОВОЙ ЭФФЕКТ ВОКРУГ (если speaking) ===
    if emotion == "speaking":
        for wave_ring in range(3):
            phase = (frame + wave_ring * 10) / 20.0
            wave_radius = 100 + phase * 50
            
            if wave_radius < 200:
                points = []
                for angle in range(0, 360, 10):
                    rad = math.radians(angle)
                    r = wave_radius
                    x = cx + r * math.cos(rad)
                    y = cy + r * math.sin(rad)
                    points.append((x, y))
                
                if points:
                    points.append(points[0])
                    alpha = int(100 * (1 - phase))
                    color = (0, 200, 255, alpha)
                    draw.line(points, fill=color, width=2)
    
    return img

# Создаём 60 кадров анимации
print("🎬 Создание анимации голографического аватара (60 FPS)...")
print("")

frames = []
for frame_num in range(60):
    img = create_animated_hologram(frame=frame_num, emotion="neutral")
    frames.append(img)
    
    # Сохраняем каждый 10-й кадр
    if frame_num % 10 == 0:
        filename = f"avatar_anim_frame_{frame_num:02d}.png"
        img.save(filename)
        print(f"  ✨ Кадр {frame_num:2d}/60 → {filename}")

print("")

# Сохраняем как GIF анимацию
gif_filename = "avatar_hologram_animated.gif"
frames[0].save(
    gif_filename,
    save_all=True,
    append_images=frames[1:],
    duration=16,  # 16ms на кадр = 60 FPS
    loop=0
)

print(f"✅ Анимация сохранена: {gif_filename}")
print("")
print("📊 Особенности анимации:")
print("  • Сканирующие линии (движение сверху вниз)")
print("  • Пульсирующее свечение во всём теле")
print("  • Волнистые линии (голографический эффект)")
print("  • Взаимодействие с сканирующей линией")
print("  • 60 FPS для гладкой анимации")
print("  • Волновые эффекты вокруг фигуры")
