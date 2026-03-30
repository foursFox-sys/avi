from __future__ import annotations

import json
import re
import threading
from pathlib import Path


EMOTION_FILE = Path("/tmp/avi_emotion.json")
ALLOWED_EMOTIONS = {
    "neutral",
    "happy",
    "thinking",
    "excited",
    "concerned",
    "listening",
    "speaking",
}

_LOCK = threading.Lock()


POSITIVE_MARKERS = {
    "отлично",
    "хорошо",
    "готово",
    "успешно",
    "успех",
    "супер",
    "нормально",
    "прекрасно",
    "ok",
    "done",
    "success",
}

NEGATIVE_MARKERS = {
    "ошибка",
    "не удалось",
    "проблем",
    "опасно",
    "отказ",
    "timeout",
    "timed out",
    "недоступ",
    "error",
    "fail",
    "не могу",
    "невозможно",
    "исключение",
    "crash",
}

ACTIVATION_MARKERS = {
    "запускаю",
    "выполняю",
    "сделано",
    "поехали",
    "сейчас",
    "мгновенно",
    "немедленно",
    "ускор",
    "go",
    "run",
    "start",
}

THINKING_MARKERS = {
    "возможно",
    "кажется",
    "предполож",
    "думаю",
    "похоже",
    "нужно уточнить",
    "анализ",
    "шаг",
    "план",
    "проверяю",
}


def _tokenize(text: str) -> list[str]:
    return [t for t in re.split(r"[^\wа-яА-ЯёЁ]+", text.lower()) if t]


def _contains_marker(text: str, marker: str) -> bool:
    # Для коротких маркеров требуем совпадение по токену, чтобы не ловить шум.
    if " " not in marker and len(marker) <= 4:
        return marker in _tokenize(text)
    return marker in text


def _score_markers(text: str, markers: set[str]) -> int:
    score = 0
    for marker in markers:
        if _contains_marker(text, marker):
            # Вес длинных/фразовых индикаторов выше.
            score += 2 if " " in marker or len(marker) > 6 else 1
    return score


def set_widget_emotion(emotion: str) -> None:
    normalized = str(emotion).strip().lower()
    if normalized not in ALLOWED_EMOTIONS:
        normalized = "neutral"

    payload = {"emotion": normalized}
    with _LOCK:
        EMOTION_FILE.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def infer_emotion_from_answer(answer: str) -> str:
    text = (answer or "").lower()
    if not text.strip():
        return "neutral"

    neg_score = _score_markers(text, NEGATIVE_MARKERS)
    pos_score = _score_markers(text, POSITIVE_MARKERS)
    activation_score = _score_markers(text, ACTIVATION_MARKERS)
    thinking_score = _score_markers(text, THINKING_MARKERS)

    if text.count("!") >= 2:
        activation_score += 1
    if "?" in text and pos_score == 0 and neg_score == 0:
        thinking_score += 1

    # Приоритет безопасности и ошибок.
    if neg_score >= 2:
        return "concerned"

    # Аналитичный/неуверенный ответ.
    if thinking_score >= 2 and neg_score <= 1 and abs(pos_score - neg_score) <= 1:
        return "thinking"

    # Энергичное выполнение команд.
    if activation_score >= 2 and neg_score == 0:
        return "excited"

    # Позитивный исход.
    if pos_score > neg_score:
        return "happy"

    if neg_score > pos_score:
        return "concerned"

    return "neutral"
