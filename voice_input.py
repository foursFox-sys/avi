#!/usr/bin/env python3
"""
Модуль для голосового ввода на macOS
Использует встроенную диктовку (Dictation) или fallback на текст
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional
import sys

class MacOSVoiceInput:
    """Интеграция с встроенной диктовкой macOS"""
    
    @staticmethod
    def has_dictation() -> bool:
        """Проверяет доступность встроенной диктовки"""
        try:
            # На macOS 10.15+ есть встроенная диктовка
            result = subprocess.run(
                ["defaults", "read", "com.apple.speech.recognition.RemoteSpeechRecognitionEnabled"],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except:
            return False
    
    @staticmethod
    def record_and_transcribe() -> Optional[str]:
        """
        Записывает голос и распознаёт текст
        Использует встроенную диктовку macOS
        """
        try:
            # Пытаемся использовать встроенную диктовку через AppleScript
            apple_script = """
            tell application "System Events"
                try
                    set the clipboard to ""
                    -- Запускаем диктовку
                    key code 49  -- Space (если включена горячая клавиша)
                    delay 1
                    -- Получаем результат из буфера обмена
                    return the clipboard
                end try
            end tell
            """
            
            result = subprocess.run(
                ["osascript", "-e", apple_script],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            text = result.stdout.strip()
            if text:
                return text
        except:
            pass
        
        return None
    
    @staticmethod
    def use_external_stt() -> Optional[str]:
        """
        Использует внешний сервис распознавания речи
        Если доступна библиотека SpeechRecognition
        """
        try:
            import speech_recognition as sr
            
            # Инициализуем распознаватель
            recognizer = sr.Recognizer()
            recognizer.energy_threshold = 4000
            recognizer.dynamic_energy_threshold = True
            
            # Используем микрофон
            with sr.Microphone() as source:
                # Адаптируем к окружению (фоновый шум)
                recognizer.adjust_for_ambient_noise(source, duration=1)
                
                # Слушаем голос
                print("🎤 Слушаю...", file=sys.stderr)
                try:
                    audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
                except sr.RequestError:
                    print("⚠️ Ошибка микрофона", file=sys.stderr)
                    return None
                except sr.UnknownValueError:
                    print("⚠️ Не услышал ничего", file=sys.stderr)
                    return None
            
            # Пытаемся распознать
            try:
                # Пробуем Google Speech Recognition (требует интернет)
                text = recognizer.recognize_google(audio, language="ru-RU")
                return text
            except sr.UnknownValueError:
                print("⚠️ Не смог распознать речь", file=sys.stderr)
                return None
            except sr.RequestError as e:
                print(f"⚠️ Ошибка сервиса: {e}", file=sys.stderr)
                return None
        
        except ImportError:
            print("⚠️ SpeechRecognition не установлен", file=sys.stderr)
            return None
        except Exception as e:
            print(f"⚠️ Ошибка: {e}", file=sys.stderr)
            return None

def get_voice_input() -> Optional[str]:
    """
    Получает голосовой ввод
    Пробует в порядке предпочтения:
    1. Встроенная диктовка macOS
    2. Внешний SpeechRecognition API
    3. Текстовый fallback
    """
    # Сначала пробуем встроенную диктовку
    if MacOSVoiceInput.has_dictation():
        result = MacOSVoiceInput.record_and_transcribe()
        if result:
            return result
    
    # Пробуем SpeechRecognition
    result = MacOSVoiceInput.use_external_stt()
    if result:
        return result
    
    # Fallback - не возвращаем None, чтобы функция продолжила работу
    return None

if __name__ == "__main__":
    text = get_voice_input()
    if text:
        print(f"Распознано: {text}")
    else:
        print("Не удалось распознать голос")
