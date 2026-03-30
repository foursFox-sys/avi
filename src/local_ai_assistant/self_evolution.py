from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .config import Settings
from .memory_store import MemoryStore
from .sync import SyncManager


@dataclass
class EvolutionResult:
    learned_records: int
    report_path: str
    branch: str | None
    pushed: bool
    pr_url: str | None
    notes: list[str]


class SelfEvolutionEngine:
    """Автономный цикл саморазвития с безопасным git-циклом."""

    def __init__(
        self,
        settings: Settings,
        store: MemoryStore,
        sync_manager: SyncManager,
        response_builder: Callable[[str], str],
    ) -> None:
        self.settings = settings
        self.store = store
        self.sync_manager = sync_manager
        self.response_builder = response_builder

    @staticmethod
    def _safe_slug(text: str) -> str:
        x = (text or "").lower()
        x = re.sub(r"[^a-z0-9-]+", "-", x)
        x = re.sub(r"-+", "-", x).strip("-")
        return x[:48] or "cycle"

    def _repo_root(self) -> str | None:
        try:
            proc = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            )
            return proc.stdout.strip() or None
        except Exception:
            return None

    def _run_git(self, args: list[str], cwd: str) -> tuple[bool, str]:
        try:
            proc = subprocess.run(
                ["git", *args],
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            output = (proc.stdout or "") + (proc.stderr or "")
            return proc.returncode == 0, output.strip()
        except Exception as exc:
            return False, str(exc)

    def _run_gh(self, args: list[str], cwd: str) -> tuple[bool, str]:
        try:
            proc = subprocess.run(
                ["gh", *args],
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=45,
                check=False,
            )
            output = (proc.stdout or "") + (proc.stderr or "")
            return proc.returncode == 0, output.strip()
        except Exception as exc:
            return False, str(exc)

    def _build_improvement_note(self) -> str:
        interactions = self.store.latest_interactions(limit=8)
        history = "\n".join([f"- U: {u}\n  A: {a}" for u, a in interactions]) or "- нет данных"
        topics = ", ".join(self.store.active_topics(limit=8)) or "нет"

        prompt = (
            "Ты инженер по эволюции ассистента AVI. "
            "Сформируй JSON с полями: focus, actions, prompt_patch. "
            "focus: краткая цель на следующий цикл. "
            "actions: массив из 3 коротких практичных шагов. "
            "prompt_patch: 1-2 фразы для улучшения системного поведения.\n\n"
            f"Активные темы: {topics}\n"
            f"Последние взаимодействия:\n{history}\n"
        )

        raw = self.response_builder(prompt)
        match = re.search(r"\{[\s\S]*\}", raw)
        payload = match.group(0) if match else ""

        try:
            data = json.loads(payload) if payload else {}
        except Exception:
            data = {}

        focus = str(data.get("focus") or "Улучшать точность и краткость ответов").strip()
        actions = data.get("actions") or [
            "Уточнять формулировку ответа по контексту",
            "Укреплять связь ответа с памятью пользователя",
            "Снижать многословность при простых вопросах",
        ]
        actions = [str(x).strip() for x in actions][:3]
        prompt_patch = str(data.get("prompt_patch") or "Приоритет: краткий, практичный ответ с одним следующим шагом.").strip()

        self.store.upsert_knowledge("avi.evolution", "current_focus", focus[:120])
        self.store.upsert_knowledge("avi.evolution", "prompt_patch", prompt_patch[:240])

        return "\n".join([
            f"focus: {focus}",
            "actions:",
            *[f"- {x}" for x in actions],
            f"prompt_patch: {prompt_patch}",
        ])

    def _write_report(self, learned_records: int, sync_logs: list[str], note: str) -> str:
        now = dt.datetime.now()
        stamp = now.strftime("%Y%m%d-%H%M%S")
        report_dir = Path("reports/self_evolution")
        report_dir.mkdir(parents=True, exist_ok=True)
        report_path = report_dir / f"cycle-{stamp}.md"

        body = [
            f"# AVI Self-Evolution Cycle {stamp}",
            "",
            f"- Learned records: {learned_records}",
            f"- Knowledge size: {self.store.knowledge_count()}",
            "",
            "## Improvement Note",
            "",
            note,
            "",
            "## Sync Logs",
            "",
        ]
        body.extend([f"- {x}" for x in sync_logs[-20:]] or ["- no logs"])
        report_path.write_text("\n".join(body), encoding="utf-8")
        return str(report_path)

    def _git_cycle(self, report_path: str, title_hint: str) -> tuple[str | None, bool, str | None, list[str]]:
        notes: list[str] = []
        if not self.settings.self_evolution_git_enabled:
            return None, False, None, notes

        root = self._repo_root()
        if not root:
            notes.append("git: repo root not found")
            return None, False, None, notes

        # Не прерываем работу, если есть несохраненные правки пользователя.
        ok, status = self._run_git(["status", "--porcelain"], cwd=root)
        if not ok:
            notes.append("git: status failed")
            return None, False, None, notes

        ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        slug = self._safe_slug(title_hint)
        prefix = self.settings.self_evolution_branch_prefix or "avi-evolve/"
        branch = f"{prefix}{ts}-{slug}"[:120]

        ok, out = self._run_git(["checkout", "-b", branch], cwd=root)
        if not ok:
            notes.append(f"git: cannot create branch ({out})")
            return None, False, None, notes

        rel = os.path.relpath(report_path, root)
        self._run_git(["add", rel], cwd=root)
        ok, out = self._run_git(["commit", "-m", f"chore(evolution): {slug} {ts}"], cwd=root)
        if not ok:
            notes.append(f"git: commit skipped ({out})")
            self._run_git(["checkout", "main"], cwd=root)
            return branch, False, None, notes

        pushed = False
        pr_url: str | None = None
        has_remote, remote_out = self._run_git(["remote", "get-url", "origin"], cwd=root)

        if self.settings.self_evolution_auto_push and has_remote:
            ok, out = self._run_git(["push", "-u", "origin", branch], cwd=root)
            pushed = ok
            if not ok:
                notes.append(f"git: push failed ({out})")

        if pushed and self.settings.self_evolution_auto_pr:
            ok, auth = self._run_gh(["auth", "status"], cwd=root)
            if ok:
                ok, out = self._run_gh(
                    [
                        "pr",
                        "create",
                        "--draft",
                        "--title",
                        f"AVI evolution: {slug}",
                        "--body",
                        "Automated self-evolution cycle report.",
                        "--base",
                        "main",
                        "--head",
                        branch,
                    ],
                    cwd=root,
                )
                if ok:
                    lines = [x for x in out.splitlines() if x.strip().startswith("http")]
                    pr_url = lines[-1] if lines else None
                else:
                    notes.append(f"gh: pr create failed ({out})")
            else:
                notes.append(f"gh: not authenticated ({auth})")

        self._run_git(["checkout", "main"], cwd=root)
        return branch, pushed, pr_url, notes

    def run_cycle(self) -> EvolutionResult:
        providers = {
            "groq": self.settings.groq_api_key,
            "together": self.settings.together_api_key,
            "huggingface": self.settings.huggingface_api_key,
            "openai": self.settings.openai_api_key,
            "github": self.settings.github_api_key,
        }
        providers = {k: v for k, v in providers.items() if v}

        if providers:
            learned, logs = self.sync_manager.sync_with_cloud(providers)
        else:
            learned, logs = self.sync_manager.sync_once()

        note = self._build_improvement_note()
        report_path = self._write_report(learned, logs, note)

        focus = ""
        for line in note.splitlines():
            if line.startswith("focus:"):
                focus = line.replace("focus:", "", 1).strip()
                break

        branch, pushed, pr_url, git_notes = self._git_cycle(report_path, focus or "evolution")
        notes = logs[-5:] + git_notes

        return EvolutionResult(
            learned_records=learned,
            report_path=report_path,
            branch=branch,
            pushed=pushed,
            pr_url=pr_url,
            notes=notes,
        )
