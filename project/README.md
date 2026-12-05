# Сквозной проект · Том 5 · `TurboCache`

**Проект:** `TurboCache` — высокопроизводительный in-memory key-value сервер на Go 1.27 (0 внешних зависимостей) с бинарным протоколом `TCBP`, шардированием, TTL под `testing/synctest`, `sync.Pool` + `weak.Pointer`, cache-line padding, настройкой сокетов Linux (`SO_REUSEPORT` / `TCP_NODELAY`), конвейерным I/O (pipelining) и встроенным `runtime/trace.FlightRecorder`.

## Структура шагов эволюции

| Каталог | Модуль учебника | Что добавлено |
|---|---|---|
| `step01/` | Модуль 1 | Наивный TCP KV-сервер: единый `sync.Mutex`, `map[string][]byte`, построчный JSON |
| `step02/` | Модуль 2 | 64 шарда (`FNV-1a`), `sync.RWMutex`, TTL eviction, детерминированные тесты в `testing/synctest` |
| `step03/` | Модуль 3 | `sync.Pool` с ограничением ёмкости, плоская `noscan`-арена, `weak.Pointer` + `runtime.AddCleanup` |
| `step04/` | Модуль 4 | Бинарный протокол `TCBP`, zero-alloc парсер, безопасный read-only `unsafe.String` |
| `step05/` | Модуль 5 | Выравнивание счётчиков и шардов по 64-байтной кэш-линии + честный бенчмарк False Sharing |
| `step06/` | Модуль 6 | `net.ListenConfig.Control` (`SO_REUSEADDR`/`SO_REUSEPORT`), `net.Buffers` (`writev`), пул `bufio` |
| `step07/` | Модуль 7 | Pipelining (`br.Buffered() == 0`), жёсткие дедлайны чтения/записи, лимит размера фрейма |
| `step08/` | Модуль 9 | `runtime/metrics`, `goroutineleak` проверка, триггерный `runtime/trace.FlightRecorder` |
| `final/` | Модуль 10 | Интегрированный `TurboCache` + CLI `final/cmd/turbocache` + `bench_compare_test.go` |

## Проверка и замеры (Go 1.27.1, `12th Gen Intel Core i9-12900K`)

Запуск тестов с детектором гонок:
```bash
go vet ./...
go test -race -count=1 ./...
```

Запуск сравнительных бенчмарков:
```bash
go test -bench='Benchmark(Store|TCP)' -benchmem -count=3 ./final
go test -bench='BenchmarkCounters' -benchmem -count=3 ./step05
```

Реальные измеренные показатели (`go1.27.1 linux/amd64`):

| Сценарий | Время | Память на операцию | Аллокации | Ускорение |
|---|---:|---:|---:|---:|
| `BenchmarkStoreStep01_Parallel` | ~96.2 нс/оп | 64 Б/оп | 1 alloc/оп | 1.0× |
| `BenchmarkStoreFinal_Parallel` | ~26.1 нс/оп | **0 Б/оп** | **0 alloc/оп** | **~3.7×** |
| `BenchmarkTCPStep01_Loopback` (JSON/TCP) | ~7 430 нс/оп | 716 Б/оп | 13 alloc/оп | 1.0× |
| `BenchmarkTCPFinal_Loopback` (TCBP 1 op) | ~5 350 нс/оп | **0 Б/оп** | **0 alloc/оп** | ~1.4× |
| `BenchmarkTCPFinal_Pipelined` (TCBP batch 16) | ~6 740 нс / 16 ops (**~421 нс/оп**) | **0 Б/оп** | **0 alloc/оп** | **~17.6×** |
| `BenchmarkCountersUnpadded` (False Sharing) | ~6.41 нс/оп | 0 Б/оп | 0 alloc/оп | 1.0× |
| `BenchmarkCountersPadded` (64B Cache Line) | ~0.31 нс/оп | 0 Б/оп | 0 alloc/оп | **~20.6×** |
