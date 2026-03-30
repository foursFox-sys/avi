from __future__ import annotations

from .models import Plan, PlanStep


class RulePlanner:
    """Легкий планировщик: превращает запрос в логические шаги."""

    def make_plan(self, text: str) -> Plan:
        normalized = text.strip().lower()

        if normalized.startswith("sync") or "синх" in normalized:
            return Plan(steps=[PlanStep(action="sync")])

        if normalized.startswith("run ") or normalized.startswith("выполни "):
            payload = text.split(" ", 1)[1].strip() if " " in text else ""
            return Plan(
                steps=[
                    PlanStep(action="shell", payload=payload),
                    PlanStep(action="answer", payload="Команда выполнена."),
                ]
            )

        if normalized.startswith("open ") or normalized.startswith("открой сайт "):
            payload = text.split(" ", 1)[1].strip() if " " in text else ""
            return Plan(
                steps=[
                    PlanStep(action="browser", payload=payload),
                    PlanStep(action="answer", payload="Открыл в браузере."),
                ]
            )

        if normalized.startswith("app ") or normalized.startswith("открой приложение "):
            payload = text.split(" ", 1)[1].strip() if " " in text else ""
            return Plan(
                steps=[
                    PlanStep(action="open_app", payload=payload),
                    PlanStep(action="answer", payload="Попробовал открыть приложение."),
                ]
            )

        if normalized.startswith("goal "):
            return Plan(steps=[PlanStep(action="answer", payload="Используйте команду :goal в CLI")])

        return Plan(steps=[PlanStep(action="answer", payload="")])
