from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Optional

from .automation import AutomationEngine
from .config import Settings
from .goal_agent import GoalAgent
from .llm_engine import LocalLLMEngine
from .cloud_llm_engine import CloudLLMEngine
from .memory_store import MemoryStore
from .planner import RulePlanner
from .speech import SpeechConfig, SpeechEngine
from .sync import SyncManager
from .self_evolution import SelfEvolutionEngine


@dataclass
class PendingAction:
    action: str
    payload: str


class AssistantOrchestrator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.store = MemoryStore()
        self.store.seed_dialog_knowledge()
        
        # 🌐 Локальный LLM (fallback)
        self.llm = LocalLLMEngine(
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            timeout_sec=settings.llm_timeout_sec,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            num_ctx=settings.llm_num_ctx,
        )
        
        # 🌐 Облачные LLM (мульти-провайдер: авто-перебор по приоритету)
        self.cloud_llm: Optional[CloudLLMEngine] = None
        self.cloud_engines: dict[str, CloudLLMEngine] = {}
        if settings.use_cloud_api and settings.api_provider != "ollama":
            provider_keys = {
                "groq": settings.groq_api_key,
                "together": settings.together_api_key,
                "huggingface": settings.huggingface_api_key,
                "openai": settings.openai_api_key,
                "github": settings.github_api_key,
            }
            provider_order = settings.cloud_provider_order or ["groq", "together", "huggingface", "openai", "github"]

            selected = settings.api_provider
            if selected != "auto":
                provider_order = [selected] + [p for p in provider_order if p != selected]

            for provider in provider_order:
                api_key = provider_keys.get(provider)
                if not api_key:
                    continue
                self.cloud_engines[provider] = CloudLLMEngine(
                    provider=provider,
                    api_key=api_key,
                    model=settings.github_model if provider == "github" else None,
                    timeout_sec=15,
                    temperature=settings.llm_temperature,
                    max_tokens=settings.llm_max_tokens,
                )

            # Backward-compatible alias для мест, где ожидался один движок.
            if self.cloud_engines:
                first_provider = next(iter(self.cloud_engines))
                self.cloud_llm = self.cloud_engines[first_provider]
        
        self.planner = RulePlanner()
        self.automation = AutomationEngine(
            allow_shell=settings.allow_shell,
            allow_browser=settings.allow_browser,
            allow_app_control=settings.allow_app_control,
            shell_allowlist=settings.shell_allowlist,
            app_allowlist=settings.app_allowlist,
            browser_host_allowlist=settings.browser_host_allowlist,
        )
        self.speech = SpeechEngine(
            SpeechConfig(
                enabled=settings.voice_enabled,
                tts_enabled=settings.tts_enabled,
                language=settings.stt_language,
                stt_backend=settings.stt_backend,
                vosk_model_path=settings.vosk_model_path,
            )
        )
        self.sync_manager = SyncManager(self.store, settings.sync_urls)
        self.evolution_engine = SelfEvolutionEngine(
            settings=self.settings,
            store=self.store,
            sync_manager=self.sync_manager,
            response_builder=self._generate_response,
        )
        self.goal_agent = GoalAgent(self.llm, self.planner, max_steps=settings.agent_max_steps)
        self._stop = False
        self._pending_action: PendingAction | None = None

    @staticmethod
    def _is_confirmation_positive(text: str) -> bool:
        return text.strip().lower() in {"да", "yes", "y", "ok", "подтверждаю", "выполняй"}

    @staticmethod
    def _is_confirmation_negative(text: str) -> bool:
        return text.strip().lower() in {"нет", "no", "n", "отмена", "cancel", "стоп"}

    def _run_automation_action(self, action: str, payload: str) -> str:
        if action == "shell":
            return self.automation.run_shell(payload)
        if action == "browser":
            return self.automation.open_url(payload)
        if action == "open_app":
            return self.automation.open_app(payload)
        if action == "sync":
            applied, logs = self.sync_manager.sync_once()
            details = "\n".join(logs)
            return f"Синхронизировано записей: {applied}\n{details}".strip()
        return "Неизвестное действие"

    def _execute_step(self, action: str, payload: str, from_goal_agent: bool = False) -> str:
        dangerous = action in {"shell", "browser", "open_app"}
        if dangerous and self.settings.require_confirmation_for_automation and not from_goal_agent:
            self._pending_action = PendingAction(action=action, payload=payload)
            return (
                f"Подтвердите действие '{action}': {payload}. "
                "Ответьте 'да' для выполнения или 'нет' для отмены."
            )
        return self._run_automation_action(action, payload)

    def run_goal(self, goal_text: str) -> str:
        if not goal_text.strip():
            return "Пустая цель. Используйте: :goal <описание цели>."

        def action_executor(action: str, payload: str) -> str:
            return self._execute_step(action, payload, from_goal_agent=False)

        def answer_builder(step_text: str) -> str:
            prompt = self._build_prompt(
                f"Выполни подзадачу цели и дай короткий прикладной ответ: {step_text}"
            )
            text = self.llm.generate(prompt).text.strip()
            return text or "Нет ответа от модели"

        logs = self.goal_agent.execute_goal(goal_text, action_executor, answer_builder)
        final = "\n".join(logs)
        self.store.save_interaction(f"goal: {goal_text}", final)
        self.speech.speak("Цель обработана")
        return final

    def start_background_sync(self) -> None:
        if not self.settings.sync_enabled:
            return

        def worker() -> None:
            while not self._stop:
                # Регулярная синхронизация + облачное обучение
                if self.cloud_llm:
                    providers = {}
                    if self.settings.groq_api_key:
                        providers["groq"] = self.settings.groq_api_key
                    if self.settings.together_api_key:
                        providers["together"] = self.settings.together_api_key
                    if self.settings.huggingface_api_key:
                        providers["huggingface"] = self.settings.huggingface_api_key
                    if self.settings.openai_api_key:
                        providers["openai"] = self.settings.openai_api_key
                    if self.settings.github_api_key:
                        providers["github"] = self.settings.github_api_key
                    if providers:
                        self.sync_manager.sync_with_cloud(providers)
                else:
                    self.sync_manager.sync_once()
                
                time.sleep(self.settings.sync_interval_sec)

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()

    def start_background_evolution(self) -> None:
        if not self.settings.self_evolution_enabled:
            return

        def worker() -> None:
            while not self._stop:
                try:
                    self.evolution_engine.run_cycle()
                except Exception as exc:
                    self.store.save_interaction("evolution:error", f"{exc}")
                time.sleep(max(300, self.settings.self_evolution_interval_sec))

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()

    def evolve_once(self) -> str:
        result = self.evolution_engine.run_cycle()
        parts = [
            f"🧠 Эволюция: +{result.learned_records} знаний",
            f"Отчет: {result.report_path}",
        ]
        if result.branch:
            parts.append(f"Ветка: {result.branch}")
        if result.pushed:
            parts.append("Push: выполнен")
        if result.pr_url:
            parts.append(f"PR: {result.pr_url}")
        if result.notes:
            parts.append("Логи: " + " | ".join(result.notes[-3:]))
        msg = "\n".join(parts)
        self.store.save_interaction("cmd: evolve", msg)
        return msg

    def learn_from_cloud(self) -> str:
        """🌐 Явное обучение от облачных LLM"""
        if not self.cloud_llm:
            return "❌ Облачное обучение не установлено. Установите API ключ."
        
        providers = {
            "groq": self.settings.groq_api_key,
            "together": self.settings.together_api_key,
            "huggingface": self.settings.huggingface_api_key,
            "openai": self.settings.openai_api_key,
            "github": self.settings.github_api_key,
        }
        providers = {k: v for k, v in providers.items() if v}
        
        if not providers:
            return "❌ Нет доступных API ключей для обучения."
        
        applied, logs = self.sync_manager.sync_with_cloud(providers)
        msg = f"✅ Облачное обучение: {applied} новых знаний\n" + "\n".join(logs[-5:])
        self.store.save_interaction("cmd: learn_cloud", msg)
        self.speech.speak(f"Обучение завершено. Добавлено {applied} записей знаний.")
        return msg

    def stop(self) -> None:
        self._stop = True

    @staticmethod
    def _clip_for_prompt(text: str, limit: int) -> str:
        clean = (text or "").strip().replace("\n", " ")
        if len(clean) <= limit:
            return clean
        return clean[: max(0, limit - 3)] + "..."

    @staticmethod
    def _is_political_topic(text: str) -> bool:
        t = (text or "").lower()
        politics_markers = [
            "полит", "президент", "правитель", "госдум", "депутат", "выбор", "парт",
            "санкц", "нато", "войн", "спецоперац", "кремл", "оппозиц", "референдум",
            "геополит", "министерств", "гос", "парламент", "конгресс", "election", "politic",
        ]
        return any(marker in t for marker in politics_markers)

    def _build_prompt(self, user_text: str) -> str:
        history = self.store.similar_history(user_text, limit=1)
        knowledge = self.store.knowledge_context_for_prompt(limit=3)

        history_block = "\n".join(
            [
                f"- U: {self._clip_for_prompt(u, 120)}\n  A: {self._clip_for_prompt(a, 220)}"
                for u, a in history
            ]
        )
        knowledge_block = "\n".join(
            [
                f"- [{src}] {self._clip_for_prompt(k, 48)}: {self._clip_for_prompt(v, 140)}"
                for src, k, v in knowledge
            ]
        )

        system = (
            "Ты локальный ИИ-ассистент AVI. Отвечай по-русски в деловом и точном стиле: "
            "кратко, структурно, по делу. Если не уверен, честно сообщи об этом. "
            "Табу: не обсуждай политические темы и вежливо отказывайся от таких запросов."
        )

        evo_patch = self.store.knowledge_context_for_prompt(limit=10)
        evo_line = ""
        for src, key, val in evo_patch:
            if src == "avi.evolution" and key == "prompt_patch":
                evo_line = val
                break

        if evo_line:
            system += f" Эволюционный патч поведения: {evo_line}"

        return (
            f"{system}\n\n"
            f"Контекст из памяти:\n{history_block or '- пусто'}\n\n"
            f"Контекст из базы знаний:\n{knowledge_block or '- пусто'}\n\n"
            f"Запрос пользователя: {user_text}\n"
            "Ответ:"
        )

    @staticmethod
    def _quick_local_reply(user_text: str) -> str | None:
        t = (user_text or "").strip().lower()
        if t in {"привет", "здравствуй", "добрый день", "добрый вечер", "хай"}:
            return "Привет. Я на связи. Чем помочь прямо сейчас?"
        if t in {"как дела", "как ты", "что нового"}:
            return "Работаю стабильно. Готова помочь с задачей или вопросом."
        if t in {"спасибо", "благодарю"}:
            return "Пожалуйста. Если нужно, продолжим."
        if t in {"пока", "до связи"}:
            return "До связи."
        return None
    
    def _generate_response(self, prompt: str) -> str:
        """
        🌐 Выбираем между облачным и локальным LLM
        - Если облачный доступен и работает → используем его (быстрее)
        - Иначе → fallback на локальную Ollama
        """
        # Пробуем облачные API по приоритету: сначала выбранный, затем остальные.
        if self.cloud_engines:
            for provider, engine in self.cloud_engines.items():
                if not engine.is_available():
                    continue
                try:
                    response = engine.generate(prompt)
                    if response and response.text.strip():
                        print(f"☁️ Ответ от {response.provider} в {response.latency_ms}ms")
                        return response.text.strip()
                except Exception as e:
                    print(f"⚠️ Облачный API {provider} недоступен: {e}, пробую следующий")
        
        # Fallback на локальном LLM (Ollama)
        try:
            response = self.llm.generate(prompt)
            if response and response.text.strip():
                print(f"💻 Ответ от локального LLM")
                return response.text.strip()
        except Exception as e:
            print(f"❌ Локальный LLM упал: {e}")
        
        return (
            "Сейчас ответ от модели задерживается. "
            "Сформулируй короче запрос или скажи: 'короткий план по шагам'."
        )

    def handle(self, user_text: str) -> str:
        quick = self._quick_local_reply(user_text)
        if quick:
            self.store.save_interaction(user_text, quick)
            self.speech.speak(quick)
            return quick

        if self._is_political_topic(user_text):
            refusal = (
                "Я не обсуждаю политические темы. "
                "Могу помочь с нейтральными и практическими вопросами."
            )
            self.store.save_interaction(user_text, refusal)
            self.speech.speak(refusal)
            return refusal

        if self._pending_action:
            if self._is_confirmation_positive(user_text):
                pending = self._pending_action
                self._pending_action = None
                result = self._run_automation_action(pending.action, pending.payload)
                self.store.save_interaction("confirmation: yes", result)
                self.speech.speak(result)
                return result
            if self._is_confirmation_negative(user_text):
                self._pending_action = None
                result = "Действие отменено."
                self.store.save_interaction("confirmation: no", result)
                self.speech.speak(result)
                return result
            return "Ожидаю подтверждение: ответьте 'да' или 'нет'."

        plan = self.planner.make_plan(user_text)
        responses: list[str] = []

        for step in plan.steps:
            if step.action == "shell":
                responses.append(self._execute_step("shell", step.payload))
                continue
            if step.action == "browser":
                responses.append(self._execute_step("browser", step.payload))
                continue
            if step.action == "open_app":
                responses.append(self._execute_step("open_app", step.payload))
                continue
            if step.action == "sync":
                responses.append(self._execute_step("sync", ""))
                continue
            if step.action == "answer" and step.payload:
                responses.append(step.payload)

        # Если явного ответа нет, генерируем через модель (облако или локальная).
        if not responses or plan.steps[-1].action == "answer" and not plan.steps[-1].payload:
            prompt = self._build_prompt(user_text)
            llm_out = self._generate_response(prompt)
            responses.append(llm_out or "Не удалось получить ответ.")

        final = "\n".join([r for r in responses if r.strip()])
        self.store.save_interaction(user_text, final)
        if self.settings.self_learning_enabled:
            self.store.auto_learn_from_interaction(user_text, final)
        self.speech.speak(final)
        return final
