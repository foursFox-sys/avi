#!/usr/bin/env python3
"""
AVI Desktop Widget — фоновый виджет с аватаром
Запускается через pywebview (WKWebView, нативный macOS)
+ голосовой помощник в фоне
"""

import sys
import threading
import subprocess
import time
import queue
import base64
import json
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).parent))

import webview

from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator
from src.local_ai_assistant.voice_id import VoiceIdentifier

BASE_DIR = Path(__file__).parent
GIF_PATH = BASE_DIR / "avatar_hologram_animated.gif"
WIDGET_HTML = BASE_DIR / "widget_ui" / "index.html"
HISTORY_FILE = Path.home() / ".avi_history.json"
VOICE_DB_FILE = BASE_DIR / "voice_profiles.json"


def speak(text: str) -> None:
    """TTS через встроенный macOS say"""
    try:
        clean = text.replace('"', "'").replace('\n', ' ')[:400]
        subprocess.Popen(['say', '-r', '200', clean],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
    except Exception:
        pass


def load_gif_b64() -> str:
    """Загружает анимированный GIF как base64"""
    try:
        if GIF_PATH.exists():
            return base64.b64encode(GIF_PATH.read_bytes()).decode()
    except Exception:
        pass
    return ""


class ConversationHistory:
    """Хранит историю диалога"""

    def __init__(self, max_entries: int = 30):
        self.entries = []
        self.max_entries = max_entries
        self._load()

    def _load(self):
        if HISTORY_FILE.exists():
            try:
                data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
                self.entries = data.get("history", [])
            except Exception:
                self.entries = []

    def _save(self):
        try:
            HISTORY_FILE.write_text(
                json.dumps({"history": self.entries}, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
        except Exception:
            pass

    def add(self, user_text: str, assistant_text: str):
        self.entries.append({"user": user_text, "assistant": assistant_text})
        if len(self.entries) > self.max_entries:
            self.entries.pop(0)
        self._save()

    def get_context(self, last_n: int = 6) -> str:
        if not self.entries:
            return ""
        parts = ["Предыдущий контекст разговора:"]
        for e in self.entries[-last_n:]:
            parts.append(f"Пользователь: {e['user']}")
            parts.append(f"Avi: {e['assistant']}")
        return "\n".join(parts)


class AviWidgetAPI:
    """
    Python API, доступный из JS через window.pywebview.api.*
    Все публичные методы доступны из JavaScript.
    """

    def __init__(self):
        self.window: Optional[webview.Window] = None
        self.assistant: Optional[AssistantOrchestrator] = None
        self.history = ConversationHistory()
        self.gif_b64: str = load_gif_b64()
        self.owner_name: str = "Владелец"
        # Держим объект приватным, чтобы pywebview не пытался сериализовать его внутренности.
        self._voice_id = VoiceIdentifier(str(VOICE_DB_FILE))
        self._processing = False
        self._listen_thread: Optional[threading.Thread] = None
        self._stop_listen = threading.Event()
        self._mic_enabled = False  # Флаг для временного отключения микрофона

        profiles = self._voice_id.list_profiles()
        if profiles:
            self.owner_name = profiles[0]

    # ── JS → Python calls ─────────────────────────────────────────────────

    def on_widget_ready(self):
        """Вызывается виджетом при загрузке"""
        profile_count = len(self._voice_id.list_profiles())
        if profile_count == 0:
            hello = "Привет! Я Ави. Скажи: 'Ави, запомни мой голос'. Слушаю постоянно..."
        else:
            hello = f"Привет! Профилей голоса: {profile_count}. Слушаю постоянно..."

        # Отправляем начальные данные
        self._push(state="idle",
                   text=hello,
                   owner=self.owner_name,
                   avatar_b64=self.gif_b64)
        
        # АВТОМАТИЧЕСКИЙ ЗАПУСК ПОСТОЯННОГО СЛУШАНИЯ
        self.start_listening()

    def send_message(self, text: str):
        """Пользователь отправил текстовое сообщение"""
        if not text or self._processing:
            return
        threading.Thread(target=self._process_message,
                         args=(text,), daemon=True).start()

    def start_listening(self):
        """Начать постоянное слушание (запускается автоматически)"""
        if self._listen_thread and self._listen_thread.is_alive():
            return
        self._stop_listen.clear()
        self._mic_enabled = True
        self._listen_thread = threading.Thread(
            target=self._voice_listen_loop, daemon=True)
        self._listen_thread.start()

    def stop_listening(self):
        """Остановить слушание"""
        self._mic_enabled = False
        self._stop_listen.set()

    # ── Internal logic ─────────────────────────────────────────────────────

    def _process_message(self, text: str):
        """Обрабатывает сообщение пользователя в фоне"""
        self._processing = True
        try:
            self._push(state="thinking", text="Думаю...")

            # Строим запрос с контекстом
            context = self.history.get_context()
            if context:
                full_input = f"{context}\n\nНовый вопрос: {text}"
            else:
                full_input = text

            # Запрашиваем у LLM
            try:
                response = self.assistant.handle(full_input) if self.assistant else "Ошибка: LLM не инициализирован."
            except Exception as e:
                response = f"Ошибка обработки: {e}"

            # Сохраняем в историю
            self.history.add(text, response)

            # Показываем ответ
            self._push(state="speaking", text=response)

            # Озвучиваем
            speak(response)

            # Возвращаемся в ожидание
            time.sleep(0.5)
            self._push(state="idle", text=response)

        finally:
            self._processing = False

    def _recognize_vosk_from_audio(self, audio_data) -> Optional[str]:
        """Резервное оффлайн-распознавание через Vosk, если Google STT недоступен."""
        try:
            from vosk import KaldiRecognizer
        except Exception:
            return None

        model = getattr(getattr(self.assistant, "speech", None), "_vosk_model", None)
        if model is None:
            return None

        try:
            sample_rate = int(getattr(audio_data, "sample_rate", 16000) or 16000)
            rec = KaldiRecognizer(model, sample_rate)
            rec.AcceptWaveform(audio_data.get_raw_data())
            result = json.loads(rec.FinalResult())
            text = (result.get("text") or "").strip()
            return text or None
        except Exception:
            return None

    def _voice_listen_loop(self):
        """Цикл голосового ввода в фоне"""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            recognizer.energy_threshold = 3000
            recognizer.dynamic_energy_threshold = True
            recognizer.pause_threshold = 0.8

            self._push(state="listening", text="Слушаю...")

            # Выбираем первый реальный микрофон (индекс 0 — MacBook Air)
            mic_index = None
            try:
                mics = sr.Microphone.list_microphone_names()
                for i, name in enumerate(mics):
                    if "микрофон" in name.lower() or "microphone" in name.lower() or "built-in" in name.lower():
                        mic_index = i
                        break
            except Exception:
                pass

            with sr.Microphone(device_index=mic_index) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.8)
                while not self._stop_listen.is_set():
                    try:
                        audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)

                        # Пробуем распознать
                        try:
                            text = recognizer.recognize_google(audio, language="ru-RU")
                            audio_raw = audio.get_raw_data()

                            lowered = text.strip().lower()
                            register_cmd = (
                                "запомни мой голос" in lowered
                                or "это мой голос" in lowered
                                or "зарегистрируй голос" in lowered
                            )

                            if register_cmd:
                                self._voice_id.register_owner(self.owner_name, [audio_raw])
                                self._push(
                                    state="speaking",
                                    text=f"Голос сохранен для профиля: {self.owner_name}",
                                    owner=self.owner_name,
                                    mic_reset=True,
                                )
                                speak(f"Голос сохранен для профиля {self.owner_name}")
                                self._stop_listen.set()
                                break

                            profiles = self._voice_id.list_profiles()
                            identified = self._voice_id.identify(audio_raw) if profiles else None

                            # Если профилей нет, первый распознанный голос регистрируем автоматически.
                            if not profiles:
                                self._voice_id.register_owner(self.owner_name, [audio_raw])
                                identified = self.owner_name

                            if identified is None:
                                self._push(
                                    state="error",
                                    text="Голос не распознан. Скажи: 'Ави, запомни мой голос'.",
                                    mic_reset=True,
                                )
                                self._stop_listen.set()
                                break

                            self.owner_name = identified
                            self._push(
                                state="thinking",
                                text=f"{identified}: {text}",
                                owner=identified,
                                mic_reset=True,
                            )
                            self._stop_listen.set()
                            # Обрабатываем сообщение в отдельном потоке, чтобы микрофон освободился
                            threading.Thread(target=self._process_message, args=(text,), daemon=True).start()
                            break
                        except sr.UnknownValueError:
                            self._push(state="listening", text="Не расслышал, повтори...")
                        except sr.RequestError:
                            text_vosk = self._recognize_vosk_from_audio(audio)
                            if text_vosk:
                                self._push(state="thinking", text=f"(offline) Услышал: {text_vosk}", mic_reset=True)
                                self._stop_listen.set()
                                # Обрабатываем в отдельном потоке
                                threading.Thread(target=self._process_message, args=(text_vosk,), daemon=True).start()
                                break
                            self._push(state="error", text="Ошибка распознавания (Google/Vosk)")
                            break
                    except sr.WaitTimeoutError:
                        if self._stop_listen.is_set():
                            break
                        continue

        except ImportError:
            self._push(state="error", text="SpeechRecognition не установлен. Запустите: pip install SpeechRecognition pyaudio")
        except AttributeError as e:
            self._push(state="error", text=f"Аудио-библиотека не найдена: {e}. Установи pyaudio в активное окружение.")
        except OSError as e:
            self._push(state="error", text=f"Ошибка микрофона: {e}. Проверь доступ в Системных настройках → Конфиденциальность → Микрофон")

        if not self._processing:
            self._push(state="idle", mic_reset=True)

    def _push(self, state: str = None, text: str = None,
              owner: str = None, avatar_b64: str = None,
              mic_reset: bool = False):
        """Обновляет состояние виджета через JS"""
        if not self.window:
            return
        payload = {}
        if state:
            payload["state"] = state
        if text is not None:
            payload["text"] = text
        if owner:
            payload["owner"] = owner
        if avatar_b64:
            payload["avatar_b64"] = avatar_b64
        if mic_reset:
            payload["mic_reset"] = True

        js_payload = json.dumps(payload, ensure_ascii=False)
        try:
            self.window.evaluate_js(f'updateState({js_payload})')
        except Exception:
            pass


def init_assistant(api: AviWidgetAPI):
    """Инициализирует LLM-ассистента в фоне"""
    try:
        settings = load_settings()
        api.assistant = AssistantOrchestrator(settings)
        api.assistant.start_background_sync()
        api._push(state="idle", text="Система загружена. Готов к общению!")
        speak("Привет! Я Ави. Чем могу помочь?")
    except Exception as e:
        api._push(state="error", text=f"Ошибка загрузки: {e}")


def main():
    api = AviWidgetAPI()

    # Создаём окно
    window = webview.create_window(
        title="AVI",
        url=WIDGET_HTML.as_uri(),   # file:// URI для локального HTML
        js_api=api,
        width=320,
        height=470,
        resizable=False,
        frameless=True,             # Без рамки ОС
        easy_drag=True,             # Перетаскивание за header
        on_top=True,                # Поверх всех окон
        transparent=False,
        background_color="#00121e",
        min_size=(280, 380),
    )

    api.window = window

    # Запускаем инициализацию ассистента в фоне
    threading.Thread(target=init_assistant, args=(api,), daemon=True).start()

    # Запускаем webview (блокирующий вызов, управляет главным потоком)
    webview.start(debug=False)


if __name__ == "__main__":
    main()
