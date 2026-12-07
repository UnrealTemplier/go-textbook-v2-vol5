# Том 5. Под капотом: Go Runtime, ядро Linux, железо и производительность

> Компилятор Go, SSA и Plan 9 asm, ABIInternal, планировщик GMP и Container-Aware `GOMAXPROCS`, аллокатор `mheap` (`SizeSpecializedMalloc`), Tricolor и **Green Tea GC**, **Swiss Tables**, `weak.Pointer`/`AddCleanup`/`unique`, `testing/synctest`, архитектура CPU и кэшей, ядро Linux и `epoll`/Zero-Copy, сетевой стек (TCP/BBR/QUIC/kTLS/XDP), профилирование `for b.Loop()` / `pprof` / **Execution Tracer v2** / `FlightRecorder` / **`goroutineleak`** и отладка в Delve с DWARF 5.

* **Версия:** `0.9.0` (контент, сквозной проект и иллюстрации собраны и проверены; впереди Фактчек v5 → `1.0.0`)
* **Серия:** `go-textbook-v2` (Том 5 из 7)
* **Входные требования:** Пройдены Тома 1–4 (уверенный промышленный Go, базы данных, промышленный бэкенд, распределённые системы).
* **Целевая версия Go:** `Go 1.25–1.27` (`go 1.27` в `project/go.mod`)
* **Объём:** 10 модулей, 114 уроков (+ 10 вводных страниц разделов `00. О разделе.md` = 124 страницы, 238 тыс. слов), 175 диаграмм Mermaid и 50 инженерных SVG-иллюстраций (10 обложек разделов + 40 технических схем).
* **Движок:** `html-textbook-engine` v1.19.0 (100% Offline-First, сборка в `dist/` для `file:///` и GitHub Pages)

---

## Содержание тома (10 линейных модулей)

| № | Раздел | Уроков | Ключевые темы | Шаг `TurboCache` |
|---:|---|---:|---|---|
| **1** | Компилятор Go, SSA, ассемблер Plan 9 и устройство бинарника | 10 | `rt0_go`, `syntax`/`types2`/`ir`, SSA/BCE, Plan 9 asm, `ABIInternal` без `RDX`, open-coded `defer`, `.gopclntab`, DWARF 5, `pwrite` linker | `step01/` |
| **2** | Планировщик GMP, горутины, примитивы синхронизации и модель памяти | 13 | `m.g0`, LRQ 256/`runqputslow`, `sysmon`, cgroups `GOMAXPROCS`, `CMPQ SP, 16(R14)`, `hchan`/`select`, `WaitGroup.Go`, `sync/atomic`, TSan v2, `testing/synctest` | `step02/` |
| **3** | Память Go — Escape Analysis, аллокатор mheap, Tricolor и Green Tea GC | 12 | `maxStackVarSize`, 68 size / 136 span classes, Tiny `alignUp` + `SizeSpecializedMalloc`, `sync.Pool`, Hybrid Write Barrier, **Green Tea GC**, `GOMEMLIMIT`, `MADV_DONTNEED`, `weak`/`AddCleanup`/`unique` | `step03/` |
| **4** | Структуры данных Go, Swiss Tables, система типов, reflect, unsafe и cgo | 12 | `growslice`, `.rodata`, **Swiss Tables** (`internal/runtime/maps`), `HashTrieMap`, `eface`/`iface`, `GCShape`, `ABIWrapper`, 6 правил `unsafe`, `entersyscall`/`cgo`, новинки Go 1.27 (`new(expr)`, `errors.AsType`, `json/v2`, `simd/archsimd`) | `step04/` |
| **5** | Архитектура CPU, кэши и аппаратная модель памяти глазами Go | 13 | OoO/ROB, Branchless, SIMD, L1/L2/L3 (64 Б), **False Sharing** (честный замер `20.6×`), TSO vs ARM64, `fieldalignment`, MMU/TLB/Huge Pages, NUMA/чиплеты, `[]Entry` vs `[]*Entry` | `step05/` |
| **6** | Ядро Linux и системное программирование глазами Go | 12 | `syscalls`/`vDSO`, `clone3`/CoW/EEVDF, `mmap`/OOM, `futex`, `gsignal`, `epoll` + `netpoller`, VFS, честный Zero-Copy (`sendfile`/`splice`), NVMe/DMA, `namespaces`/`cgroups v2`, `strace`/`perf`/`eBPF` | `step06/` |
| **7** | Глубокий сетевой стек Linux, TCP, QUIC и сеть глазами Go | 10 | NIC/DMA/NAPI/`sk_buff`/RSS, L2/L3, SYN/Accept Queue, Cubic vs BBR, Nagle+Delayed ACK, `TIME_WAIT`/Slowloris, QUIC/HTTP/3, `net.Resolver`/kTLS, `http.Transport`, XDP/`ss`/`tcpdump` | `step07/` |
| **8** | Методология измерений, бенчмаркинг b.Loop и CPU-профилирование | 11 | Амдал/Литтл/перцентили, `for b.Loop()`, DCE/KeepAlive/без `StopTimer` в цикле, `benchstat`, `SIGPROF` 100 Гц, Flamegraph, AST/IR `inlineMaxBudget = 80`, PGO, open-loop | Профили + PGO |
| **9** | Профилирование памяти, блокировок, Execution Tracer v2 и FlightRecorder | 11 | `alloc_space`/`inuse_space`, правда о `?seconds=30`, **`goroutineleak` (1.26+)**, `block` vs `mutex`, **Tracer v2**, `FlightRecorder`, `runtime/metrics`, zero-alloc/`Buffer.Peek` | `step08/` |
| **10** | Глубокая отладка Delve, Core Dumps, Production Performance и финал TurboCache | 10 | Стратегия отладки, `dlv` + DWARF 5, `GOTRACEBACK=crash` + `dlv core`, `-race`/`SIGQUIT`, дерево Latency RCA, Continuous Profiling, Capacity Planning, антипаттерны, финал `TurboCache` | `final/` |

