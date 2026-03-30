#!/usr/bin/env python3
import time
from src.local_ai_assistant.config import load_settings
from src.local_ai_assistant.orchestrator import AssistantOrchestrator
from src.local_ai_assistant.memory_store import MemoryStore

s = load_settings()
a = AssistantOrchestrator(s)
store = MemoryStore()

test_queries = [
    "привет",
    "что такое алгоритм",
    "объясни дедлайн",
    "помоги с кодом",
]

print('🧪 Тестирование понимания слов с новой базой:\n')

for query in test_queries:
    start = time.time()
    response = a.handle(query)
    elapsed = round(time.time() - start, 2)
    short_resp = response[:100] + '...' if len(response) > 100 else response
    print(f'Q: {query}')
    print(f'A: {short_resp}')
    print(f'⏱️  {elapsed}s\n')

print('✅ Тестирование завершено')
