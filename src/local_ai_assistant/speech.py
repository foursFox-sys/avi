from __future__ import annotations

import json
from pathlib import Path
from queue import Queue
from dataclasses import dataclass
import time
import platform
import subprocess


@dataclass
class SpeechConfig:
    enabled: bool
    tts_enabled: bool
    language: str
    stt_backend: str
    vosk_model_path: str


class SpeechEngine:
    def __init__(self, cfg: SpeechConfig) -> None:
        self.cfg = cfg
        self._tts = None
        self._vosk_model = None

        if self.cfg.tts_enabled:
            try:
                import pyttsx3

                self._tts = pyttsx3.init()
            except Exception:
                self._tts = None

        if self.cfg.stt_backend == "vosk":
            self._init_vosk_model()

    def _init_vosk_model(self) -> None:
        try:
            from vosk import Model
        except Exception:
            self._vosk_model = None
            return

        model_path = Path(self.cfg.vosk_model_path)
        if not model_path.exists():
            self._vosk_model = None
            return

        try:
            self._vosk_model = Model(str(model_path))
        except Exception:
            self._vosk_model = None

    def _listen_vosk(self, duration_sec: float = 6.0) -> str | None:
        if not self._vosk_model:
            return None

        try:
            import sounddevice as sd
            from vosk import KaldiRecognizer
        except Exception:
            return None

        samplerate = 16000
        recognizer = KaldiRecognizer(self._vosk_model, samplerate)
        chunks: Queue[bytes] = Queue()

        def callback(indata: bytes, frames: int, time_info: object, status: object) -> None:
            _ = frames, time_info, status
            chunks.put(bytes(indata))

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
                    data = chunks.get(timeout=0.5)
                    if recognizer.AcceptWaveform(data):
                        payload = json.loads(recognizer.Result())
                        final_text = (payload.get("text") or "").strip() or final_text

                payload = json.loads(recognizer.FinalResult())
                final_text = (payload.get("text") or "").strip() or final_text
        except Exception:
            return None

        return final_text or None

    def _listen_speech_recognition(self) -> str | None:
        try:
            import speech_recognition as sr
        except Exception:
            return None

        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=12)

        try:
            if self.cfg.stt_backend == "sphinx":
                return recognizer.recognize_sphinx(audio, language=self.cfg.language)
            return recognizer.recognize_google(audio, language=self.cfg.language)
        except Exception:
            return None

    def listen_once(self) -> str | None:
        if not self.cfg.enabled:
            return None
        if self.cfg.stt_backend == "vosk":
            heard = self._listen_vosk()
            if heard:
                return heard
        return self._listen_speech_recognition()

    def speak(self, text: str) -> None:
        if not self.cfg.tts_enabled:
            return

        # On macOS pyttsx3 may block the caller thread; use non-blocking system TTS.
        if platform.system() == "Darwin":
            try:
                subprocess.Popen(["say", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return
            except Exception:
                pass

        if not self._tts:
            return
        try:
            self._tts.say(text)
            self._tts.runAndWait()
        except Exception:
            return
