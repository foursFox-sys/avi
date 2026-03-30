#!/usr/bin/env python3
"""
AVI - Голосовой помощник для macOS (упрощённая версия с TTS)
Работает встроенная речь macOS (say команда)
Для ввода используется текст
"""

import sys
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
import time

sys.path.insert(0, str(Path(__file__).parent))

from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator

console = Console()

def speak(text: str) -> bool:
    """Озвучивает текст используя встроенную команду say macOS"""
    try:
        # Используем встроенную команду говорения macOS
        cmd = f'say -r 200 "{text}"'
        subprocess.run(cmd, shell=True, check=False, timeout=30)
        return True
    except Exception as e:
        console.print(f"[yellow]⚠️ Ошибка TTS: {e}[/]")
        return False

def main():
    console.clear()
    
    console.print(Panel(
        "[bold cyan]🎤 AVI - ГОЛОСОВОЙ ПОМОЩНИК (macOS) 🎤[/]\n"
        "[dim]Встроенный синтез речи + интеллектуальные ответы[/]",
        border_style="cyan",
        padding=(1, 2)
    ))
    print()
    
    console.print("[bold yellow]⏳ Инициализация...[/]")
    time.sleep(0.5)
    
    try:
        # Загружаем помощника
        console.print("[blue]🔧 Загрузка модели...[/]")
        settings = load_settings()
        assistant = AssistantOrchestrator(settings)
        assistant.start_background_sync()
        console.print("[green]✅ Модель загружена![/]\n")
        
        # Приветствие
        greeting = "Привет! Я Ави, твой голосовой помощник. Готов помочь."
        console.print(f"[bold green]🤖 Ассистент:[/] {greeting}\n")
        
        # Озвучиваем приветствие
        console.print("[cyan]🔊 Говорю приветствие...[/]")
        speak(greeting)
        console.print()
        
        request_count = 0
        
        while True:
            try:
                request_count += 1
                console.print(f"[bold cyan]Запрос #{request_count}:[/]")
                
                # Получаем текст от пользователя
                user_text = console.input("[magenta]📝 Ты:[/] ").strip()
                
                if not user_text:
                    continue
                
                # Показываем текст
                console.print(f"[magenta]📣 Распознано:[/] {user_text}\n")
                
                # Специальные команды
                if user_text.lower() in [":quit", ":exit", "выход", "стоп"]:
                    bye_msg = "До встречи! Спасибо что используешь меня."
                    console.print("[yellow]👋 Выключаюсь...[/]\n")
                    console.print(f"[bold green]🤖 Ассистент:[/] {bye_msg}")
                    speak(bye_msg)
                    break
                
                # Обрабатываем запрос
                console.print("[blue]⏳ Обработка запроса...[/]")
                answer = assistant.handle(user_text)
                
                # Показываем ответ
                console.print(f"[bold green]🤖 Ассистент:[/] {answer}\n")
                
                # Озвучиваем ответ
                console.print("[cyan]🔊 Озвучивание ответа...[/]")
                speak(answer)
                console.print()
                
            except KeyboardInterrupt:
                console.print("\n[yellow]⏹️ Остановка...[/]")
                bye_msg = "До встречи!"
                speak(bye_msg)
                break
            
            except Exception as e:
                console.print(f"[red]❌ Ошибка: {e}[/]\n")
                try:
                    speak("Произошла ошибка. Повтори.")
                except:
                    pass
                time.sleep(1)
    
    except Exception as e:
        console.print(f"[red]❌ Критическая ошибка: {e}[/]")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        try:
            assistant.stop()
        except:
            pass
        console.print("[bold cyan]✅ Помощник выключен\n[/]")

if __name__ == "__main__":
    main()
