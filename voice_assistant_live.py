#!/usr/bin/env python3
"""
Голосовой помощник с живым взаимодействием
- Приветствует голосом при запуске
- Слушает голос в реальном времени
- Отвечает голосом (TTS)
"""

import sys
from pathlib import Path
from rich.console import Console

# Добавляем src в PATH
sys.path.insert(0, str(Path(__file__).parent / ".."))

from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator
import time

console = Console()

def speak(text: str, engine) -> None:
    """Говорит текст голосом"""
    if engine and engine._tts:
        try:
            engine._tts.say(text)
            engine._tts.runAndWait()
        except Exception as e:
            console.print(f"[yellow]Ошибка TTS: {e}[/]")
    else:
        console.print(f"[cyan]🔊 {text}[/]")

def main() -> None:
    console.clear()
    
    console.print("\n")
    console.print("[bold cyan]╔════════════════════════════════════╗[/]")
    console.print("[bold cyan]║                                    ║[/]")
    console.print("[bold cyan]║  🎤 ГОЛОСОВОЙ ПОМОЩНИК AVI  🎤    ║[/]")
    console.print("[bold cyan]║                                    ║[/]")
    console.print("[bold cyan]╚════════════════════════════════════╝[/]")
    console.print("\n")
    
    # Загружаем настройки
    settings = load_settings()
    assistant = AssistantOrchestrator(settings)
    assistant.start_background_sync()
    
    # Приветствие при запуске
    console.print("[bold green]⏳ Инициализация...[/]")
    time.sleep(1)
    
    greeting = "Привет! Я Ави, твой голосовой помощник. Готов к сотрудничеству!"
    console.print(f"[bold green]🎤 Ассистент:[/] {greeting}")
    speak(greeting, assistant.speech)
    
    console.print("\n[bold yellow]📋 Режим работы: ГОЛОСОВОЙ (реальное время)[/]")
    console.print("[cyan]Команды:[/] :quit | :voice off | :text (переключиться на текст)\n")
    
    voice_mode = True
    
    try:
        while True:
            if voice_mode:
                console.print("[cyan]🎧 Слушаю... (скажи что-нибудь)[/]")
                
                # Слушаем голос
                heard = assistant.speech.listen_once()
                
                if not heard:
                    console.print("[yellow]❌ Не услышал, повтори[/]\n")
                    time.sleep(0.5)
                    continue
                
                user_text = heard.strip()
                if not user_text:
                    continue
                
                console.print(f"[magenta]📣 Ты:[/] {user_text}")
                
            else:
                # Текстовый режим
                user_text = console.input("[magenta]📝 Ты:[/] ").strip()
            
            if not user_text:
                continue
            
            # Обработка команд
            if user_text.lower() == ":quit":
                console.print("[yellow]👋 До встречи![/]")
                speak("До встречи! Приятно было общаться.", assistant.speech)
                break
            
            if user_text.lower() == ":voice off":
                voice_mode = False
                console.print("[yellow]🖊️ Переключился на текстовый режим[/]\n")
                speak("Переключился на текстовый режим", assistant.speech)
                continue
            
            if user_text.lower() == ":text":
                voice_mode = False
                console.print("[yellow]🖊️ Переключился на текстовый режим[/]\n")
                speak("Переключился на текстовый режим", assistant.speech)
                continue
            
            if user_text.lower() == ":voice on":
                voice_mode = True
                console.print("[yellow]🎤 Переключился на голосовой режим[/]\n")
                speak("Переключился на голосовой режим. Слушаю.", assistant.speech)
                continue
            
            if user_text.startswith(":sync"):
                answer = assistant.handle("обнови статус")
                console.print(f"[green]✅ Ассистент:[/] {answer}")
                speak(answer, assistant.speech)
                console.print("")
                continue
            
            if user_text.startswith(":goal"):
                goal = user_text.replace(":goal", "", 1).strip()
                if not goal:
                    console.print("[yellow]Использование: :goal <описание цели>[/]")
                    continue
                console.print("[bold blue]🎯 Установка цели...[/]")
                answer = assistant.run_goal(goal)
                console.print(f"[green]✅ Ассистент:[/] {answer}")
                speak(answer, assistant.speech)
                console.print("")
                continue
            
            # Обычное взаимодействие
            try:
                answer = assistant.handle(user_text)
                console.print(f"[green]🤖 Ассистент:[/] {answer}")
                
                # Говорим ответ
                if voice_mode:
                    speak(answer, assistant.speech)
                
                console.print("")  # Пустая строка для разделения
                
            except Exception as e:
                error_msg = f"Ошибка при обработке: {str(e)}"
                console.print(f"[red]❌ {error_msg}[/]")
                console.print("")
    
    except KeyboardInterrupt:
        console.print("\n[yellow]⏹️ Остановка...[/]")
        speak("Выключаюсь. До встречи!", assistant.speech)
    
    finally:
        assistant.stop()
        console.print("[bold cyan]✅ Помощник отключен[/]\n")

if __name__ == "__main__":
    main()
