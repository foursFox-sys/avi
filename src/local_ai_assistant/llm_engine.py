from __future__ import annotations

import subprocess
from typing import Tuple

import httpx

from .models import LLMResult


class LocalLLMEngine:
    def __init__(
        self,
        base_url: str,
        model: str,
        timeout_sec: int = 120,
        temperature: float = 0.3,
        max_tokens: int = 100,
        num_ctx: int = 2048,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_sec = timeout_sec
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.num_ctx = num_ctx

    def generate(self, prompt: str) -> LLMResult:
        url = f"{self.base_url}/api/generate"

        def _request_http(model_name: str) -> Tuple[str | None, str | None]:
            payload = {
                "model": model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    # Держим короткий ответ и безопасный контекст для phi2.
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens,
                    "num_ctx": self.num_ctx,
                },
            }
            try:
                http_timeout = min(self.timeout_sec, 25)
                with httpx.Client(timeout=http_timeout, trust_env=False) as client:
                    resp = client.post(url, json=payload)
                    resp.raise_for_status()
                    data = resp.json()
                err = data.get("error")
                if err:
                    return None, str(err)
                return data.get("response", ""), None
            except Exception as exc:
                return None, str(exc)

        def _request_cli(model_name: str) -> Tuple[str | None, str | None]:
            # CLI-путь как страховка, если HTTP недоступен.
            cmd = ["ollama", "run", model_name, prompt]
            # В голосовом потоке долгий CLI-вызов блокирует ответ пользователю.
            cli_timeout = min(max(10, self.timeout_sec // 2), 25)
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=cli_timeout,
                    check=False,
                )
                if result.returncode != 0:
                    return None, result.stderr.strip() or "ollama run failed"
                text_out = result.stdout.strip()
                return text_out, None
            except Exception as exc:  # pragma: no cover — безопасный бэкап
                return None, str(exc)

        # HTTP — основной путь (стабильнее для коротких синхронных запросов).
        text, err = _request_http(self.model)
        if text is not None:
            return LLMResult(text=text)

        # Для qwen избегаем долгого CLI fallback: он часто дольше голосового таймаута.
        if self.model.startswith("qwen"):
            return LLMResult(text=f"Локальная модель недоступна: {err}")

        # CLI — fallback.
        cli_text, cli_err = _request_cli(self.model)
        if cli_text is not None:
            return LLMResult(text=cli_text)

        # Фолбэк: если phi-раннер падает, переключаемся на более стабильную модель.
        if self.model.startswith("phi"):
            fallback_model = "qwen2.5:0.5b"
            fb_text, fb_err = _request_http(fallback_model)
            if fb_text is not None:
                return LLMResult(text=fb_text)
            fb_cli_text, fb_cli_err = _request_cli(fallback_model)
            if fb_cli_text is not None:
                return LLMResult(text=fb_cli_text)
            return LLMResult(text=f"Локальная модель недоступна: {fb_cli_err or fb_err}")

        return LLMResult(text=f"Локальная модель недоступна: {cli_err or err}")
