#!/usr/bin/env python3
"""
Web-версия аватара (работает на любой macOS)
Открывает браузер с интерактивным аватаром
"""

from flask import Flask, render_template_string
import json
from pathlib import Path
import threading
import time
from datetime import datetime
import webbrowser

app = Flask(__name__)

# HTML с Canvas-рендером
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>🧍 Neon Avatar</title>
    <style>
        body {
            margin: 0;
            padding: 20px;
            background: #000000;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
            color: #00FFFF;
        }
        
        .container {
            text-align: center;
        }
        
        canvas {
            border: 2px solid #00FFFF;
            border-radius: 10px;
            background: #000000;
            display: block;
            margin: 0 auto 30px;
            box-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
        }
        
        .controls {
            margin-top: 20px;
        }
        
        .emotion-btn {
            background: #00FFFF;
            color: #000000;
            border: none;
            padding: 8px 15px;
            margin: 5px;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.2s;
        }
        
        .emotion-btn:hover {
            background: #00CCCC;
            transform: scale(1.05);
        }
        
        .emotion-btn.active {
            background: #00AAFF;
            box-shadow: 0 0 10px #00FFFF;
        }
        
        .info {
            margin-top: 20px;
            font-size: 12px;
            color: #00CCCC;
        }
        
        h1 {
            color: #00FFFF;
            text-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
            margin-bottom: 10px;
        }
        
        p {
            color: #00CCCC;
            margin: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🧍 Neon Avatar</h1>
        <p>Нейрон-аватар в реальном времени</p>
        
        <canvas id="canvas" width="360" height="430"></canvas>
        
        <div class="controls">
            <button class="emotion-btn active" onclick="setEmotion('neutral')">Neutral</button>
            <button class="emotion-btn" onclick="setEmotion('happy')">Happy 😊</button>
            <button class="emotion-btn" onclick="setEmotion('thinking')">Thinking</button>
            <button class="emotion-btn" onclick="setEmotion('excited')">Excited ⚡</button>
            <button class="emotion-btn" onclick="setEmotion('concerned')">Concerned</button>
            <button class="emotion-btn" onclick="setEmotion('listening')">Listening</button>
            <button class="emotion-btn" onclick="setEmotion('speaking')">Speaking 💬</button>
        </div>
        
        <div class="info">
            <p>Текущая эмоция: <span id="emotion">neutral</span></p>
            <p>Кликь на кнопки для изменения эмоции</p>
            <p>Автоматическая синхронизация с JSON файлом (если запущена система)</p>
        </div>
    </div>
    
    <script>
        const canvas = document.getElementById('canvas');
        const ctx = canvas.getContext('2d');
        let emotion = 'neutral';
        let tick = 0;
        
        function drawAvatar() {
            // Очищаем canvas
            ctx.fillStyle = '#000000';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            const cx = canvas.width / 2;
            const cy = canvas.height / 2;
            const cyan = '#00FFFF';
            const glow = '#00CCFF';
            
            // Время
            const t = tick * 0.016;
            const bob = Math.sin(t * 1.7) * 4;
            const wave = Math.sin(t * 2.6);
            
            // Рисуем голову
            const head_y = cy - 150 + bob;
            ctx.strokeStyle = cyan;
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(cx, head_y, 40, 0, Math.PI * 2);
            ctx.stroke();
            
            // Глаза
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.ellipse(cx - 15, head_y - 10, 5, 8, 0, 0, Math.PI * 2);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.ellipse(cx + 15, head_y - 10, 5, 8, 0, 0, Math.PI * 2);
            ctx.stroke();
            
            // Рот в зависимости от эмоции
            const mouth_y = head_y + 15;
            ctx.lineWidth = 3;
            
            if (emotion === 'happy') {
                ctx.beginPath();
                ctx.arc(cx, mouth_y, 10, 0, Math.PI);
                ctx.stroke();
            } else if (emotion === 'thinking') {
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.moveTo(cx - 8, mouth_y);
                ctx.lineTo(cx + 8, mouth_y);
                ctx.stroke();
            } else if (emotion === 'concerned') {
                ctx.beginPath();
                ctx.arc(cx, mouth_y + 5, 10, Math.PI, 0);
                ctx.stroke();
            } else if (emotion === 'speaking') {
                const mouth_open = 3 + 2 * Math.abs(Math.sin(t * 12));
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.ellipse(cx, mouth_y, 4, mouth_open, 0, 0, Math.PI * 2);
                ctx.stroke();
            } else {
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.moveTo(cx - 8, mouth_y);
                ctx.lineTo(cx + 8, mouth_y);
                ctx.stroke();
            }
            
            // Туловище
            const body_top = head_y + 40;
            const body_bot = cy + 60;
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(cx - 20, body_top);
            ctx.lineTo(cx - 30, body_bot - 20);
            ctx.lineTo(cx - 35, body_bot);
            ctx.lineTo(cx + 35, body_bot);
            ctx.lineTo(cx + 30, body_bot - 20);
            ctx.lineTo(cx + 20, body_top);
            ctx.closePath();
            ctx.stroke();
            
            // Ноги
            ctx.lineWidth = 6;
            ctx.beginPath();
            ctx.moveTo(cx - 12, body_bot);
            ctx.lineTo(cx - 17, cy + 140);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(cx + 12, body_bot);
            ctx.lineTo(cx + 17, cy + 140);
            ctx.stroke();
            
            // Руки с волной
            const arm_wave = wave * 20;
            ctx.lineWidth = 4;
            ctx.strokeStyle = cyan;
            ctx.beginPath();
            ctx.moveTo(cx - 20, body_top);
            ctx.lineTo(cx - 35 + arm_wave, cy - 60);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(cx + 20, body_top);
            ctx.lineTo(cx + 35 - arm_wave, cy - 60);
            ctx.stroke();
            
            // Аура
            ctx.strokeStyle = glow;
            ctx.lineWidth = 1;
            if (emotion === 'speaking' || emotion === 'excited') {
                for (let i = 200; i > 140; i -= 30) {
                    ctx.beginPath();
                    ctx.arc(cx, cy, i, 0, Math.PI * 2);
                    ctx.stroke();
                }
            }
            
            tick++;
            requestAnimationFrame(drawAvatar);
        }
        
        function setEmotion(e) {
            emotion = e;
            document.getElementById('emotion').textContent = e;
            
            // Обновляем кнопки
            document.querySelectorAll('.emotion-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
        }
        
        // Проверяем JSON файл каждые 500ms
        function checkEmotionFile() {
            fetch('/emotion')
                .then(r => r.json())
                .then(data => {
                    if (data.emotion && data.emotion !== emotion) {
                        emotion = data.emotion;
                        document.getElementById('emotion').textContent = emotion;
                        
                        // Обновляем кнопки
                        document.querySelectorAll('.emotion-btn').forEach(btn => {
                            btn.classList.remove('active');
                        });
                        document.querySelectorAll('.emotion-btn').forEach(btn => {
                            if (btn.textContent.toLowerCase().includes(emotion)) {
                                btn.classList.add('active');
                            }
                        });
                    }
                })
                .catch(() => {}); // Игнорируем ошибки
        }
        
        // Запускаем анимацию
        drawAvatar();
        
        // Проверяем эмоции каждые 500ms
        setInterval(checkEmotionFile, 500);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/emotion')
def get_emotion():
    """Возвращает текущую эмоцию из JSON файла"""
    emotion_file = Path("/tmp/avi_emotion.json")
    if emotion_file.exists():
        try:
            data = json.loads(emotion_file.read_text())
            return data
        except:
            pass
    
    return {"emotion": "neutral", "intensity": 0.5, "timestamp": time.time()}

if __name__ == '__main__':
    import sys
    
    print("""
╔════════════════════════════════════════════════════════════════════════╗
║                                                                        ║
║                  🧍 WEB NEON AVATAR                                    ║
║                 Открывается в браузере (NO Tkinter!)                   ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝
    """)
    
    print("✨ Запуск веб-сервера...")
    print("🌐 Откройте браузер: http://localhost:5000")
    print("🎨 Используйте кнопки для изменения эмоций")
    print("📡 Автосинхронизация с /tmp/avi_emotion.json")
    print("")
    print("Нажмите Ctrl+C для выхода\n")
    
    # Открываем браузер автоматически
    threading.Timer(1.5, lambda: webbrowser.open('http://localhost:5000')).start()
    
    # Запускаем Flask сервер
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)
