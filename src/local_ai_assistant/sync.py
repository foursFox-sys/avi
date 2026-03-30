from __future__ import annotations

import json
import re
import socket
from typing import Iterable, Optional

import httpx

from .memory_store import MemoryStore
from .cloud_llm_engine import CloudLLMEngine


class SyncManager:
    def __init__(self, store: MemoryStore, urls: Iterable[str] | None) -> None:
        self.store = store
        self.urls = list(urls or [])

    @staticmethod
    def is_online(timeout_sec: float = 2.0) -> bool:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=timeout_sec).close()
            return True
        except OSError:
            return False

    def sync_once(self) -> tuple[int, list[str]]:
        if not self.is_online():
            return 0, ["Нет интернета, синхронизация пропущена"]

        applied = 0
        logs: list[str] = []

        with httpx.Client(timeout=15, follow_redirects=True, trust_env=False) as client:
            # 1) Автообучение из интернета по активным темам пользователя.
            topic_queries = {
                "tech": "software engineering",
                "work": "productivity methods",
                "study": "learning techniques",
                "health": "stress management",
                "life": "communication skills",
            }
            active = self.store.active_topics(limit=5)
            if not active:
                active = ["tech"]

            for topic in active:
                q = topic_queries.get(topic, topic)
                try:
                    resp = client.get(
                        "https://api.duckduckgo.com/",
                        params={
                            "q": q,
                            "format": "json",
                            "no_html": "1",
                            "skip_disambig": "1",
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()

                    abstract = str(data.get("AbstractText") or "").strip()
                    heading = str(data.get("Heading") or q).strip()
                    if abstract:
                        self.store.upsert_knowledge("internet.duckduckgo", heading[:80], abstract[:400])
                        applied += 1
                    else:
                        related = data.get("RelatedTopics") or []
                        for item in related[:3]:
                            if isinstance(item, dict) and item.get("Text"):
                                txt = str(item.get("Text", "")).strip()
                                key = txt.split(" - ")[0][:80] if txt else heading[:80]
                                if txt:
                                    self.store.upsert_knowledge("internet.duckduckgo", key, txt[:400])
                                    applied += 1
                    logs.append(f"duckduckgo:{topic}: ok")
                except Exception as exc:
                    logs.append(f"duckduckgo:{topic}: ошибка ({exc})")

            # 2) Пользовательские URL: JSON список или обычная страница.
            for url in self.urls:
                try:
                    resp = client.get(url)
                    resp.raise_for_status()
                    ctype = (resp.headers.get("content-type") or "").lower()
                except json.JSONDecodeError:
                    logs.append(f"{url}: ответ не JSON")
                    continue
                except Exception as exc:
                    logs.append(f"{url}: ошибка загрузки ({exc})")
                    continue

                if "application/json" in ctype:
                    try:
                        data = resp.json()
                    except Exception:
                        logs.append(f"{url}: некорректный JSON")
                        continue

                    if isinstance(data, list):
                        local_applied = 0
                        for item in data:
                            if not isinstance(item, dict):
                                continue
                            key = str(item.get("key", "")).strip()
                            value = str(item.get("value", "")).strip()
                            if not key or not value:
                                continue
                            self.store.upsert_knowledge(url, key[:100], value[:500])
                            applied += 1
                            local_applied += 1
                        logs.append(f"{url}: применено {local_applied}")
                        continue

                # Fallback для любых источников: извлекаем текст страницы.
                text = resp.text or ""
                title_match = re.search(r"<title>(.*?)</title>", text, flags=re.IGNORECASE | re.DOTALL)
                title = (title_match.group(1).strip() if title_match else url)[:100]
                clean = re.sub(r"<[^>]+>", " ", text)
                clean = re.sub(r"\s+", " ", clean).strip()
                if clean:
                    self.store.upsert_knowledge(url, title, clean[:500])
                    applied += 1
                    logs.append(f"{url}: извлечен текст страницы")
                else:
                    logs.append(f"{url}: пустой контент")

        return applied, logs
    
    def learn_from_cloud_llm(
        self,
        provider: str = "groq",
        api_key: Optional[str] = None,
    ) -> tuple[int, list[str]]:
        """
        🌐 Обучение от облачной LLM модели
        Задаем вопросы по активным темам и сохраняем ответы в БД
        """
        if not self.is_online():
            return 0, ["Нет интернета для облачного обучения"]
        
        if not api_key:
            return 0, ["API ключ не установлен"]
        
        cloud_engine = CloudLLMEngine(
            provider=provider,
            api_key=api_key,
            timeout_sec=15,
            max_tokens=200,
        )
        
        if not cloud_engine.is_available():
            return 0, ["Облачный API недоступен"]
        
        applied = 0
        logs: list[str] = []
        
        # Вопросы для обучения по темам
        learning_queries = {
            "tech": "Что такое микросервисная архитектура? Дай краткое объяснение.",
            "work": "Как повысить продуктивность в работе? Дай 3 совета.",
            "study": "Какие техники запоминания самые эффективные?",
            "health": "Как справиться со стрессом на работе?",
            "life": "Что такое эмоциональный интеллект?",
            "code": "Что такое рефакторинг кода? Зачем его делают?",
            "python": "Объясни что такое декоратор в Python?",
        }
        
        active = self.store.active_topics(limit=5)
        if not active:
            active = ["tech"]
        
        for topic in active:
            query = learning_queries.get(topic, f"Расскажи о {topic}")
            try:
                response = cloud_engine.generate(query)
                if response and response.text.strip():
                    # Сохраняем ответ в БД как знание
                    key = f"{topic}:from_{provider}"[:100]
                    self.store.upsert_knowledge(
                        f"cloud.{provider}",
                        key,
                        response.text[:500]
                    )
                    applied += 1
                    logs.append(f"✅ {provider}:{topic} - {response.latency_ms}ms")
                else:
                    logs.append(f"⚠️ {provider}:{topic} - пустой ответ")
            except Exception as exc:
                logs.append(f"❌ {provider}:{topic} - {exc}")
        
        cloud_engine.close()
        return applied, logs
    
    def sync_with_cloud(
        self,
        providers: dict[str, Optional[str]]
    ) -> tuple[int, list[str]]:
        """
        💎 Полная синхронизация: интернет + облачные LLM
        providers = {"groq": "key", "together": "key", ...}
        """
        if not self.is_online():
            return 0, ["Нет интернета"]
        
        total_applied = 0
        all_logs = []
        
        # 1) Стандартная синхронизация (DuckDuckGo + URLs)
        applied, logs = self.sync_once()
        total_applied += applied
        all_logs.extend(logs)
        
        # 2) Обучение от каждого облачного провайдера
        for provider, api_key in providers.items():
            if api_key:
                applied, logs = self.learn_from_cloud_llm(provider, api_key)
                total_applied += applied
                all_logs.extend(logs)
        
        return total_applied, all_logs
