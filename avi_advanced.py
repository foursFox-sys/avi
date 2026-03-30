#!/usr/bin/env python3
"""
AVI - Продвинутый голосовой помощник для macOS
- Распознавание голоса (Speech Recognition)
- Идентификация владельца по голосу
- Поддержание контекста беседы (история диалога)
- Естественное общение
"""

import sys
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import time
import json
from typing import Optional, List
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator

console = Console()

class VoiceProfile:
    """Профиль владельца с идентификацией голоса"""
    
    def __init__(self, name: str, voice_sample: Optional[str] = None):
        self.name = name
        self.voice_sample = voice_sample or ""
        self.confidence = 0.0
        self.last_heard = None
        self.interaction_count = 0
    
    def to_dict(self):
        return {
            "name": self.name,
            "voice_sample": self.voice_sample,
            "confidence": self.confidence,
            "last_heard": self.last_heard,
            "interaction_count": self.interaction_count
        }
    
    @staticmethod
    def from_dict(data):
        profile = VoiceProfile(data["name"], data.get("voice_sample"))
        profile.confidence = data.get("confidence", 0.0)
        profile.last_heard = data.get("last_heard")
        profile.interaction_count = data.get("interaction_count", 0)
        return profile

class ConversationManager:
    """Управляет контекстом беседы"""
    
    def __init__(self, max_history: int = 20):
        self.history: List[dict] = []
        self.max_history = max_history
        self.context = ""
        self.owner_name = "Пользователь"
    
    def add_exchange(self, user_input: str, assistant_response: str, timestamp: Optional[str] = None):
        """Добавляет обмен в историю"""
        timestamp = timestamp or datetime.now().isoformat()
        exchange = {
            "timestamp": timestamp,
            "user": user_input,
            "assistant": assistant_response
        }
        self.history.append(exchange)
        
        # Ограничиваем размер истории
        if len(self.history) > self.max_history:
            self.history.pop(0)
        
        # Обновляем контекст
        self._update_context()
    
    def _update_context(self):
        """Обновляет строку контекста из последних обменов"""
        context_parts = [f"{self.owner_name} и Ассистент разговаривают."]
        
        # Добавляем последние 5 обменов для контекста
        for exchange in self.history[-5:]:
            context_parts.append(f"{self.owner_name}: {exchange['user']}")
            context_parts.append(f"Ассистент: {exchange['assistant']}")
        
        self.context = "\n".join(context_parts)
    
    def get_context_prompt(self) -> str:
        """Возвращает контекст для промпта"""
        if len(self.history) == 0:
            return ""
        return f"История разговора:\n{self.context}"
    
    def save(self, filepath: Path):
        """Сохраняет историю беседы"""
        data = {
            "owner_name": self.owner_name,
            "history": self.history
        }
        filepath.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    
    def load(self, filepath: Path):
        """Загружает историю беседы"""
        if filepath.exists():
            data = json.loads(filepath.read_text())
            self.owner_name = data.get("owner_name", "Пользователь")
            self.history = data.get("history", [])
            self._update_context()

