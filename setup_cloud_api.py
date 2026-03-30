#!/usr/bin/env python3
"""
🔑 Интерактивная настройка облачных API ключей для АВИ
"""
import os
from pathlib import Path


def _set_or_append_env(content: str, key: str, value: str) -> str:
    lines = content.split("\n")
    found = False
    for i, line in enumerate(lines):
        if line.startswith(f"{key}="):
            lines[i] = f"{key}={value}"
            found = True
            break
    if not found:
        if lines and lines[-1].strip() != "":
            lines.append("")
        lines.append(f"{key}={value}")
    return "\n".join(lines)


def setup_api_keys():
    print("""
╔════════════════════════════════════════════════════════════════╗
║   🌐 ОБЛАЧНЫЕ API КЛЮЧИ ДЛЯ АВИ                               ║
║   Получите БЕСПЛАТНЫЕ ключи и подключите их                   ║
╚════════════════════════════════════════════════════════════════╝

Все провайдеры предлагают БЕСПЛАТНЫЕ tier'ы:
  ⭐ Groq: 150K токенов/месяц (самый быстрый!)
  🤝 Together: $5/месяц бесплатно
  🤗 Hugging Face: бесплатный tier
  🔓 OpenAI: $5 кредит на начало

═══════════════════════════════════════════════════════════════════
    """)
    
    providers = {
        "groq": {
            "name": "Groq (рекомендуется)",
            "url": "https://console.groq.com",
            "steps": "1. Открыть ссылку\n2. Вход через Google/GitHub\n3. API Keys\n4. Скопировать ключ",
        },
        "together": {
            "name": "Together.ai",
            "url": "https://www.together.ai",
            "steps": "1. Открыть ссылку\n2. Sign up\n3. Скопировать API Token",
        },
        "huggingface": {
            "name": "Hugging Face",
            "url": "https://huggingface.co",
            "steps": "1. Открыть ссылку\n2. Sign up\n3. Settings > Access Tokens",
        },
        "openai": {
            "name": "OpenAI",
            "url": "https://platform.openai.com/api-keys",
            "steps": "1. Открыть ссылку\n2. Sign up\n3. Create new API key",
        },
        "github": {
            "name": "GitHub Models / Copilot",
            "url": "https://github.com/settings/tokens",
            "steps": "1. Открыть ссылку\n2. Создать token с доступом к Models\n3. Вставить как GITHUB_TOKEN",
        },
    }
    
    print("\n📋 ВЫБЕРИ ПРОВАЙДЕР:\n")
    for i, (code, info) in enumerate(providers.items(), 1):
        print(f"{i}. {info['name']}")
        print(f"   Ссылка: {info['url']}")
        print(f"   Шаги: {info['steps'].replace(chr(10), chr(10) + '   ')}")
        print()
    
    print("\n─" * 60)
    print("⏱️  БЫСТРЫЙ СПОСОБ (рекомендуется):")
    print("1. Откройте в браузере: https://console.groq.com")
    print("2. Страница автоматически просит вход")
    print("3. Вход через Google (кнопка сверху)")
    print("4. Слева нажмите 'API Keys'")
    print("5. Скопируйте весь ключ (начиная с 'gsk_')")
    print("6. Вернитесь сюда и вставьте ключ")
    print("─" * 60)
    print()
    
    # Интерактивный ввод ключей
    keys = {}
    
    print("🔑 ВВОДИ СВОИ КЛЮЧИ (нажимай Enter если пропускаешь):\n")
    
    groq_key = input("Groq API Key (gsk_...): ").strip()
    if groq_key:
        keys["GROQ_API_KEY"] = groq_key
        print("✅ Groq сохранен")
    
    together_key = input("\nTogether API Key (опционально): ").strip()
    if together_key:
        keys["TOGETHER_API_KEY"] = together_key
        print("✅ Together сохранен")
    
    hf_key = input("\nHugging Face API Key (опционально): ").strip()
    if hf_key:
        keys["HUGGINGFACE_API_KEY"] = hf_key
        print("✅ Hugging Face сохранен")
    
    openai_key = input("\nOpenAI API Key (опционально): ").strip()
    if openai_key:
        keys["OPENAI_API_KEY"] = openai_key
        print("✅ OpenAI сохранен")

    github_key = input("\nGitHub/Copilot Token (опционально): ").strip()
    if github_key:
        keys["GITHUB_TOKEN"] = github_key
        print("✅ GitHub/Copilot сохранен")
    
    if not keys:
        print("\n❌ Ключи не введены!")
        return False
    
    # Обновляем .env
    print("\n📝 Обновляю .env файл...")
    env_path = Path(".env")
    
    if env_path.exists():
        content = env_path.read_text()
    else:
        content = ""
    
    # Обновляем каждый ключ
    for key, value in keys.items():
        content = _set_or_append_env(content, key, value)
    
    # Включаем облако и мульти-провайдерный режим.
    content = _set_or_append_env(content, "USE_CLOUD_API", "true")
    content = _set_or_append_env(content, "API_PROVIDER", "auto")
    content = _set_or_append_env(content, "CLOUD_PROVIDER_ORDER", "groq,together,huggingface,openai,github")
    
    env_path.write_text(content if content.endswith("\n") else content + "\n")
    
    print("✅ .env файл обновлен!")
    print()
    print("═" * 60)
    print(f"✨ Установлено {len(keys)} ключей:")
    for key in keys:
        print(f"  ✓ {key} = {keys[key][:20]}...")
    print("═" * 60)
    print()
    print("🎉 АВИ готова использовать облачные API!")
    print("   Перезагружу приложение...")
    print()
    
    return True


if __name__ == "__main__":
    if setup_api_keys():
        print("💡 Совет: Перезагрузите АВИ чтобы изменения вступили в силу")
        print("👉 python avi_widget_app.py")
    else:
        print("\n⚠️  Пропустили установку ключей")
        print("Можно всегда вернуться сюда: python setup_cloud_api.py")
