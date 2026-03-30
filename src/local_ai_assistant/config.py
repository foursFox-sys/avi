from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Settings:
    # ⚡ РЕЖИМ МАКСИМАЛЬНОЙ СКОРОСТИ
    llm_base_url: str = "http://127.0.0.1:11434"
    llm_model: str = "qwen2.5:3b"  # ← стабильная потому что работает
    llm_timeout_sec: int = 45  # ← достаточно для qwen2.5:3b
    llm_temperature: float = 0.3  # ← Детерминировано, быстрее
    llm_max_tokens: int = 32  # ← короткие ответы
    llm_num_ctx: int = 2048  # ← безопасно
    
    # 🌐 ОБЛАЧНЫЕ API (если есть интернет)
    use_cloud_api: bool = True  # ← предпочитать облако если работает
    api_provider: str = "auto"  # auto, groq, together, huggingface, openai, github, ollama
    cloud_provider_order: list[str] | None = None
    groq_api_key: str | None = None
    together_api_key: str | None = None
    huggingface_api_key: str | None = None
    openai_api_key: str | None = None
    github_api_key: str | None = None
    github_model: str = "gpt-4o-mini"

    sync_enabled: bool = True  # ← ВКЛЮЧЕНО для обучения
    sync_urls: list[str] | None = None
    sync_interval_sec: int = 900  # Каждые 15 минут

    voice_enabled: bool = True  # ← ВКЛЮЧЕНО для микрофона
    tts_enabled: bool = True
    stt_language: str = "ru-RU"
    stt_backend: str = "vosk"
    vosk_model_path: str = "models/vosk-model-small-ru-0.22"

    allow_shell: bool = False  # ← ОТКЛЮЧЕНО (небезопасно, медленно)
    allow_browser: bool = False  # ← ОТКЛЮЧЕНО
    allow_app_control: bool = False  # ← ОТКЛЮЧЕНО
    require_confirmation_for_automation: bool = False
    shell_allowlist: list[str] | None = None
    app_allowlist: list[str] | None = None
    browser_host_allowlist: list[str] | None = None

    agent_max_steps: int = 1  # ← МИНИМУМ (один шаг вперёд)

    self_learning_enabled: bool = True
    self_evolution_enabled: bool = True
    self_evolution_interval_sec: int = 3600
    self_evolution_git_enabled: bool = True
    self_evolution_auto_push: bool = True
    self_evolution_auto_pr: bool = True
    self_evolution_branch_prefix: str = "avi-evolve/"



def _to_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_settings() -> Settings:
    load_dotenv()

    urls_raw = os.getenv("SYNC_URLS", "")
    sync_urls = [u.strip() for u in urls_raw.split(",") if u.strip()] or None
    shell_allowlist_raw = os.getenv("SHELL_ALLOWLIST", "")
    shell_allowlist = [x.strip() for x in shell_allowlist_raw.split(",") if x.strip()] or None
    app_allowlist_raw = os.getenv("APP_ALLOWLIST", "")
    app_allowlist = [x.strip() for x in app_allowlist_raw.split(",") if x.strip()] or None
    browser_host_allowlist_raw = os.getenv("BROWSER_HOST_ALLOWLIST", "")
    browser_host_allowlist = [x.strip().lower() for x in browser_host_allowlist_raw.split(",") if x.strip()] or None
    cloud_provider_order_raw = os.getenv("CLOUD_PROVIDER_ORDER", "groq,together,huggingface,openai,github")
    cloud_provider_order = [x.strip().lower() for x in cloud_provider_order_raw.split(",") if x.strip()] or None

    return Settings(
        llm_base_url=os.getenv("LLM_BASE_URL", "http://127.0.0.1:11434"),
        llm_model=os.getenv("LLM_MODEL", "qwen2.5:3b"),
        llm_timeout_sec=int(os.getenv("LLM_TIMEOUT_SEC", "45")),
        llm_temperature=float(os.getenv("LLM_TEMPERATURE", "0.3")),
        llm_max_tokens=int(os.getenv("LLM_MAX_TOKENS", "32")),
        llm_num_ctx=int(os.getenv("LLM_NUM_CTX", "2048")),
        use_cloud_api=_to_bool(os.getenv("USE_CLOUD_API"), True),
        api_provider=os.getenv("API_PROVIDER", "auto").strip().lower(),
        cloud_provider_order=cloud_provider_order,
        groq_api_key=os.getenv("GROQ_API_KEY") or os.getenv("AGENT_GROQ_API_KEY"),
        together_api_key=os.getenv("TOGETHER_API_KEY") or os.getenv("AGENT_TOGETHER_API_KEY"),
        huggingface_api_key=os.getenv("HUGGINGFACE_API_KEY") or os.getenv("AGENT_HUGGINGFACE_API_KEY"),
        openai_api_key=os.getenv("OPENAI_API_KEY") or os.getenv("AGENT_OPENAI_API_KEY"),
        github_api_key=(
            os.getenv("GITHUB_API_KEY")
            or os.getenv("GITHUB_TOKEN")
            or os.getenv("COPILOT_API_KEY")
            or os.getenv("AGENT_GITHUB_API_KEY")
            or os.getenv("AGENT_COPILOT_API_KEY")
        ),
        github_model=os.getenv("GITHUB_MODEL", "gpt-4o-mini").strip(),
        sync_enabled=_to_bool(os.getenv("SYNC_ENABLED"), True),
        sync_urls=sync_urls,
        sync_interval_sec=int(os.getenv("SYNC_INTERVAL_SEC", "900")),
        voice_enabled=_to_bool(os.getenv("VOICE_ENABLED"), True),
        tts_enabled=_to_bool(os.getenv("TTS_ENABLED"), True),
        stt_language=os.getenv("STT_LANGUAGE", "ru-RU"),
        stt_backend=os.getenv("STT_BACKEND", "vosk").strip().lower(),
        vosk_model_path=os.getenv("VOSK_MODEL_PATH", "models/vosk-model-small-ru-0.22"),
        allow_shell=_to_bool(os.getenv("ALLOW_SHELL"), False),
        allow_browser=_to_bool(os.getenv("ALLOW_BROWSER"), False),
        allow_app_control=_to_bool(os.getenv("ALLOW_APP_CONTROL"), False),
        require_confirmation_for_automation=_to_bool(os.getenv("REQUIRE_CONFIRMATION_FOR_AUTOMATION"), False),
        shell_allowlist=shell_allowlist,
        app_allowlist=app_allowlist,
        browser_host_allowlist=browser_host_allowlist,
        agent_max_steps=int(os.getenv("AGENT_MAX_STEPS", "1")),
        self_learning_enabled=_to_bool(os.getenv("SELF_LEARNING_ENABLED"), True),
        self_evolution_enabled=_to_bool(os.getenv("SELF_EVOLUTION_ENABLED"), True),
        self_evolution_interval_sec=int(os.getenv("SELF_EVOLUTION_INTERVAL_SEC", "3600")),
        self_evolution_git_enabled=_to_bool(os.getenv("SELF_EVOLUTION_GIT_ENABLED"), True),
        self_evolution_auto_push=_to_bool(os.getenv("SELF_EVOLUTION_AUTO_PUSH"), True),
        self_evolution_auto_pr=_to_bool(os.getenv("SELF_EVOLUTION_AUTO_PR"), True),
        self_evolution_branch_prefix=os.getenv("SELF_EVOLUTION_BRANCH_PREFIX", "avi-evolve/").strip() or "avi-evolve/",
    )
