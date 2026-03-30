from __future__ import annotations

import array
import json
import math
from pathlib import Path


class VoiceIdentifier:
    """Простая система идентификации голоса на основе спектрограмм."""

    def __init__(self, db_path: str = "voice_profiles.json") -> None:
        self.db_path = Path(db_path)
        self.profiles: dict[str, dict] = {}
        self._load_profiles()

    def _load_profiles(self) -> None:
        if self.db_path.exists():
            try:
                with open(self.db_path) as f:
                    self.profiles = json.load(f)
            except Exception:
                self.profiles = {}

    def _save_profiles(self) -> None:
        with open(self.db_path, "w") as f:
            json.dump(self.profiles, f, indent=2)

    @staticmethod
    def _extract_features(audio_bytes: bytes) -> dict[str, float]:
        """Извлекает устойчивые акустические признаки из PCM int16-потока.

        Это не биометрия промышленного уровня, но заметно устойчивее простого
        хэша сырых байтов между разными фразами одного пользователя.
        """
        if not audio_bytes:
            return {"rms": 0.0, "zcr": 0.0, "dyn": 0.0, "balance": 0.0}

        # При webm/другом контейнере это будет грубая оценка, но для int16 PCM
        # (наша voice-loop ветка) дает стабильные признаки.
        if len(audio_bytes) % 2 == 1:
            audio_bytes = audio_bytes[:-1]

        samples = array.array("h")
        try:
            samples.frombytes(audio_bytes)
        except Exception:
            return {"rms": 0.0, "zcr": 0.0, "dyn": 0.0, "balance": 0.0}

        if not samples:
            return {"rms": 0.0, "zcr": 0.0, "dyn": 0.0, "balance": 0.0}

        n = len(samples)
        abs_vals = [abs(s) for s in samples]
        rms = math.sqrt(sum(v * v for v in abs_vals) / n) / 32768.0
        peak = (max(abs_vals) / 32768.0) if abs_vals else 0.0
        mean_abs = (sum(abs_vals) / n) / 32768.0
        dyn = max(0.0, peak - mean_abs)

        # Zero-crossing rate
        zc = 0
        prev = samples[0]
        for cur in samples[1:]:
            if (prev < 0 <= cur) or (prev >= 0 > cur):
                zc += 1
            prev = cur
        zcr = zc / max(1, n - 1)

        # Баланс положительной/отрицательной полуволны (грубый тембровый маркер)
        pos = sum(1 for s in samples if s > 0)
        neg = sum(1 for s in samples if s < 0)
        balance = abs(pos - neg) / max(1, n)

        return {"rms": rms, "zcr": zcr, "dyn": dyn, "balance": balance}

    @staticmethod
    def _distance(a: dict[str, float], b: dict[str, float]) -> float:
        return (
            abs(a.get("rms", 0.0) - b.get("rms", 0.0)) * 1.8
            + abs(a.get("zcr", 0.0) - b.get("zcr", 0.0)) * 2.4
            + abs(a.get("dyn", 0.0) - b.get("dyn", 0.0)) * 1.7
            + abs(a.get("balance", 0.0) - b.get("balance", 0.0)) * 1.2
        )

    def register_owner(self, name: str, audio_chunks: list[bytes]) -> str:
        """Регистрирует владельца по его голосу (несколько примеров)."""
        if not audio_chunks:
            return "Нет аудио для регистрации"

        features = [self._extract_features(chunk) for chunk in audio_chunks]
        profile = {
            "name": name,
            "features": features,
            "registered_at": "local",
        }

        self.profiles[name] = profile
        self._save_profiles()
        return f"Голос {name} зарегистрирован ({len(features)} примеров)"

    def identify(self, audio_bytes: bytes, threshold: float = 0.23) -> str | None:
        """Идентифицирует говорящего по аудио."""
        if not self.profiles:
            return None

        incoming = self._extract_features(audio_bytes)

        best_match = None
        best_distance = 999.0

        for name, profile in self.profiles.items():
            feats = profile.get("features", [])
            if not feats:
                continue

            distances = [self._distance(incoming, f) for f in feats if isinstance(f, dict)]
            if not distances:
                continue

            score = sum(distances) / len(distances)

            if score < best_distance:
                best_distance = score
                best_match = name

        if best_match is not None and best_distance <= threshold:
            return best_match

        return None

    def get_owner_name(self) -> str | None:
        """Возвращает имя первого зарегистрированного владельца (для простоты)."""
        if self.profiles:
            return next(iter(self.profiles.keys()))
        return None

    def list_profiles(self) -> list[str]:
        return list(self.profiles.keys())
