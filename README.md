# Том 5. Под капотом: Go Runtime, ядро Linux, железо и производительность

> Компилятор Go и SSA, планировщик GMP, netpoller, аллокатор mheap, Tricolor GC, Swiss Tables, новинки Go 1.25–1.27, глубокая архитектура CPU, Linux и сетевого стека, профилирование pprof и trace.

* **Серия:** `go-textbook-v2` (Том 5 из 7)
* **Входные требования:** Пройдены Тома 1–4 (уверенный промышленный Go, БД и распределённый бэкенд).
* **Целевая версия Go:** `Go 1.25–1.27`
* **Движок:** `html-textbook-engine` (100% Offline-First, сборка в `dist/` для `file:///` и GitHub Pages)

## Сквозной проект тома (`project/`)

TurboCache — высокопроизводительный in-memory KV-сервер с бинарным протоколом (разгон в 5–10× по pprof и trace)

Запуск тестов проекта:
```bash
cd project && go test ./...
```

## Сборка и проверка локально

```bash
python3 -m pip install -r requirements.txt
python3 -m engine.build --all --strict
python3 -m engine.audit --strict --no-mermaid-runtime
```

Открыть локально: `xdg-open dist/index.html`.
