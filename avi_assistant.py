#!/usr/bin/env python3
"""
Интерактивный голосовой помощник Ави
Текстовый режим (микрофон не требуется)
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import time

sys.path.insert(0, str(Path(__file__).parent))

from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator

console = Console()

def print_greeting():
    """Печатает красивое приветствие"""
    console.clear()
    console.print(Panel(
        "[bold cyan]🎤 ГОЛОСОВОЙ ПОМОЩНИК AVI 🎤[/]\n"
        "[dim]Интеллектуальный ассистент с голосовым взаимодействием[/]",
        border_style="cyan",
        padding=(1, 2)
    ))
    print()

def print_help():
    """Показывает справку команд"""
    table = Table(title="📋 Доступные команды", show_header=True)
    table.add_column("Команда", style="cyan")
    table.add_column("Описание", style="green")
    
    commands = [
        (":text", "Текстовый режим (по умолчанию)"),
        (":voice on", "Включить использование TTS (голос)"),
        (":voice off", "Отключить TTS"),
        (":help", "Показать эту справку"),
        (":status", "Показать статус"),
        (":clear", "Очистить экран"),
        (":quit / :exit", "Выход"),
    ]
    
    for cmd, desc in commands:
        table.add_row(cmd, desc)
    
    console.print(table)
    print()

def main():
    print_greeting()
    
    # Загружаем настройки
    console.print("[bold yellow]⏳ Инициализация...[/]")
    time.sleep(0.5)
    
    try:
        settings = load_settings()
        # Форсируем текстовый режим
        settings.voice_enabled = False
        settings.tts_enabled = True
        
        assistant = AssistantOrchestrator(settings)
        assistant.start_background_sync()
        
        # Приветствие
        greeting = "Привет! Я Ави, твой личный помощник. Чем я могу тебе помочь?"
        console.print(f"[bold green]🤖 Ассистент:[/] {greeting}\n")
        
        # Показываем справку
        print_help()
        
        use_tts = True
        
        while True:
            try:
                # Ввод пользователя
                user_input = console.input("[bold magenta]📝 Ты:[/] ").strip()
                
                if not user_input:
                    continue
                
                # Обработка команд
                if user_input.lower() in [":quit", ":exit"]:
                    console.print("[yellow]👋 До встречи![/]\n")
                    break
                
                if user_input.lower() == ":help":
                    print_help()
                    continue
                
                if user_input.lower() == ":text":
                    console.print("[cyan]📝 Текстовый режим активен[/]\n")
                    continue
                
                if user_input.lower() == ":voice on":
                    use_tts = True
                    console.print("[cyan]🔊 Голос включен - ответы будут озвучены[/]\n")
                    continue
                
                if user_input.lower() == ":voice off":
                    use_tts = False
                    console.print("[cyan]🔇 Голос отключен[/]\n")
                    continue
                
                if user_input.lower() == ":clear":
                    console.clear()
                    print_greeting()
                    continue
                
                if user_input.lower() == ":status":
                    status_text = f"""
[bold cyan]📊 СТАТУС СИСТЕМЫ[/]

[cyan]Модель LLM:[/] {settings.llm_model}
[cyan]URL LLM:[/] {settings.llm_base_url}
[cyan]Язык STT:[/] {settings.stt_language}
[cyan]Режим голоса:[/] {"🔊 Включен" if use_tts else "🔇 Отключен"}
[cyan]TTS:[/] {"✅ Активна" if use_tts else "❌ Неактивна"}
[cyan]Синхронизация:[/] {"✅ Активна" if settings.sync_enabled else "❌ Отключена"}
                    """
                    console.print(Panel(status_text, border_style="blue", padding=(1, 2)))
                    print()
                    continue
                
                # Обработка обычного запроса
                console.print("[bold blue]⏳ Обработка...[/]")
                
                answer = assistant.handle(user_input)
                
                console.print(f"[bold green]🤖 Ассистент:[/] {answer}\n")
                
                # Если включен TTS, озвучиваем ответ
                if use_tts and assistant.speech._tts:
                    try:
                        console.print("[dim]🔊 Озвучивание ответа...[/]")
                        assistant.speech.speak(answer)
                    except Exception as e:
                        console.print(f"[yellow]⚠️ Ошибка TTS: {e}[/]")
                
            except KeyboardInterrupt:
                console.print("\n[yellow]⏹️ Прервано пользователем[/]\n")
                break
            except Exception as e:
                console.print(f"[red]❌ Ошибка: {e}[/]\n")
    
    except Exception as e:
        console.print(f"[red]❌ Критическая ошибка: {e}[/]")
        sys.exit(1)
    
    finally:
        try:
            assistant.stop()
        except:
            pass
        console.print("[bold cyan]✅ Помощник остановлен\n[/]")

if __name__ == "__main__":
    main()
