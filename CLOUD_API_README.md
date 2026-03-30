# Облачные API для АВИ

## ТРИ СПОСОБА ПОДКЛЮЧИТЬ ОБЛАЧНЫЙ API

### СПОСОБ 1: Быстро (рекомендуется)

```bash
# 1. Откройте https://console.groq.com в браузере
# 2. Sign in через Google
# 3. API Keys -> Create API Key
# 4. Скопируйте ключ (начинается с gsk_)
# 5. Запустите скрипт:

python3 setup_cloud_api.py

# 6. Вставьте ключ когда скрипт спросит
# 7. Готово!
```

### СПОСОБ 2: Вручную отредактировать .env

Отредактируйте файл `.env` и добавьте:

```env
# Выберите один из провайдеров:

# Groq (рекомендуется)
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxx

# или Together
TOGETHER_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxx

# или Hugging Face
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxxxx

# Включить использование облачного API
USE_CLOUD_API=true
API_PROVIDER=groq
```

### СПОСОБ 3: Через переменные окружения

```bash
export GROQ_API_KEY="gsk_your_key_here"
export USE_CLOUD_API=true
export API_PROVIDER=groq

python avi_widget_app.py
```

## БЕСПЛАТНЫЕ КЛЮЧИ

Все эти провайдеры предоставляют БЕСПЛАТНЫЕ ключи:

| Провайдер | Бесплатно | Ссылка |
|-----------|----------|--------|
| **Groq** | 150K токен/месяц | https://console.groq.com |
| **Together** | $5/месяц | https://www.together.ai |
| **HuggingFace** | Limited tier | https://huggingface.co |
| **OpenAI** | $5 кредит | https://platform.openai.com |

## ЧТО ПОЛУЧИТЕ

Когда приключите облачный API:

✅ БЫСТРО: 0.5-2 сек ответы (вместо 5-30 сек на локальной Ollama)
✅ МОЩНО: Доступ к Mixtral, GPT-3.5, LLaMA и другим моделям
✅ УМНО: АВИ обучается от облачных LLM каждые 15 минут
✅ НАДЕЖНО: Автоматический fallback на локальную Ollama если облако недоступно

## ПОСЛЕ ПОДКЛЮЧЕНИЯ

```bash
# Перезагрузите АВИ
pkill avi_widget_app
python avi_widget_app.py

# АВИ будет использовать облачный API вместо локального!
# Это видно в логах: "☁️ Ответ от groq в 523ms"
```

## ТЕСТИРОВАНИЕ

```python
from src.local_ai_assistant.orchestrator import AssistantOrchestrator
from src.local_ai_assistant.config import load_settings

settings = load_settings()
avi = AssistantOrchestrator(settings)

# Тест
response = avi.handle("Привет")
print(response)

# В логах увидите:
# "☁️ Ответ от groq в 523ms"  <- облако работает!
```

## FALLBACK АВТОМАТИЧЕСКИЙ

Если облачный API недоступен или нет интернета:

```
Пользователь спрашивает
    ↓
Пробуем облачный API (если ключ установлен и интернет работает)
    ├─ Работает? ✓ Используем его (0.5-2 сек)
    └─ Не работает? ✗ Fallback на локальную Ollama (5-30 сек)
```

## РЕШЕНИЕ ПРОБЛЕМ

**Q: "Облачный API не работает"**
A: Проверьте:
1. Интернет: `ping 8.8.8.8`
2. Ключ в .env: `grep GROQ_API_KEY .env`
3. ОК в консоли Groq: https://console.groq.com/stats

**Q: "Медленно отвечает"**
A: Скорее всего используется локальная Ollama (облако недоступно). 
Это нормально, fallback работает. Проверьте логи.

**Q: "Как остановить использование облака"**
A: В .env установите: `USE_CLOUD_API=false`

## БОЛЬШЕ ИНФОРМАЦИИ

Смотрите:
- CLOUD_API_SETUP.md - подробная инструкция
- QUICK_API_SETUP.txt - быстрая установка
- setup_cloud_api.py - интерактивная настройка
