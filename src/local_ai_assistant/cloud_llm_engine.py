"""
🌐 Облачные LLM API провайдеры
Поддержка: Groq, Together.ai, Hugging Face, OpenAI, GitHub Models (Copilot)
Автоматический fallback на локальную Ollama при отсутствии интернета
"""

from __future__ import annotations
import httpx
import socket
from dataclasses import dataclass
from typing import Optional
import time


@dataclass
class LLMResponse:
    text: str
    model: str
    provider: str
    tokens: int = 0
    latency_ms: int = 0


class CloudLLMEngine:
    """Универсальный движок для облачных LLM"""
    
    def __init__(
        self,
        provider: str = "groq",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout_sec: int = 15,
        temperature: float = 0.3,
        max_tokens: int = 256,
    ):
        self.provider = provider.lower()
        self.api_key = api_key
        self.model = model
        self.timeout_sec = timeout_sec
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = httpx.Client(timeout=timeout_sec)
    
    def is_available(self) -> bool:
        """Проверяем доступность интернета и API"""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            return True
        except (socket.timeout, socket.error):
            return False
    
    def generate(self, prompt: str) -> Optional[LLMResponse]:
        """Генерируем текст используя облачный API"""
        if not self.api_key:
            return None
        
        start = time.time()
        
        try:
            if self.provider == "groq":
                return self._generate_groq(prompt, start)
            elif self.provider == "together":
                return self._generate_together(prompt, start)
            elif self.provider == "huggingface":
                return self._generate_huggingface(prompt, start)
            elif self.provider == "openai":
                return self._generate_openai(prompt, start)
            elif self.provider == "github":
                return self._generate_github(prompt, start)
        except Exception as e:
            print(f"❌ Ошибка API {self.provider}: {e}")
            return None
    
    def _generate_groq(self, prompt: str, start: float) -> Optional[LLMResponse]:
        """Groq API - быстрый и частично бесплатный"""
        url = "https://api.groq.com/openai/v1/chat/completions"
        
        response = self.client.post(
            url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": "mixtral-8x7b-32768",  # Быстрый, мощный
                "messages": [{"role": "user", "content": prompt}],
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            text = data['choices'][0]['message']['content']
            latency = int((time.time() - start) * 1000)
            return LLMResponse(
                text=text,
                model="mixtral-8x7b",
                provider="groq",
                latency_ms=latency
            )
        return None
    
    def _generate_together(self, prompt: str, start: float) -> Optional[LLMResponse]:
        """Together.ai - бесплатный tier, множество моделей"""
        url = "https://api.together.xyz/v1/chat/completions"
        
        response = self.client.post(
            url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": "meta-llama/Llama-2-7b-chat-hf",  # Бесплатная, fast
                "messages": [{"role": "user", "content": prompt}],
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            text = data['choices'][0]['message']['content']
            latency = int((time.time() - start) * 1000)
            return LLMResponse(
                text=text,
                model="llama-2-7b",
                provider="together",
                latency_ms=latency
            )
        return None
    
    def _generate_huggingface(self, prompt: str, start: float) -> Optional[LLMResponse]:
        """Hugging Face Inference API"""
        url = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"
        
        response = self.client.post(
            url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"inputs": prompt}
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                text = data[0].get("generated_text", "")
                latency = int((time.time() - start) * 1000)
                return LLMResponse(
                    text=text,
                    model="mistral-7b",
                    provider="huggingface",
                    latency_ms=latency
                )
        return None
    
    def _generate_openai(self, prompt: str, start: float) -> Optional[LLMResponse]:
        """OpenAI API"""
        url = "https://api.openai.com/v1/chat/completions"
        model = self.model or "gpt-3.5-turbo"
        
        response = self.client.post(
            url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            text = data['choices'][0]['message']['content']
            latency = int((time.time() - start) * 1000)
            return LLMResponse(
                text=text,
                model=model,
                provider="openai",
                latency_ms=latency
            )
        return None

    def _generate_github(self, prompt: str, start: float) -> Optional[LLMResponse]:
        """GitHub Models API (Copilot ecosystem, OpenAI-compatible endpoint)."""
        url = "https://models.inference.ai.azure.com/chat/completions"
        model = self.model or "gpt-4o-mini"

        response = self.client.post(
            url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            },
        )

        if response.status_code == 200:
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            latency = int((time.time() - start) * 1000)
            return LLMResponse(
                text=text,
                model=model,
                provider="github",
                latency_ms=latency,
            )
        return None
    
    def close(self):
        """Закрываем соединение"""
        self.client.close()
