from __future__ import annotations

import json
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .config import load_settings
from .orchestrator import AssistantOrchestrator
from .voice_id import VoiceIdentifier
from .widget_emotion import infer_emotion_from_answer, set_widget_emotion


WEB_DIR = Path(__file__).parent / "web"
MAX_BUFFER_SIZE = 100000  # bytes


class RealtimeAudioBuffer:
    """Буфер для потокового аудио."""

    def __init__(self, max_size: int = MAX_BUFFER_SIZE) -> None:
        self.max_size = max_size
        self.buffer: deque[bytes] = deque(maxlen=max_size // 160)
        self.lock = threading.Lock()

    def add(self, chunk: bytes) -> None:
        with self.lock:
            self.buffer.append(chunk)

    def get_all(self) -> bytes:
        with self.lock:
            return b"".join(self.buffer)

    def clear(self) -> None:
        with self.lock:
            self.buffer.clear()


class RealtimeUIHandler(BaseHTTPRequestHandler):
    assistant: AssistantOrchestrator | None = None
    voice_id: VoiceIdentifier | None = None
    audio_buffer: RealtimeAudioBuffer | None = None

    @staticmethod
    def _extract_after_wake_word(text: str) -> str | None:
        lowered = text.strip().lower()
        wake_words = ("ави", "avi")

        for wake in wake_words:
            if lowered == wake:
                return ""
            if lowered.startswith(wake):
                tail = lowered[len(wake) :].lstrip(" ,.:;!?")
                return tail
        return None

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, rel_path: str) -> None:
        path = (WEB_DIR / rel_path).resolve()
        if not str(path).startswith(str(WEB_DIR.resolve())) or not path.exists() or not path.is_file():
            self.send_error(404, "Not found")
            return

        data = path.read_bytes()
        content_type = "text/html; charset=utf-8"
        if rel_path.endswith(".css"):
            content_type = "text/css; charset=utf-8"
        elif rel_path.endswith(".js"):
            content_type = "application/javascript; charset=utf-8"

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        if self.path in {"/", "/index.html"}:
            self._serve_file("index.html")
            return
        if self.path == "/style.css":
            self._serve_file("style.css")
            return
        if self.path == "/app.js":
            self._serve_file("app.js")
            return
        if self.path == "/api/health":
            self._send_json({"ok": True})
            return
        if self.path.startswith("/api/voice-profiles"):
            profiles = (self.voice_id.list_profiles() if self.voice_id else [])
            self._send_json({"profiles": profiles})
            return

        self.send_error(404, "Not found")

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)

        if self.path == "/api/chat":
            try:
                payload = json.loads(raw.decode("utf-8"))
            except Exception:
                self._send_json({"error": "invalid json"}, status=400)
                return

            text = str(payload.get("text", "")).strip()
            mode = str(payload.get("mode", "chat"))
            bypass_wake_word = bool(payload.get("force", False))

            if not text:
                self._send_json({"error": "empty text"}, status=400)
                return

            if not self.assistant:
                self._send_json({"error": "assistant not ready"}, status=500)
                return

            if not bypass_wake_word:
                command_text = self._extract_after_wake_word(text)
                if command_text is None:
                    set_widget_emotion("listening")
                    self._send_json(
                        {
                            "answer": "Я слушаю по имени. Скажи: 'Ави, <запрос>'.",
                            "wake_word_required": True,
                        }
                    )
                    return
                if not command_text:
                    set_widget_emotion("listening")
                    self._send_json({"answer": "Да, я Ави. Скажи запрос на русском."})
                    return
                text = command_text

            set_widget_emotion("thinking")

            # Быстрые ответы (по кэшу истории)
            if len(text) < 20:
                history = self.assistant.store.similar_history(text, limit=1)
                if history:
                    _, cached_answer = history[0]
                    set_widget_emotion("speaking")
                    set_widget_emotion(infer_emotion_from_answer(cached_answer))
                    self._send_json({"answer": cached_answer, "cached": True})
                    return

            # Нормальная обработка
            if mode == "goal":
                answer = self.assistant.run_goal(text)
            else:
                answer = self.assistant.handle(text)

            set_widget_emotion("speaking")
            set_widget_emotion(infer_emotion_from_answer(answer))
            self._send_json({"answer": answer})
            return

        if self.path == "/api/stream-audio":
            if not self.audio_buffer:
                self._send_json({"error": "buffer not ready"}, status=500)
                return

            # Получить загруженное аудио
            try:
                payload = json.loads(raw.decode("utf-8"))
                audio_b64 = payload.get("audio", "")
                action = payload.get("action", "add")
            except Exception:
                self._send_json({"error": "invalid audio payload"}, status=400)
                return

            if action == "add" and audio_b64:
                import base64

                try:
                    set_widget_emotion("listening")
                    audio_bytes = base64.b64decode(audio_b64)
                    self.audio_buffer.add(audio_bytes)
                    self._send_json({"ok": True, "buffered": len(self.audio_buffer.get_all())})
                except Exception as e:
                    self._send_json({"error": str(e)}, status=400)
                return

            if action == "process":
                set_widget_emotion("thinking")
                audio_data = self.audio_buffer.get_all()
                if not audio_data:
                    self._send_json({"error": "no audio data"}, status=400)
                    return

                # Попыта распознать голос
                owner = None
                if self.voice_id:
                    owner = self.voice_id.identify(audio_data)

                self.audio_buffer.clear()
                if owner:
                    set_widget_emotion("happy")
                else:
                    set_widget_emotion("neutral")
                self._send_json({"ok": True, "owner": owner})
                return

            if action == "register" and self.voice_id:
                name = payload.get("name", "Owner").strip()
                if not name:
                    self._send_json({"error": "empty name"}, status=400)
                    return

                chunks = []
                for chunk_b64 in payload.get("chunks", []):
                    try:
                        import base64

                        chunks.append(base64.b64decode(chunk_b64))
                    except Exception:
                        continue

                if not chunks:
                    self._send_json({"error": "no audio chunks"}, status=400)
                    return

                result = self.voice_id.register_owner(name, chunks)
                set_widget_emotion("excited")
                self._send_json({"ok": True, "message": result})
                return

            self._send_json({"error": "unknown action"}, status=400)
            return

        self.send_error(404, "Not found")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


def main() -> None:
    settings = load_settings()
    assistant = AssistantOrchestrator(settings)
    assistant.start_background_sync()

    voice_id = VoiceIdentifier()
    audio_buffer = RealtimeAudioBuffer()

    handler_class = RealtimeUIHandler
    handler_class.assistant = assistant
    handler_class.voice_id = voice_id
    handler_class.audio_buffer = audio_buffer

    set_widget_emotion("listening")

    server = ThreadingHTTPServer(("127.0.0.1", 8787), handler_class)
    print("Web UI: http://127.0.0.1:8787")
    print("Voice ID profiles:", voice_id.list_profiles())
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        assistant.stop()
        server.server_close()


if __name__ == "__main__":
    main()
