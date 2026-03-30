from __future__ import annotations

import re
import sqlite3
from pathlib import Path


class MemoryStore:
    def __init__(self, db_path: str = "assistant.db") -> None:
        self.db_path = db_path
        self._init_db()

    @staticmethod
    def _clip(text: str, limit: int) -> str:
        text = (text or "").strip()
        if len(text) <= limit:
            return text
        return text[: max(0, limit - 3)] + "..."

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        Path(self.db_path).touch(exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_text TEXT NOT NULL,
                    assistant_text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(source, key)
                )
                """
            )

    def save_interaction(self, user_text: str, assistant_text: str) -> None:
        safe_user = self._clip(user_text, 300)
        safe_assistant = self._clip(assistant_text, 1200)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO interactions(user_text, assistant_text) VALUES(?, ?)",
                (safe_user, safe_assistant),
            )

    def similar_history(self, user_text: str, limit: int = 5) -> list[tuple[str, str]]:
        tokens = [t for t in user_text.lower().split() if len(t) > 2]
        if not tokens:
            return []

        where = " OR ".join(["LOWER(user_text) LIKE ?" for _ in tokens])
        params = [f"%{t}%" for t in tokens]

        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT SUBSTR(user_text, 1, 240), SUBSTR(assistant_text, 1, 480)
                FROM interactions
                WHERE {where}
                ORDER BY id DESC
                LIMIT ?
                """,
                (*params, limit),
            ).fetchall()

        return [(r[0], r[1]) for r in rows]

    def upsert_knowledge(self, source: str, key: str, value: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO knowledge(source, key, value)
                VALUES(?, ?, ?)
                ON CONFLICT(source, key)
                DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP
                """,
                (source, key, value),
            )

    def knowledge_context(self, limit: int = 20) -> list[tuple[str, str, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT source, key, value
                FROM knowledge
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [(r[0], r[1], r[2]) for r in rows]

    def knowledge_context_for_prompt(self, limit: int = 4) -> list[tuple[str, str, str]]:
        with self._connect() as conn:
            # Приоритет: пользовательские и диалоговые знания, затем интернет.
            rows = conn.execute(
                """
                SELECT source, key, value
                FROM knowledge
                ORDER BY
                    CASE
                        WHEN source LIKE 'avi.learned.%' THEN 0
                        WHEN source LIKE 'avi.dialogue%' THEN 1
                        ELSE 2
                    END,
                    updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [(r[0], r[1], r[2]) for r in rows]

    def active_topics(self, limit: int = 8) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT key
                FROM knowledge
                WHERE source='avi.learned.topics' AND value='active'
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [str(r[0]) for r in rows if r and r[0]]

    def latest_interactions(self, limit: int = 10) -> list[tuple[str, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT SUBSTR(user_text, 1, 240), SUBSTR(assistant_text, 1, 480)
                FROM interactions
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [(r[0], r[1]) for r in rows]

    def knowledge_count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) FROM knowledge").fetchone()
        return int(row[0] if row else 0)

    def seed_dialog_knowledge(self) -> None:
        entries = [
            (
                "avi.dialogue",
                "style",
                "Деловой и точный стиль: ответ по сути в 1-3 коротких фразах без лишней воды.",
            ),
            (
                "avi.dialogue",
                "continuity",
                "Поддерживай диалог структурно: после ответа добавляй 1 конкретный уточняющий вопрос "
                "или 2 четких варианта следующего шага.",
            ),
            (
                "avi.dialogue",
                "support",
                "В сложных темах сохраняй спокойный профессиональный тон: краткая эмпатия и затем "
                "практичный план действий.",
            ),
            (
                "avi.dialogue",
                "format",
                "Используй формат: 1) краткий ответ, 2) что важно сейчас, 3) следующий шаг/вопрос.",
            ),
        ]

        for source, key, value in entries:
            self.upsert_knowledge(source, key, value)

    def auto_learn_from_interaction(self, user_text: str, assistant_text: str) -> None:
        text = (user_text or "").strip()
        low = text.lower()
        if not text:
            return

        # Даем ассистенту устойчивый краткий профиль собеседника.
        short_answer = (assistant_text or "").strip()
        if short_answer and "локальная модель недоступна" not in short_answer.lower():
            self.upsert_knowledge(
                "avi.learned.dialogue",
                "last_successful_response_style",
                short_answer[:180],
            )

        # Явные факты о пользователе.
        name_match = re.search(r"меня\s+зовут\s+([А-Яа-яA-Za-z][А-Яа-яA-Za-z\-]{1,30})", text, re.IGNORECASE)
        if name_match:
            self.upsert_knowledge("avi.learned.user", "name", name_match.group(1))

        city_match = re.search(r"(?:я\s+из|мой\s+город)\s+([А-Яа-яA-Za-z\-]{2,40})", text)
        if city_match:
            self.upsert_knowledge("avi.learned.user", "city", city_match.group(1))

        likes_match = re.search(r"(?:я\s+люблю|мне\s+нравится)\s+(.{2,80})", low)
        if likes_match:
            likes_value = re.split(r"[,.;]|\s+и\s+", likes_match.group(1), maxsplit=1)[0]
            self.upsert_knowledge(
                "avi.learned.user",
                "likes",
                likes_value.strip(" .,!?:;"),
            )

        dislikes_match = re.search(r"(?:я\s+не\s+люблю|мне\s+не\s+нравится)\s+(.{2,80})", low)
        if dislikes_match:
            dislikes_value = re.split(r"[,.;]|\s+и\s+", dislikes_match.group(1), maxsplit=1)[0]
            self.upsert_knowledge(
                "avi.learned.user",
                "dislikes",
                dislikes_value.strip(" .,!?:;"),
            )

        if any(x in low for x in ["кратко", "коротко", "по делу"]):
            self.upsert_knowledge("avi.learned.user", "response_preference", "short")
        if any(x in low for x in ["подробно", "детально"]):
            self.upsert_knowledge("avi.learned.user", "response_preference", "detailed")

        # Саморасширение: копим карту текущих тем разговора.
        topic_rules = {
            "work": ["работ", "проект", "задач", "дедлайн"],
            "study": ["учеб", "экзам", "курс", "урок"],
            "health": ["здоров", "сон", "устал", "стресс"],
            "tech": ["код", "python", "ошибк", "сервер", "модель"],
            "life": ["дом", "семь", "друз", "отношен"],
        }
        for topic, keys in topic_rules.items():
            if any(k in low for k in keys):
                self.upsert_knowledge("avi.learned.topics", topic, "active")
