#!/usr/bin/env python3
"""
AVI - Полноценный голосовой помощник
✅ Слышит голос и распознаёт речь
✅ Отличает владельца по голосу и текстовому профилю
✅ Поддерживает полную беседу с контекстом
✅ Запомнит личные данные о вас
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from avi_advanced import MacOSVoiceAssistant
from voice_input import get_voice_input
from rich.console import Console
import time

console = Console()

class VoiceEnabledAssistant(MacOSVoiceAssistant):
    """Расширенная версия с голосовым вводом"""
    
    def __init__(self):
        super().__init__()
        self.voice_input_enabled = True
    
    def get_voice_or_text_input(self) -> str:
        """Получает ввод с голоса или с клавиатуры"""
        if not self.voice_input_enabled:
            return self.console.input("[magenta]📝 Ты:[/] ").strip()
        
        self.console.print("[bold cyan]🎤 Слушаю (или напиши вручную)...[/]")
        
        # Пытаемся получить голос
        voice_text = get_voice_input()
        
        if voice_text:
            self.console.print(f"[green]✅ Услышано:[/] {voice_text}\n")
            return voice_text
        else:
            # Fallback на текстовый ввод
            self.console.print("[yellow]📝 Голос недоступен - введи текст:[/]")
            return self.console.input("[magenta]🖍️ Ты:[/] ").strip()
    
    def initialize(self):
        """Переопределяем инициализацию"""
        super().initialize()
        
        # Проверяем доступность голоса
        from voice_input import MacOSVoiceInput
        if MacOSVoiceInput.has_dictation():
            self.console.print("[green]✅ Встроенная диктовка доступна[/]\n")
        else:
            self.console.print("[yellow]⚠️ Диктовка недоступна - буду использовать текст[/]\n")
        
        return True
    
    def run(self):
        """Основной цикл с голосовым вводом"""
        if not self.initialize():
            return
        
        request_count = 0
        
        while True:
            try:
                request_count += 1
                
                # Получаем ввод с голоса или клавиатуры
                user_input = self.get_voice_or_text_input()
                
                if not user_input:
                    continue
                
                # Обработка команд
                if user_input.lower() in [":quit", ":exit", "выход", "стоп"]:
                    self.console.print("[yellow]👋 До встречи![/]")
                    self.speak("До встречи! Приятно было общаться.")
                    self.save_conversation()
                    break
                
                if user_input.lower() == ":voice":
                    self.voice_input_enabled = not self.voice_input_enabled
                    status = "включён" if self.voice_input_enabled else "отключён"
                    self.console.print(f"[cyan]✅ Голосовой ввод {status}[/]\n")
                    self.speak(f"Голосовой ввод {status}")
                    continue
                
                if user_input.lower() == ":history":
                    self.show_history()
                    continue
                
                if user_input.lower() == ":status":
                    self.show_status()
                    continue
                
                if user_input.lower() == ":clear":
                    self.conversation.history = []
                    self.console.print("[yellow]✅ История очищена[/]\n")
                    continue
                
                if user_input.lower().startswith(":name "):
                    new_name = user_input.replace(":name ", "").strip()
                    self.current_owner = new_name
                    self.conversation.owner_name = new_name
                    self.console.print(f"[cyan]✅ Теперь я знаю, что ты {new_name}[/]\n")
                    self.speak(f"Хорошо, буду знать, что ты {new_name}")
                    continue
                
                if user_input.lower() == ":help":
                    self.console.print("""
[bold cyan]🎤 ГОЛОСОВОЙ ПОМОЩНИК - КОМАНДЫ:[/]
                    
[bold]Базовые:[/]
  :voice   - включить/отключить голосовой ввод
  :name    - указать своё имя
  :history - показать историю беседы
  :status  - статус системы
  :clear   - очистить историю
  :quit    - выход

[bold]Примеры:[/]
  Просто говори или пиши свои вопросы
  Помощник будет помнить наш диалог
  Может рассказать о тебе и твоих интересах
                    """)
                    continue
                
                # Определяем владельца
                identified = self.identify_owner(user_input)
                if identified != self.current_owner:
                    self.current_owner = identified
                    self.conversation.owner_name = identified
                
                # Показываем услышанное
                self.console.print(f"[magenta]📣 Понял:[/] {user_input}\n")
                
                # Обрабатываем с контекстом
                self.console.print("[blue]⏳ Думаю...[/]")
                answer = self.get_context_response(user_input)
                
                # Показываем ответ
                self.console.print(f"[bold green]🤖 Я:[/] {answer}\n")
                
                # Сохраняем в историю
                self.conversation.add_exchange(user_input, answer)
                self.save_conversation()
                
                # Озвучиваем
                self.console.print("[cyan]🔊 Говорю...[/]")
                self.speak(answer)
                self.console.print()
                
            except KeyboardInterrupt:
                self.console.print("\n[yellow]⏹️ Выключаюсь...[/]")
                try:
                    self.speak("До свидания!")
                except:
                    pass
                self.save_conversation()
                break
            
            except Exception as e:
                self.console.print(f"[red]❌ Ошибка: {e}[/]\n")
                try:
                    self.speak("Произошла ошибка. Повтори.")
                except:
                    pass
                time.sleep(1)
        
        try:
            self.assistant.stop()
        except:
            pass
        self.console.print("[bold green]✅ До встречи!\n[/]")

def main():
    assistant = VoiceEnabledAssistant()
    assistant.run()

if __name__ == "__main__":
    main()
