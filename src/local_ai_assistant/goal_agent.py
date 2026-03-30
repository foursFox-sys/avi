from __future__ import annotations

import json
from collections import deque
from typing import Callable

from .llm_engine import LocalLLMEngine
from .planner import RulePlanner


class GoalAgent:
    """Агент целей: разбивает цель на шаги и выполняет их по очереди."""

    def __init__(self, llm: LocalLLMEngine, planner: RulePlanner, max_steps: int = 8) -> None:
        self.llm = llm
        self.planner = planner
        self.max_steps = max_steps

    def _fallback_decompose(self, goal: str) -> list[str]:
        chunks = [x.strip() for x in goal.replace(";", ",").split(",") if x.strip()]
        if not chunks:
            return [goal.strip()]
        return chunks[: self.max_steps]

    def _extract_json_array(self, text: str) -> list[str] | None:
        start = text.find("[")
        end = text.rfind("]")
        if start == -1 or end == -1 or end <= start:
            return None
        fragment = text[start : end + 1]
        try:
            data = json.loads(fragment)
        except Exception:
            return None
        if not isinstance(data, list):
            return None
        steps: list[str] = []
        for item in data:
            if isinstance(item, str) and item.strip():
                steps.append(item.strip())
        return steps[: self.max_steps]

    def decompose_goal(self, goal: str) -> list[str]:
        prompt = (
            "Разбей цель пользователя на короткие атомарные шаги. "
            "Верни ТОЛЬКО JSON-массив строк, без пояснений. "
            f"Лимит шагов: {self.max_steps}. Цель: {goal}"
        )
        raw = self.llm.generate(prompt).text.strip()
        steps = self._extract_json_array(raw)
        if steps:
            return steps
        return self._fallback_decompose(goal)

    def execute_goal(
        self,
        goal: str,
        action_executor: Callable[[str, str], str],
        llm_answer_builder: Callable[[str], str],
    ) -> list[str]:
        steps = self.decompose_goal(goal)
        queue = deque(steps)
        logs: list[str] = [f"Цель: {goal}", f"Шагов в плане: {len(steps)}"]

        executed = 0
        while queue and executed < self.max_steps:
            step_text = queue.popleft()
            executed += 1
            logs.append(f"[{executed}] {step_text}")

            plan = self.planner.make_plan(step_text)
            for step in plan.steps:
                if step.action in {"shell", "browser", "open_app", "sync"}:
                    result = action_executor(step.action, step.payload)
                    logs.append(f" -> {result}")
                elif step.action == "answer":
                    if step.payload:
                        logs.append(f" -> {step.payload}")
                    else:
                        answer = llm_answer_builder(step_text)
                        logs.append(f" -> {answer}")

        if queue:
            logs.append("Достигнут лимит шагов, часть шагов не выполнена.")

        return logs
