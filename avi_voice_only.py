#!/usr/bin/env python3
"""
AVI - Голосовой помощник (только голос, без текста)
Полностью голосовое взаимодействие
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
import time

sys.path.insert(0, str(Path(__file__).parent))

from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator

console = Console()

def speak(text: str, tts_engine):
    """Говорит текст голосом"""
    if tts_engine and tts_engine._tts:
        try:
            tts_engine.say(text)
            tts_engine.runAndWait()
        except Exception as e:
            console.print(f"[yellow]⚠️ Ошибка TTS: {e}[/]")
            return False
    return True

def listen(speech_engine):
    """Слушает голос пользователя"""
    if not speech_engine or not speech_engine.cfg.enabled:
        return None
    
    heard = speech_engine.listen_once()
    return heard

def main():
    console.clear()
    
    console.print(Panel(
        "[bold cyan]🎤 AVI - ГОЛОСОВОЙ ПОМОЩНИК 🎤[/]\n"
        "[dim]Полностью голосовое взаимодействие[/]",
        border_style="cyan",
        padding=(1, 2)
    ))
    print()
    
    console.print("[bold yellow]⏳ Инициализация системы голоса...[/]")
    time.sleep(1)
    
    try:
        # Загружаем настройки с голосом
        settings = load_settings()
        settings.voice_enabled = True
        settings.tts_enabled = True
        
        assistant = AssistantOrchestrator(settings)
        assistant.start_background_sync()
        
        # Проверяем наличие микрофона
        if not assistant.speech._vosk_model and not assistant.speech.cfg.enabled:
            console.print("[red]❌ Микрофон не найден или не инициализирован![/]")
            console.print("[yellow]Убедитесь, что:[/]")
            console.print("  • Микрофон подключен и включен")
            console.print("  • Модель Vosk установлена: models/vosk-model-small-ru-0.22")
            console.print("  • Разрешение на доступ к микрофону выдано")
            sys.exit(1)
        
        # Приветствие
        greeting = "Привет! Я Ави, твой голосовой помощник. Я слушаю."
        console.print(f"[bold green]🎤 Ассистент:[/] {greeting}\n")
        
        # Озвучиваем приветствие
        console.print("[cyan]🔊 Озвучивание...[/]")
        speak(greeting, assistant.speech._tts)
        console.print()
        
        request_count = 0
        
        while True:
            try:
                request_count += 1
                console.print(f"[bold cyan]🎧 Запрос #{request_count}: Слушаю...{' (скажи что-нибудь)' if request_count <= 3 else ''}[/]")
                
                # Слушаем голос (максимум 10 секунд)
                heard = listen(assistant.speech)
                
                if not heard:
                    console.print("[yellow]❌ Не услышал, повтори[/]\n")
                    
                    # После 5 безуспешных попыток пред лагаем помощь
                    if request_count % 5 == 0:
                        console.print("[yellow]💡 Подсказка: говори громче и четче[/]\n")
                    
                    time.sleep(0.5)
                    continue
                
                # Показываем, что услышали
                console.print(f"[magenta]📣 Ты:[/] {heard}\n")
                
                # Обрабатываем запрос
                console.print("[blue]⏳ Обработка...[/]")
                answer = assistant.handle(heard)
                
                # Показываем ответ
                console.print(f"[bold green]🤖 Ассистент:[/] {answer}\n")
                
                # Озвучиваем ответ
                console.print("[cyan]🔊 Говорю...[/]")
                speak(answer, assistant.speech._tts)
                console.print()
                
            except KeyboardInterrupt:
                console.print("\n[yellow]⏹️ Остановка...[/]")
                bye_msg = "До встречи! Спасибо что используешь меня."
                speak(bye_msg, assistant.speech._tts)
                break
            
            except Exception as e:
                console.print(f"[red]❌ Ошибка: {e}[/]\n")
                error_msg = "Произошла ошибка. Повтори запрос."
                try:
                    speak(error_msg, assistant.speech._tts)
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