---

## Практика и сквозной проект (`project/` + два Git-репозитория)

Том использует двухрепозиторный стандарт практики:
* **Тетрадь упражнений и экспериментов:** `~/go-textbook-v2-practice-vol5/` (`module practice/vol5`, неизменяемые подпапки `m01/`..`m10/`).
* **Сквозной проект читателя:** `~/turbocache/` (`module turbocache`), развивающийся по веткам и тегам `v0.1.0-step01`..`v0.8.0-step08`, `v1.0.0`.
* **Эталонный снимок проекта в учебнике:** `project/` (`step01/`..`step08/`, `final/`).

Подтверждённые замеры `TurboCache` (`go1.27.1 linux/amd64`, Intel Core i9-12900K):
* `BenchmarkStoreStep01_Parallel` → `BenchmarkStoreFinal_Parallel`: `~96.2 нс/оп, 64 Б/оп, 1 alloc/оп` → **`~26.1 нс/оп, 0 Б/оп, 0 alloc/оп`** (**~3.7×**).
* `BenchmarkTCPStep01_Loopback` → `BenchmarkTCPFinal_Pipelined` (batch 16): `~7 430 нс/оп, 716 Б/оп, 13 alloc/оп` → **`~421 нс/оп, 0 Б/оп, 0 alloc/оп`** (**~17.6×**).
* `BenchmarkCountersUnpadded` → `BenchmarkCountersPadded`: `~6.41 нс/оп` → **`~0.31 нс/оп`** (**~20.6×**).

Запуск тестов и бенчмарков проекта:
```bash
cd project && go vet ./... && go test -race -count=1 ./...
go test -bench='Benchmark(Store|TCP)' -benchmem -count=3 ./final
```

## Сборка и строгая проверка

```bash
python3 -m pip install -r requirements.txt
python3 book/tools/check_style_vol5.py sources
python3 book/tools/verify_go_snippets.py sources
python3 -m engine.build --all --strict
python3 -m engine.audit --strict --katex-runtime       # локально (нужен Firefox)
python3 -m engine.audit --strict --no-mermaid-runtime  # базовый аудит (как в CI)
```

Открыть локально: `xdg-open dist/index.html`.
