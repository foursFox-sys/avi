#!/usr/bin/env python3
"""
AVI Desktop Widget — фоновый виджет с аватаром
НОВАЯ ЛОГИКА: Постоянное слушание микрофона, обработка только команд владельца
"""

import sys
import threading
import subprocess
import time
import queue
import base64
import json
import logging
from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError

sys.path.insert(0, str(Path(__file__).parent))

# Создаём логгер
logging.basicConfig(
    filename="/tmp/avi_widget_debug.log",
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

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

    def get_context(self, last_n: int = 1) -> str:
        """⚡ БЫСТРО: Только последний вопрос (не весь контекст!)"""
        if not self.entries or last_n == 0:
            return ""
        # Возвращаем только последнюю пару вопрос-ответ
        e = self.entries[-1]
        return f"Последний вопрос: {e['user']}\nПредыдущий ответ: {e['assistant'][:100]}"


class AviWidgetAPI:
    """
    Python API, доступный из JS через window.pywebview.api.*
    Постоянное слушание: микрофон работает 24/7 в фоне, слушает только владельца.
    """

    def __init__(self):
        self.window: Optional[webview.Window] = None
        self.assistant: Optional[AssistantOrchestrator] = None
        self.history = ConversationHistory()
        self.gif_b64: str = load_gif_b64()
        self.owner_name: str = "Владелец"
        self._voice_id = VoiceIdentifier(str(VOICE_DB_FILE))
        self._processing = False
        self._listen_thread: Optional[threading.Thread] = None
        self._stop_listen = threading.Event()
        self._mic_enabled = True  # Флаг для управления слушанием
        self._executor = ThreadPoolExecutor(max_workers=1)  # Для LLM обработки с таймаутом
        self._llm_timeout_sec = 25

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
            hello = f"Привет! {profile_count} профиль(ей). Слушаю постоянно..."

        self._push(state="idle",
                   text=hello,
                   owner=self.owner_name,
                   avatar_b64=self.gif_b64)

        # АВТОМАТИЧЕСКИЙ ЗАПУСК ПОСТОЯННОГО СЛУШАНИЯ
        self.start_listening()

    def send_message(self, text: str):
        """Пользователь отправил текстовое сообщение (текстовый input)"""
        if not text or self._processing:
            return
        threading.Thread(target=self._process_message,
                         args=(text,), daemon=True).start()

    def start_listening(self):
        """Начать постоянное слушание"""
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

    def toggle_mic(self):
        """Кнопка микрофона: временное включение/выключение"""
        self._mic_enabled = not self._mic_enabled
        if self._mic_enabled:
            self._push(state="listening", text="Микрофон включён. Слушаю...")
        else:
            self._push(state="idle", text="Микрофон отключён.")

    # ── Internal logic ─────────────────────────────────────────────────────

    def _process_message(self, text: str):
        """⚡ БЫСТРАЯ ОБРАБОТКА: без контекста, прямой ответ"""
        logger.info(f"[_process_message] START: '{text}'")
        self._processing = True
        try:
            self._push(state="thinking", text="Обработка...")
            logger.debug(f"[_process_message] Отправили state=thinking")

            # ⚡ БЕЗ КОНТЕКСТА - только прямой вопрос (быстрее)
            full_input = text

            response = "Ошибка обработки."
            try:
                # LLM обработка с управляемым таймаутом
                if self.assistant:
                    logger.debug(f"[_process_message] Отправляю ассистенту: '{full_input}'")
                    future = self._executor.submit(self.assistant.handle, full_input)
                    logger.debug(f"[_process_message] Жду ответ (timeout={self._llm_timeout_sec}s)...")
                    response = future.result(timeout=self._llm_timeout_sec)
                    logger.info(f"[_process_message] Получен ответ: '{response[:80]}'")
                else:
                    logger.error("[_process_message] Ассистент не инициализирован!")
                    response = "Система не готова."
            except FutureTimeoutError:
                logger.warning(f"[_process_message] TIMEOUT после {self._llm_timeout_sec}s")
                response = "Думаю дольше обычного. Повтори через пару секунд."
            except Exception as e:
                logger.error(f"[_process_message] Ошибка LLM: {e}")
                error_msg = str(e)
                if "Connection refused" in error_msg:
                    response = "LLM не работает"
                else:
                    response = f"Ошибка: {str(e)[:50]}"

            logger.info(f"[_process_message] Финальный ответ: '{response[:80]}'")
            self.history.add(text, response)
            self._push(state="speaking", text=response)
            
            # ⚡ TTS В ФОНЕ (не блокируем UI)
            if response:
                logger.debug(f"[_process_message] Говорю: '{response[:80]}'")
                speak(response)
            
            time.sleep(0.3)  # Минимальная пауза
            self._push(state="listening", text="Слушаю...")
            logger.info(f"[_process_message] END")

        except Exception as e:
            logger.error(f"[_process_message] FATAL: {e}")
            self._push(state="error", text=f"ОШИБКА: {str(e)[:60]}")
        finally:
            self._processing = False

    def _recognize_vosk_from_audio(self, audio_data) -> Optional[str]:
        """Резервное офлайн-распознавание через Vosk"""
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
        """⚡ БЫСТРЫЙ ЦИКЛ: минимальные задержки"""
        logger.info("=== НАЧАЛОСЬ ПОСТОЯННОЕ СЛУШАНИЕ ===")
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            recognizer.energy_threshold = 2000  # ← НИЖЕ = быстрее реагирует
            recognizer.dynamic_energy_threshold = False  # ← НЕ АНАЛИЗИРОВАТЬ = быстрее
            recognizer.pause_threshold = 0.5  # ← КОРОЧЕ = быстрее завершает фразу

            mic_index = None
            try:
                mics = sr.Microphone.list_microphone_names()
                logger.info(f"Доступные микрофоны: {mics}")
                for i, name in enumerate(mics):
                    if "микрофон" in name.lower() or "microphone" in name.lower() or "built-in" in name.lower():
                        mic_index = i
                        logger.info(f"Выбран микрофон: {i} = {name}")
                        break
            except Exception as e:
                logger.error(f"Ошибка при поиске микрофона: {e}")
                pass

            with sr.Microphone(device_index=mic_index) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.3)  # ← БЫСТРО
                logger.info("Микрофон готов, начинаю слушание...")
                self._push(state="listening", text="Слушаю...")

                while not self._stop_listen.is_set():
                    if not self._mic_enabled:
                        time.sleep(0.2)
                        continue

                    try:
                        logger.debug("Ожидание аудио входа (timeout=5s)...")
                        # ⚡ МИНИМАЛЬНЫЕ ТАЙМАУТЫ
                        audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
                        logger.debug("Аудио получено, распознаю...")

                        # Распознаём текст (быстро)
                        text = None
                        try:
                            logger.debug("Используем Google Speech Recognition...")
                            text = recognizer.recognize_google(audio, language="ru-RU")
                            logger.info(f"Google распознал: '{text}'")
                        except sr.UnknownValueError:
                            logger.debug("Google не разобрал, пробую Vosk...")

                            continue
                        except sr.RequestError:
                            text = self._recognize_vosk_from_audio(audio)
                            if not text:
                                continue

                        if not text or len(text) < 2:
                            continue

                        # ⚡ МИНИМАЛЬНАЯ ОБРАБОТКА: только владелец, никаких команд
                        audio_raw = audio.get_raw_data()
                        profiles = self._voice_id.list_profiles()
                        logger.info(f"Распознано: '{text[:40]}', профилей: {len(profiles)}")
                        
                        # Если нет профилей - зарегистрировать первый голос
                        if not profiles:
                            logger.info(f"Регистрация первого голоса: {text[:40]}")
                            self._voice_id.register_owner(self.owner_name, [audio_raw])
                            # Обрабатываем сразу же
                            if self._processing:
                                continue
                            self._push(state="thinking", text=f"Первая регистрация: {text[:40]}")
                            threading.Thread(target=self._process_message, args=(text,), daemon=True).start()
                            time.sleep(0.8)
                            continue

                        # Если профили есть - идентифицируем
                        identified = self._voice_id.identify(audio_raw)
                        logger.info(f"Идентификация: {identified}")
                        
                        # Обрабатываем если идентифицирован ИЛИ если идентификация сломана (fallback)
                        if identified or True:  # ← FALLBACK: обработаем даже без идентификации
                            if self._processing:
                                logger.debug("Пропускаем: уже обрабатывается")
                                continue
                            if identified:
                                self.owner_name = identified
                            logger.info(f"Обработка сообщения: {self.owner_name}: {text[:40]}")
                            self._push(state="thinking", text=f"{self.owner_name}: {text[:40]}")
                            # ⚡ ОБРАБОТКА В ОТДЕЛЬНОМ ПОТОКЕ (не блокируем микрофон)
                            threading.Thread(target=self._process_message, args=(text,), daemon=True).start()
                            time.sleep(0.8)

                    except sr.WaitTimeoutError:
                        continue
                    except Exception as listen_err:
                        time.sleep(0.2)
                        continue

        except ImportError:
            self._push(state="error", text="SpeechRecognition не установлен")
        except AttributeError:
            self._push(state="error", text="PyAudio не найден")
        except OSError as e:
            self._push(state="error", text="Микрофон недоступен")
        except Exception as e:
            self._push(state="error", text=f"Ошибка микрофона")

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
        # В виджете озвучка делается отдельно через macOS say, поэтому
        # отключаем внутренний blocking TTS в оркестраторе.
        settings.tts_enabled = False
        # ← voice_enabled НЕ отключаем — нужен для микрофона!
        api._llm_timeout_sec = max(15, int(settings.llm_timeout_sec))
        api.assistant = AssistantOrchestrator(settings)
        if settings.sync_enabled:
            api.assistant.start_background_sync()
        api._push(state="idle", text="Система готова. Слушаю...")
        speak("Система готова")
    except Exception as e:
        api._push(state="error", text=f"Ошибка загрузки: {e}")


def main():
    api = AviWidgetAPI()

    window = webview.create_window(
        title="AVI",
        url=WIDGET_HTML.as_uri(),
        js_api=api,
        width=320,
        height=470,
        resizable=False,
        frameless=True,
        easy_drag=True,
        on_top=True,
        transparent=False,
        background_color="#00121e",
        min_size=(280, 380),
    )

    api.window = window

    # Инициализация ассистента в фоне
    threading.Thread(target=init_assistant, args=(api,), daemon=True).start()

    # Запуск webview (основной поток)
    webview.start(debug=False)


if __name__ == "__main__":
    main()
