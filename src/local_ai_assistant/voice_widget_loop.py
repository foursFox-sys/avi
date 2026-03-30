from __future__ import annotations

import json
import time
from queue import Queue, Empty

from .config import load_settings
from .orchestrator import AssistantOrchestrator
from .voice_id import VoiceIdentifier
from .widget_emotion import infer_emotion_from_answer, set_widget_emotion


def _listen_vosk_with_audio(assistant: AssistantOrchestrator, duration_sec: float = 6.0) -> tuple[str | None, bytes]:
    model = assistant.speech._vosk_model  # noqa: SLF001
    if model is None:
        return None, b""

    try:
        import sounddevice as sd
        from vosk import KaldiRecognizer
    except Exception:
        return None, b""

    samplerate = 16000
    recognizer = KaldiRecognizer(model, samplerate)
    chunks: Queue[bytes] = Queue()
    audio_parts: list[bytes] = []

    def callback(indata: bytes, frames: int, time_info: object, status: object) -> None:
        _ = frames, time_info, status
        chunk = bytes(indata)
        chunks.put(chunk)

    deadline = time.time() + duration_sec
    final_text = ""

    try:
        with sd.RawInputStream(
            samplerate=samplerate,
            blocksize=8000,
            dtype="int16",
            channels=1,
            callback=callback,
        ):
            while time.time() < deadline:
                try:
                    data = chunks.get(timeout=0.5)
                except Empty:
                    continue
                audio_parts.append(data)
                if recognizer.AcceptWaveform(data):
                    payload = json.loads(recognizer.Result())
                    final_text = (payload.get("text") or "").strip() or final_text

            payload = json.loads(recognizer.FinalResult())
            final_text = (payload.get("text") or "").strip() or final_text
    except Exception:
        return None, b""

    return (final_text or None), b"".join(audio_parts)


def _extract_after_wake_word(text: str) -> str | None:
    lowered = text.strip().lower()
    for wake in ("ави", "avi"):
        if lowered == wake:
            return ""
        if lowered.startswith(wake):
            return lowered[len(wake) :].lstrip(" ,.:;!?")
    return None


def main() -> None:
    settings = load_settings()
    # Жестко русский режим для voice-only сценария.
    settings.stt_language = "ru-RU"
    settings.stt_backend = "vosk"
    settings.voice_enabled = True

    assistant = AssistantOrchestrator(settings)
    voice_id = VoiceIdentifier()

    print("🎤 Полноценная голосовая система Ави запущена.")
    print("⏰ Wake word: 'Ави'")
    
    profiles = voice_id.list_profiles()
    if profiles:
        print(f"✓ Зарегистрировано пользователей: {', '.join(profiles)}")
    else:
        print("⚠ Нет зарегистрированных пользователей.")
        print("   Скажите: 'Ави, запомни мой голос' для регистрации")
    
    # Счётчик для автоматической регистрации при наличии нескольких попыток
    unregistered_attempts = 0
    auto_register_threshold = 3  # После 3 попыток автоматически регистрируем
    first_audio_samples = []

    try:
        while True:
            set_widget_emotion("listening")
            heard, audio_bytes = _listen_vosk_with_audio(assistant, duration_sec=6.5)
            if not heard:
                continue

            command = _extract_after_wake_word(heard)
            if command is None:
                continue

            if command == "":
                set_widget_emotion("speaking")
                assistant.speech.speak("Да, я Ави. Говори запрос на русском.")
                set_widget_emotion("listening")
                continue

            # Явная регистрация голоса владельца через команду.
            if "запомни мой голос" in command or "это мой голос" in command or "зарегистрируй" in command:
                if audio_bytes:
                    # Собираем примеры для повышения точности идентификации
                    set_widget_emotion("excited")
                    assistant.speech.speak("Произнеси несколько фраз для тренировки голоса.")
                    time.sleep(1)
                    
                    samples = [audio_bytes]
                    for i in range(2):
                        set_widget_emotion("listening")
                        heard2, audio_bytes2 = _listen_vosk_with_audio(assistant, duration_sec=6.5)
                        if audio_bytes2:
                            samples.append(audio_bytes2)
                        if i == 0:
                            assistant.speech.speak("Хорошо, скажи ещё что нибудь.")
                            time.sleep(0.5)
                    
                    owner_name = "Owner"
                    msg = voice_id.register_owner(owner_name, samples)
                    set_widget_emotion("happy")
                    assistant.speech.speak(msg)
                    print(f"✓ Голос зарегистрирован: {owner_name} ({len(samples)} примеров)")
                else:
                    set_widget_emotion("concerned")
                    assistant.speech.speak("Не удалось получить аудио для регистрации.")
                
                unregistered_attempts = 0
                first_audio_samples = []
                set_widget_emotion("listening")
                continue

            # Идентификация владельца перед выполнением.
            owner = voice_id.identify(audio_bytes) if audio_bytes else None
            
            # Если есть профили и голос не распознан
            if voice_id.list_profiles():
                if owner is None:
                    unregistered_attempts += 1
                    first_audio_samples.append(audio_bytes)
                    
                    # Автоматическая регистрация после N-го количества попыток
                    if unregistered_attempts >= auto_register_threshold and len(first_audio_samples) >= 2:
                        set_widget_emotion("thinking")
                        owner_name = "Owner"
                        msg = voice_id.register_owner(owner_name, first_audio_samples)
                        set_widget_emotion("excited")
                        assistant.speech.speak("Я выучил ваш голос. " + msg)
                        print(f"✓ Автоматическая регистрация: {owner_name}")
                        owner = owner_name
                        unregistered_attempts = 0
                        first_audio_samples = []
                    else:
                        set_widget_emotion("concerned")
                        attempts_left = auto_register_threshold - unregistered_attempts
                        if attempts_left > 0:
                            assistant.speech.speak(f"Голос не распознан. Попыток до автоматической регистрации: {attempts_left}")
                        continue
                else:
                    unregistered_attempts = 0
                    first_audio_samples = []
            else:
                # Если нет профилей - автоматически регистрируем первого говорящего
                if not first_audio_samples:
                    first_audio_samples.append(audio_bytes)
                    set_widget_emotion("thinking")
                    assistant.speech.speak("Регистрирую вас как владельца. Скажите ещё фразу.")
                    time.sleep(1)
                    # Слышим ещё одну фразу
                    heard2, audio_bytes2 = _listen_vosk_with_audio(assistant, duration_sec=6.5)
                    if audio_bytes2:
                        first_audio_samples.append(audio_bytes2)
                    
                    owner_name = "Owner"
                    msg = voice_id.register_owner(owner_name, first_audio_samples)
                    set_widget_emotion("happy")
                    assistant.speech.speak(msg)
                    print(f"✓ Первый пользователь зарегистрирован: {owner_name}")
                    owner = owner_name
                    first_audio_samples = []

            # Выполнение команды
            if owner or not voice_id.list_profiles():  # Выполняем если владелец или профилей вообще нет
                set_widget_emotion("thinking")
                answer = assistant.run_goal(command) if command.startswith("цель ") else assistant.handle(command)
                set_widget_emotion("speaking")
                assistant.speech.speak(answer)
                set_widget_emotion(infer_emotion_from_answer(answer))
                time.sleep(0.2)
    except KeyboardInterrupt:
        print("\n👋 Система остановлена пользователем")
    finally:
        assistant.stop()


if __name__ == "__main__":
    main()
