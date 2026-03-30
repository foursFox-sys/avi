#!/usr/bin/env python3
"""
AVI - Голосовой помощник для macOS
Использует встроенные API macOS для речи
"""

import sys
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
import time
import threading
from typing import Optional

sys.path.insert(0, str(Path(__file__).parent))

from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator

console = Console()

class MacOSSpeech:
    """Работает с встроенной речью macOS"""
    
    @staticmethod
    def speak(text: str, voice: str = "Alex") -> bool:
        """Озвучивает текст используя NSSpeechSynthesizer оr say команду"""
        try:
            # Используем встроенную команду say в macOS
            cmd = f'say -r 150 "{text}"'
            subprocess.run(cmd, shell=True, check=False, timeout=30)
            return True
        except Exception as e:
            console.print(f"[yellow]⚠️ Ошибка TTS: {e}[/]")
            return False
    
    @staticmethod
    def listen(timeout: int = 10) -> Optional[str]:
        """Слушает микрофон используя встроенный Speech Recognition"""
        try:
            # Используем встроенный SpeechRecognizer через Python
            import speech_recognition as sr
            
            recognizer = sr.Recognizer()
            
            # Настраиваем параметры слушания
            recognizer.dynamic_energy_threshold = True
            recognizer.energy_threshold = 4000
            
            with sr.Microphone() as source:
                # Адаптируемся к окружению
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                console.print("[cyan]🎤 Слушаю...[/]", end="", flush=True)
                
                try:
                    # Слушаем с таймаутом
                    audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                    console.print(" ✓")
                    
                    # Распознаем речь (используем Google если нет интернета - работает оффлайн частично)
                    try:
                        text = recognizer.recognize_google(audio, language='ru-RU')
                        return text
                    except sr.UnknownValueError:
                        console.print("[yellow]❌ Не понял, повтори[/]")
                        return None
                    except sr.RequestError:
                        # Если нет интернета, пробуем Sphinx (оффлайн)
                        try:
                            text = recognizer.recognize_sphinx(audio, language='ru_RU')
                            return text
                        except:
                            console.print("[yellow]❌ Не смогу распознать без интернета[/]")
                            return None
                
                except sr.WaitTimeoutError:
                    console.print("[yellow]⏱️ Превышен таймаут[/]")
                    return None
        
        except Exception as e:
            console.print(f"[red]❌ Ошибка микрофона: {e}[/]")
            return None

def main():
    console.clear()
    
    console.print(Panel(
        "[bold cyan]🎤 AVI - ГОЛОСОВОЙ ПОМОЩНИК (macOS) 🎤[/]\n"
        "[dim]Встроенное распознавание речи и синтез[/]",
        border_style="cyan",
        padding=(1, 2)
    ))
    print()
    
    console.print("[bold yellow]⏳ Инициализация...[/]")
    time.sleep(0.5)
    
    try:
        # Проверяем доступность микрофона
        console.print("[blue]🔍 Проверка микрофона...[/]")
        try:
            import speech_recognition as sr
            with sr.Microphone() as source:
                console.print("[green]✅ Микрофон найден![/]\n")
        except Exception as e:
            console.print(f"[red]❌ Микрофон не найден: {e}[/]")
            console.print("[yellow]Проверьте:[/]")
            console.print("  • Микрофон подключен")
            console.print("  • Разрешение на доступ выдано")
            sys.exit(1)
        
        # Загружаем настройки помощника
        settings = load_settings()
        assistant = AssistantOrchestrator(settings)
        assistant.start_background_sync()
        
        # Приветствие
        greeting = "Привет! Я Ави, твой голосовой помощник. Говори свои вопросы и я отвечу."
        console.print(f"[bold green]🤖 Ассистент:[/] {greeting}\n")
        
        # Озвучиваем приветствие
        console.print("[cyan]🔊 Озвучивание...[/]")
        MacOSSpeech.speak(greeting)
        console.print()
        
        request_count = 0
        
        while True:
            try:
                request_count += 1
                console.print(f"[bold cyan]Запрос #{request_count}:[/]")
                
                # Слушаем голос
                heard = MacOSSpeech.listen(timeout=10)
                
                if not heard:
                    time.sleep(0.5)
                    continue
                
                # Показываем услышанное
                console.print(f"[magenta]📣 Ты:[/] {heard}\n")
                
                # Обрабатываем запрос
                console.print("[blue]⏳ Обработка...[/]")
                answer = assistant.handle(heard)
                
                # Показываем ответ
                console.print(f"[bold green]🤖 Ассистент:[/] {answer}\n")
                
                # Озвучиваем ответ (в отдельном потоке, чтобы не блокировать)
                console.print("[cyan]🔊 Озвучивание ответа...[/]")
                MacOSSpeech.speak(answer)
                console.print()
                
            except KeyboardInterrupt:
                console.print("\n[yellow]⏹️ Остановка...[/]")
                bye_msg = "До встречи! Спасибо что используешь меня."
                MacOSSpeech.speak(bye_msg)
                break
            
            except Exception as e:
                console.print(f"[red]❌ Ошибка: {e}[/]\n")
                try:
                    MacOSSpeech.speak("Произошла ошибка. Повтори.")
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
