from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .config import load_settings
from .orchestrator import AssistantOrchestrator


WEB_DIR = Path(__file__).parent / "web"


def _content_type(path: Path) -> str:
    if path.suffix == ".html":
        return "text/html; charset=utf-8"
    if path.suffix == ".css":
        return "text/css; charset=utf-8"
    if path.suffix == ".js":
        return "application/javascript; charset=utf-8"
    if path.suffix == ".json":
        return "application/json; charset=utf-8"
    return "text/plain; charset=utf-8"


class UIHandler(BaseHTTPRequestHandler):
    assistant: AssistantOrchestrator | None = None

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, rel_path: str) -> None:
        path = (WEB_DIR / rel_path).resolve()
        if not str(path).startswith(str(WEB_DIR.resolve())) or not path.exists() or not path.is_file():
            self.send_error(404, "Not found")
            return

        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", _content_type(path))
        self.send_header("Content-Length", str(len(data)))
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

        self.send_error(404, "Not found")

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/chat":
            self.send_error(404, "Not found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)

        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send_json({"error": "invalid json"}, status=400)
            return

        text = str(payload.get("text", "")).strip()
        mode = str(payload.get("mode", "chat"))

        if not text:
            self._send_json({"error": "empty text"}, status=400)
            return

        if not self.assistant:
            self._send_json({"error": "assistant not ready"}, status=500)
            return

        if mode == "goal":
            answer = self.assistant.run_goal(text)
        else:
            answer = self.assistant.handle(text)

        self._send_json({"answer": answer})


def main() -> None:
    settings = load_settings()
    assistant = AssistantOrchestrator(settings)
    assistant.start_background_sync()

    handler_class = UIHandler
    handler_class.assistant = assistant

    server = ThreadingHTTPServer(("127.0.0.1", 8787), handler_class)
    print("Web UI: http://127.0.0.1:8787")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        assistant.stop()
        server.server_close()


if __name__ == "__main__":
    main()