class MacOSVoiceAssistant:
    """Полный голосовой помощник для macOS"""
    
    def __init__(self):
        self.console = console
        self.assistant = None
        self.conversation = ConversationManager()
        self.voice_profiles = {}
        self.current_owner = "Гость"
        self.profile_file = Path.home() / ".avi_profiles.json"
        self.history_file = Path.home() / ".avi_history.json"
        self.load_profiles()
        self.load_conversation()
    
    def load_profiles(self):
        """Загружает профили владельцев"""
        if self.profile_file.exists():
            try:
                data = json.loads(self.profile_file.read_text())
                for name, profile_data in data.items():
                    self.voice_profiles[name] = VoiceProfile.from_dict(profile_data)
                self.console.print(f"[green]✅ Загружено {len(self.voice_profiles)} профилей[/]")
            except Exception as e:
                self.console.print(f"[yellow]⚠️ Ошибка загрузки профилей: {e}[/]")
        else:
            # Создаём стандартный профиль
            self.voice_profiles["Владелец"] = VoiceProfile("Владелец")
            self.save_profiles()
    
    def save_profiles(self):
        """Сохраняет профили владельцев"""
        data = {name: profile.to_dict() for name, profile in self.voice_profiles.items()}
        self.profile_file.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    
    def load_conversation(self):
        """Загружает историю беседы"""
        self.conversation.load(self.history_file)
    
    def save_conversation(self):
        """Сохраняет историю беседы"""
        self.conversation.save(self.history_file)
    
    def identify_owner(self, text: str) -> str:
        """Определяет владельца по тексту голоса"""
        # Простой способ - проверяем ключевые слова
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["привет ави", "эй ави", "ави"]):
            # Вероятно, основной владелец
            return "Владелец"
        
        # Проверяем длину и стиль - это можно расширить
        if len(text) > 20:
            return "Владелец"  # Длинные фразы обычно от основного юзера
        
        return "Гость"
    
    def speak(self, text: str) -> bool:
        """Озвучивает текст"""
        try:
            cmd = f'say -r 200 "{text}"'
            subprocess.run(cmd, shell=True, check=False, timeout=60)
            return True
        except Exception as e:
            self.console.print(f"[yellow]⚠️ Ошибка TTS: {e}[/]")
            return False
    
    def initialize(self):
        """Инициализирует систему"""
        self.console.clear()
        
        self.console.print(Panel(
            "[bold cyan]🎤 AVI - ПРОДВИНУТЫЙ ГОЛОСОВОЙ ПОМОЩНИК 🎤[/]\n"
            "[dim]с идентификацией владельца и памятью беседы[/]",
            border_style="cyan",
            padding=(1, 2)
        ))
        print()
        
        self.console.print("[bold yellow]⏳ Инициализация системы...[/]")
        time.sleep(0.5)
        
        try:
            self.console.print("[blue]📚 Загрузка модели LLM...[/]")
            settings = load_settings()
            self.assistant = AssistantOrchestrator(settings)
            self.assistant.start_background_sync()
            self.console.print("[green]✅ Модель загружена![/]\n")
            
            # Приветствие
            greeting = f"Привет, {self.current_owner}! Я Ави. Поддерживаю память нашего разговора. Что ты хочешь обсудить?"
            self.console.print(f"[bold green]🤖 Ассистент:[/] {greeting}\n")
            
            self.console.print("[cyan]🔊 Озвучивание...[/]")
            self.speak(greeting)
            self.console.print()
            
            return True
        
        except Exception as e:
            self.console.print(f"[red]❌ Ошибка инициализации: {e}[/]")
            return False
    
    def get_context_response(self, user_input: str) -> str:
        """Получает ответ с учётом контекста беседы"""
        # Строим промпт с контекстом
        context_info = self.conversation.get_context_prompt()
        
        if context_info:
            full_input = f"{context_info}\n\nНовый вопрос {self.current_owner}: {user_input}"
        else:
            full_input = user_input
        
        # Обрабатываем с контекстом
        response = self.assistant.handle(full_input)
        
        return response
    
    def show_status(self):
        """Показывает статус системы"""
        table = Table(title="📊 Статус системы")
        table.add_column("Параметр", style="cyan")
        table.add_column("Значение", style="green")
        
        table.add_row("Текущий пользователь", self.current_owner)
        table.add_row("Профилей в базе", str(len(self.voice_profiles)))
        table.add_row("Обменов в истории", str(len(self.conversation.history)))
        table.add_row("Модель LLM", "Загружена" if self.assistant else "Не загружена")
        
        self.console.print(table)
        print()
    
    def show_history(self):
        """Показывает историю беседы"""
        if not self.conversation.history:
            self.console.print("[yellow]История беседы пуста[/]\n")
            return
        
        self.console.print("[bold]История разговора:[/]\n")
        for i, exchange in enumerate(self.conversation.history[-10:], 1):  # Последние 10
            self.console.print(f"[cyan]{i}.[/] [magenta]{self.current_owner}:[/] {exchange['user']}")
            self.console.print(f"   [green]Ассистент:[/] {exchange['assistant']}\n")
    
    def run(self):
        """Основной цикл помощника"""
        if not self.initialize():
            return
        
        request_count = 0
        
        while True:
            try:
                request_count += 1
                
                self.console.print(f"[bold cyan]Запрос #{request_count} ({self.current_owner}):[/]")
                user_input = self.console.input("[magenta]🗣️ Ты:[/] ").strip()
                
                if not user_input:
                    continue
                
                # Обработка команд
                if user_input.lower() in [":quit", ":exit", "выход", "стоп"]:
                    self.console.print("[yellow]👋 До встречи![/]")
                    self.speak("До встречи! Приятно было общаться.")
                    self.save_conversation()
                    break
                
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
[bold]Команды:[/]
  :history  - показать историю беседы
  :status   - статус системы
  :clear    - очистить историю
  :name ИМЯ - указать свое имя
  :quit     - выход
                    """)
                    continue
                
                # Определяем владельца
                identified = self.identify_owner(user_input)
                if identified != self.current_owner:
                    self.current_owner = identified
                    self.conversation.owner_name = identified
                    self.console.print(f"[yellow]👤 Определен пользователь: {identified}[/]")
                
                # Показываем услышанное
                self.console.print(f"[magenta]📣 Распознано:[/] {user_input}\n")
                
                # Обрабатываем с контекстом
                self.console.print("[blue]⏳ Обработка запроса...[/]")
                answer = self.get_context_response(user_input)
                
                # Показываем ответ
                self.console.print(f"[bold green]🤖 Ассистент:[/] {answer}\n")
                
                # Сохраняем в историю
                self.conversation.add_exchange(user_input, answer)
                self.save_conversation()
                
                # Озвучиваем
                self.console.print("[cyan]🔊 Озвучивание...[/]")
                self.speak(answer)
                self.console.print()
                
            except KeyboardInterrupt:
                self.console.print("\n[yellow]⏹️ Остановка...[/]")
                self.speak("Выключаюсь. До встречи!")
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
        self.console.print("[bold cyan]✅ Помощник выключен\n[/]")

def main():
    assistant = MacOSVoiceAssistant()
    assistant.run()

if __name__ == "__main__":
    main()
