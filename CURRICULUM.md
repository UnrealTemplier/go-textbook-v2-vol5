# Детальное оглавление Тома 5 (`go-textbook-v2-vol5`)

> **Название тома:** Том 5. Под капотом: Go Runtime, ядро Linux, железо и производительность  
> **Целевая версия Go:** `Go 1.25–1.27` (`go 1.27` в `project/go.mod`, с прослеживанием эволюции `1.22 → 1.27`)  
> **Сквозной проект:** `TurboCache` (`project/step01/` … `project/step08/`, `project/final/`) — высокопроизводительный in-memory KV-сервер с бинарным протоколом `TCBP`, шардированием, `sync.Pool`, `weak.Pointer`, cache-line padding, `writev`/socket tuning, pipelining и встроенным `FlightRecorder`, ускоренный в **5–10×+** относительно наивного `step01/` и проверенный по приборам `pprof`, `trace`, `benchstat`. Все пакеты проходят `go vet ./...` и `go test -race -count=1 ./...` без внешних зависимостей.  
> **Объём:** 10 модулей, **114 уроков** (+ 10 вводных страниц разделов `00. О разделе.md` = **124 файла**). Бюджет урока: **1 500–2 300 слов**, 2–3 упражнения с `> [!solution]` и врезки `> [!practice] Попробуй руками`.  
> **Стандарты стиля:** `../STYLE_GUIDE.md` (65% GoPL / 25% UNIX Memoir / 10% Петцольд), `../QUOTES_BANK.md`, автопроверка `book/tools/check_style_vol5.py` и `book/tools/verify_go_snippets.py`.  
> **Практика читателя (двухрепозиторный стандарт):** тетрадь `~/go-textbook-v2-practice-vol5/` (`module practice/vol5`, неизменяемые подпапки `mXX/YY-slug/NN-...`) + отдельный Git-репозиторий проекта `~/turbocache/` (`module turbocache`, ветки `feat/*` и теги `v0.1.0-step01`..`v0.8.0-step08`, `v1.0.0`).

---

## Карта вводимых понятий и доноров по модулям (линейный контракт)

| Модуль | Каталог в `sources/` | Уроков | Источники-доноры и фокус | Шаг `TurboCache` |
|---:|---|---:|---|---|
| **1** | `1. Компилятор Go, SSA, ассемблер Plan 9 и устройство бинарника` | 10 | М7 (ст. 1–7, 39, 44–45) + М6 (ст. 47) + М7 scout (#1, #4, #6, #10, #18, #21, #27, #30, #32) + DWARF 5 | `step01/` |
| **2** | `2. Планировщик GMP, горутины, примитивы синхронизации и модель памяти` | 13 | М7 (ст. 8–17, 42–43, 46) + М5 (ст. 35, 37) + М6 (`sync_atomic`) + М16.06 (теория) + `GOMAXPROCS` cgroups (1.25), `WaitGroup.Go`, `synctest` | `step02/` |
| **3** | `3. Память Go — Escape Analysis, аллокатор mheap, Tricolor и Green Tea GC` | 12 | М7 (ст. 18–28) + М6 (`sync_pool`) + М16.04/05 (теория) + **Green Tea GC (1.25–1.27)**, `SizeSpecializedMalloc` (1.27), `weak.Pointer`, `AddCleanup`, `unique`, `MADV_DONTNEED` | `step03/` |
| **4** | `4. Структуры данных Go, Swiss Tables, система типов, reflect, unsafe и cgo` | 12 | М7 (ст. 29–38, 40–41) + М5 (ст. 17, 19, 24, 33) + М6 (`reflect`, `unsafe`, `syscall`) + **Swiss Tables (1.24–1.27)**, `HashTrieMap`, `GCShape`, `new(expr)`, `errors.AsType`, `json/v2`, `simd/archsimd` | `step04/` |
| **5** | `5. Архитектура CPU, кэши и аппаратная модель памяти глазами Go` | 13 | М1 (41 ст. профактчеченных v2, консолидация в 13 плотных уроков без ролеплея и ровно 1 историческая справка про Mechanical Sympathy) | `step05/` |
| **6** | `6. Ядро Linux и системное программирование глазами Go` | 12 | М2 (63 ст. профактчеченных v2, консолидация в 12 уроков без ролеплея) + честный Zero-Copy (`sendfile`/`splice`, М16 scout #3) | `step06/` |
| **7** | `7. Глубокий сетевой стек Linux, TCP, QUIC и сеть глазами Go` | 10 | М3 (44 ст. профактчеченных v2, консолидация без дублей Nginx/Envoy/K8s/LB) + М6 (`net`, `net/http` под капотом) + BBR, QUIC, kTLS, XDP | `step07/` |
| **8** | `8. Методология измерений, бенчмаркинг b.Loop и CPU-профилирование` | 11 | М16.01–03, 10 (`Load testing`) + М15.09 + М16 scout (#8, #9, #10, #13, #17, #18) + `for b.Loop()`, `benchstat`, Flamegraph, PGO | Профили + PGO |
| **9** | `9. Профилирование памяти, блокировок, Execution Tracer v2 и FlightRecorder` | 11 | М16.04, 07–09 + М7 (ст. 47) + М16 scout (#4, #11, #16) + **`goroutineleak` (1.26–1.27)**, **`FlightRecorder` (1.25–1.27)**, `runtime/metrics` | `step08/` |
| **10** | `10. Глубокая отладка Delve, Core Dumps, Production Performance и финал TurboCache` | 10 | М16.10–12 + DWARF 5, Core Dumps, Continuous Profiling, Capacity Planning, Latency RCA + **финал `TurboCache`** | `final/` |

---

## Поурочный план (10 модулей, 114 уроков + 10 обзоров `00. О разделе.md`)

### Модуль 1. `1. Компилятор Go, SSA, ассемблер Plan 9 и устройство бинарника` (10 уроков)
1. `1. Что происходит при запуске Go-программы — от rt0_go до инициализации рантайма` (`m0`, `m.g0`, `schedinit`, `main.init`, модель `TurboCache` `step01`).
2. `2. Архитектура компилятора Go — syntax, types2, noder и IR` (роль AST и `ir.Nodes` для Inlining и Escape Analysis).
3. `3. SSA в Go — от промежуточного представления к машинному коду` (BCE `-d=ssa/check_bce=1`, DCE, CSE, lowering, regalloc).
4. `4. Ассемблер Plan 9 — как читать листинги Go` (псевдорегистры `FP`, `SP`, `SB`, `PC`, `go tool compile -S`).
5. `5. ABIInternal и ABI0 — регистровые вызовы, RDX и ABIWrapper` (9 регистров без `RDX`, `R14=g`/`R28=g`, `Add(a,b)` как `ADDQ BX, AX`, `ABIWrapper` для рефлексии).
6. `6. defer, panic и recover под капотом — open-coded defers` (условия `<= 8` `defer`, `defers*returns <= 15`, вне циклов).
7. `7. Устройство бинарного файла Go — ELF, .gopclntab и DWARF 5` (`-ldflags="-s -w"` сохраняет `.gopclntab` и стектрейсы, DWARF 5 в Go 1.25+, миф о UPX vs OverlayFS inode sharing).
8. `8. Линкер Go, параллельная компоновка pwrite и Build Modes` (`pie`, `c-shared`, `archive`, `-trimpath`, статическая линковка CGO vs pure Go).
9. `9. Пакет plugin, динамическая загрузка и альтернативы на WebAssembly` (ограничения Windows/ABI/версий, WASM/RPC альтернативы).
10. `10. Практика TurboCache step01 — наивный TCP KV-сервер и точка отсчёта` (инициализация `~/go-textbook-v2-practice-vol5/` и `~/turbocache/`, `feat/baseline`, тег `v0.1.0-step01`).

### Модуль 2. `2. Планировщик GMP, горутины, примитивы синхронизации и модель памяти` (13 уроков)
1. `1. Модель GMP — горутины, потоки M, процессоры P и системные g0` (`m.g0` у каждого `M`, `runnext`, 256 слотов LRQ, `runqputslow` и GRQ).
2. `2. Work Stealing, Netpoller и балансировка нагрузки в планировщике` (`findrunnable`, кража половины LRQ, асинхронный `epoll`/`kqueue`).
3. `3. Фоновый монитор sysmon и Container-Aware GOMAXPROCS в Go 1.25–1.27` (`retake`, `handoffp`, автоматический учёт CPU-квот cgroups и `runtime.SetDefaultGOMAXPROCS`).
4. `4. Жизненный цикл горутины — создание, парковка и runtime.Goexit` (`malg`, `newproc`, `gFree`, точный `fatal error` при `Goexit` в `main`).
5. `5. Динамический стек горутины — рост, сжатие и пролог CMPQ SP, 16(R14)` (`copystack`, stack maps, без устаревшего `MOVQ (TLS), CX`).
6. `6. Кооперативное и асинхронное вытеснение горутин` (`stackPreempt`, `SIGURG` на POSIX и `SuspendThread`/`SetThreadContext` на Windows).
7. `7. Каналы под капотом — hchan, sudog, sendq, recvq и closechan` (прямое копирование стек→стек, паника пробуждённых `sendq` при `close`).
8. `8. Оператор select под капотом — рандомизация и дедупликация блокировок` (`cheaprandn`, `pollorder`, `lockorder`, защита от само-deadlock `if c0 != c`).
9. `9. sync.Mutex, sync.RWMutex и WaitGroup.Go — быстрый путь и режим голодания` (4 спин-итерации, 1 мс starvation, `WaitGroup.Go` в Go 1.25+).
10. `10. sync_atomic и атомарные операции — CAS, 32-бит vs 64-бит и Go 1.19+ типы` (`atomic.Pointer[T]` vs конкретные структуры `atomic.Int64`, где реально бывает `panic: unaligned 64-bit atomic`).
11. `11. Go Memory Model и формальное отношение happens-before` (ревизия Go 1.19, каналы, мьютексы, `sync.Once`, атомики).
12. `12. Race Detector под капотом — ThreadSanitizer v2 и теневая память` (коэффициент 4× теневой памяти, общий рост RSS 5–10×).
13. `13. Детерминированные тесты конкурентности — testing_synctest и практика TurboCache step02` (изолированный bubble, виртуальные часы, *durably blocked*, шардированный TTL в `TurboCache`, ветка `feat/sharded-ttl`, тег `v0.2.0-step02`).

### Модуль 3. `3. Память Go — Escape Analysis, аллокатор mheap, Tricolor и Green Tea GC` (12 уроков)
1. `1. Стек против кучи и Escape Analysis в компиляторе Go` (`maxStackVarSize = 64 KiB`, `go build -gcflags="-m=2"`).
2. `2. Причины побега в кучу на практике — интерфейсы, замыкания и слайсы` (устранение лишних аллокаций без потери читаемости).
3. `3. Трёхуровневый аллокатор памяти — mcache, mcentral и mheap` (`NumSizeClasses = 68`, `numSpanClasses = 136`, radix tree `pageAlloc`).
4. `4. Tiny Allocator и SizeSpecializedMalloc в Go 1.27` (строгое выравнивание `alignUp` с padding-байтами 1..3, специализированный аллокатор малых объектов).
5. `5. sync.Pool под капотом — локальные пулы P и Victim Cache` (очистка между циклами GC, защита от удержания гигантских буферов).
6. `6. Архитектура сборщика мусора Go — Tricolor Mark-Sweep и корневое множество` (роль `.data` и `.bss` как GC Roots, `noscan` vs `scan`).
7. `7. Concurrent GC, STW и Hybrid Write Barrier` (исчезновение STW-пересканирования стеков в Go 1.8+, буфер `wbBuf`).
8. `8. Green Tea GC в Go 1.25–1.27 — спан-ориентированная разметка и векторное сканирование` (FIFO-очередь 8 КБ спанов, битовые карты `marks`/`scans`, устранение кэш-промахов).
9. `9. Настройка GC — Pacer, GOGC, GOMEMLIMIT и gcCPULimiter` (`runtime/debug.SetMemoryLimit`, формула `MemStats.Sys - MemStats.HeapReleased`, 50% CPU limiter).
10. `10. Возврат памяти ОС — MADV_DONTNEED, фрагментация и RSS в контейнерах` (исправленная хронология Go 1.12 `MADV_FREE` → Go 1.16+ `MADV_DONTNEED`).
11. `11. weak.Pointer, runtime.AddCleanup и unique — управление временем жизни и интернирование` (сравнение с `SetFinalizer`, канонизация в `unique.Handle`).
12. `12. Паттерны Zero_GC проектирования и практика TurboCache step03` (индексы вместо указателей, `noscan`-массивы, `sync.Pool` + `weak.Pointer` + `AddCleanup` в `TurboCache`, тег `v0.3.0-step03`).

### Модуль 4. `4. Структуры данных Go, Swiss Tables, система типов, reflect, unsafe и cgo` (12 уроков)
1. `1. Внутреннее устройство slice и growslice в Go 1.27` (`runtime.slice`, порог 256, округление до `SizeClasses`, фактический рост `make([]int, 0)`).
2. `2. Строки в Go — .rodata, декодирование рун и утечки подстрок` (`stringStruct`, `strings.Clone`, оптимизация `string([]byte)` в `map` lookup и сравнении).
3. `3. Классические map (hmap, bmap) и их ограничения` (порог инлайнинга 128 Б, `tooManyOverflowBuckets`, рандомизация обхода с Go 1.0).
4. `4. Swiss Tables в Go 1.24–1.27 — устройство internal/runtime/maps и HashTrieMap` (группы по 8 слотов, 7-битные `H2`, SWAR/SIMD probe, `sync.Map` на HashTrieMap).
5. `5. Интерфейсы eface и iface — itab, хеш-отбраковка и Interface Boxing` (32-бит `itab.hash` для fast rejection, проверка `_type`, `staticuint64s`).
6. `6. Дженерики под капотом — GCShape и словари типов` (точное определение `GCShape` с pointer bitmap, отличие `int64` и `*int`).
7. `7. Пакет reflect под капотом — метаданные rtype, ABIWrapper и reflect.TypeAssert` (цена рефлексии, переход `ABIWrapper` при `Value.Call`, `reflect.TypeAssert[T]` в Go 1.25+).
8. `8. Пакет unsafe и 6 правил безопасности указателей` (SSA-неделимость `uintptr`, правило только-чтения для `unsafe.Slice(unsafe.StringData(s), len(s))` и `SIGSEGV`).
9. `9. Системные вызовы в рантайме — entersyscall, RawSyscall, x/sys и статус io_uring` (почему быстрые syscalls не открепляют `P`, почему файловый I/O идёт через пул потоков ОС).
10. `10. CGO под капотом — смена стека на g0, стоимость перехода и правила указателей` (цена 50–100 нс, `runtime.Pinner`, потеря инлайнинга и скалируемости).
11. `11. Системные новинки Go 1.25–1.27 — new(expr), errors.AsType, encoding_json_v2, simd_archsimd и runtime_secret` (обзор с компилируемыми примерами на `go1.27.1`).
12. `12. Практика TurboCache step04 — бинарный протокол TCBP и zero-alloc парсинг` (фрейм TCBP, безопасный `unsafe.String` для lookup без удержания, тег `v0.4.0-step04`).

### Модуль 5. `5. Архитектура CPU, кэши и аппаратная модель памяти глазами Go` (13 уроков)
1. `1. Анатомия CPU — регистры, ISA, x86-64 против ARM64` (перенос М1 без ролеплея: цикл Fetch-Decode-Execute, отличия ISA глазами Go-компилятора).
2. `2. Конвейер, суперскалярность, Out-of-Order Execution и Register Renaming` (почему зависимости по данным тормозят цикл суммирования).
3. `3. Предсказание ветвлений, спекулятивное исполнение и branchless-код на Go` (стоимость branch misprediction, замена ветвлений на битовые маски).
4. `4. Векторные инструкции SIMD — AVX2, AVX-512, NEON и пакет simd_archsimd` (почему Go почти не автовекторизует и как работают явные интринсики с `GOEXPERIMENT=simd`).
5. `5. Пирамида памяти и числа задержек — от регистров до NVMe` (осязаемая линейка масштабов: ~1 нс L1, ~100 нс RAM, ~100 мкс NVMe).
6. `6. Кэши CPU L1, L2, L3, кэш-линия 64 байта и аппаратный Prefetching` (ассоциативность, конфликтные промахи, линейное сканирование).
7. `7. Когерентность кэшей MESI и False Sharing на реальных бенчмарках` (исправленный бенчмарк с независимыми слотами по worker ID, защита паддингом).
8. `8. Аппаратная модель памяти CPU — TSO (x86) против Weak Ordering (ARM64)` (Store Buffer, Invalid Queue, барьеры памяти, `CAS` и ARM LSE).
9. `9. Выравнивание данных, Padding, Endianness и fieldalignment` (автоматическая проверка раскладки структур, экономия кэш-линий и памяти).
10. `10. Виртуальная память в железе — MMU, многоуровневые Page Tables, TLB и Huge Pages` (стоимость TLB miss и плюсы/ловушки THP в Linux).
11. `11. Многоядерность на кристалле — SMT, чиплеты, CCX, Mesh и NUMA` (межсокетная и межчиплетная латентность, привязка к узлам).
12. `12. Локальность данных в Go — []Entry против []*Entry` (единственная историческая справка о Мартине Томпсоне и Джеки Стюарте про *Mechanical Sympathy*, AoS vs SoA).
13. `13. Практика TurboCache step05 — cache-line padding шардов и оптимизация раскладки` (выравнивание счётчиков и шардов по 64 Б, тег `v0.5.0-step05`).

### Модуль 6. `6. Ядро Linux и системное программирование глазами Go` (12 уроков)
1. `1. Ядро Linux, user space против kernel space, syscalls и vDSO` (цена переключения контекста привилегий, почему `time.Now()` не ходит в syscall).
2. `2. Процессы, потоки, clone, Copy-on-Write и планировщики CFS / EEVDF` (стоимость `fork`/`exec`, CPU Affinity, измерение Context Switch).
3. `3. Виртуальная память процесса — brk, mmap, page faults и OOM Killer` (`oom_score_adj`, разбор сегментов `Text`/`Data`/`BSS`/`Heap`/`Stack`).
4. `4. Файловые дескрипторы, pipes, Unix Domain Sockets и futex` (`ulimit -n`, разделяемая память, на чём держатся мьютексы на уровне ядра).
5. `5. Сигналы Linux, gsignal в Go и безопасный перехват` (асинхронные сигналы, `SIGPIPE`, `SIGURG`, `os/signal.NotifyContext`).
6. `6. Мультиплексирование I_O — select, poll, epoll, kqueue, IOCP и Go netpoller` (RB-дерево и ready list в `epoll`, edge-triggered режим в `runtime`).
7. `7. Виртуальная файловая система VFS — inode, dentry и журналирование` (путь системного вызова `open`/`write`, `fsync` против потери данных).
8. `8. Page Cache, Direct I_O и честный Zero-Copy — sendfile и splice` (когда ядро реально экономит копирования, а почему `io.Copy(w, resp.Body)` в HTTP-прокси НЕ вызывает `splice`).
9. `9. Диски, NVMe-очереди и подсистема ввода-вывода PCIe / DMA` (как данные попадают с контроллера в RAM без участия ALU).
10. `10. Изоляция в Linux — namespaces, cgroups v2, capabilities и seccomp` (как лимиты CPU/Memory контейнера влияют на Go 1.25–1.27).
11. `11. Инструменты наблюдения ядра — strace, perf, vmstat, iostat и eBPF` (сбор `perf stat`, flamegraph ядра, обзор eBPF-проб).
12. `12. Практика TurboCache step06 — сокетные опции Linux, net.Buffers и пулы bufio` (`TCP_NODELAY`, `SO_REUSEPORT`, `writev` через `net.Buffers`, тег `v0.6.0-step06`).

### Модуль 7. `7. Глубокий сетевой стек Linux, TCP, QUIC и сеть глазами Go` (10 уроков)
1. `1. Путь сетевого пакета в Linux — NIC, DMA Ring, NAPI, sk_buff и RSS` (программные прерывания `NET_RX_SOFTIRQ`, XDP и очереди сетевой карты).
2. `2. Канальный и сетевой уровни — Ethernet, ARP, IPv4/IPv6, BGP, NAT и VXLAN` (MTU/MSS, фрагментация, трансляция адресов в датацентрах).
3. `3. TCP под капотом — автомат состояний, SYN/Accept Queue и Flow Control` (`ss -lnt`, `somaxconn`, `TCP_DEFER_ACCEPT`, скользящее окно и Window Scaling).
4. `4. Управление перегрузкой TCP — Reno, Cubic, BBR, Nagle и Delayed ACK` (почему `Nagle + Delayed ACK` даёт 40 мс провала, выбор BBR на потерях).
5. `5. Патологии TCP-сервисов — TIME_WAIT, CLOSE_WAIT, Port Exhaustion и Slowloris` (исчерпание эфемерных портов, утечка сокетов, `SO_LINGER` и таймауты).
6. `6. UDP, QUIC и HTTP_3 под капотом — уход от Head-of-Line Blocking` (мультиплексирование потоков, 0-RTT, миграция соединений).
7. `7. DNS и TLS 1.3 на уровне пакетов — net.Resolver, cgo и kTLS` (`GODEBUG=netdns=go` против `cgo`, рукопожатие TLS 1.3 и Session Resumption).
8. `8. net_http под капотом — Transport, пул соединений и HTTP_2 фрейминг` (`MaxIdleConnsPerHost`, повторное использование TCP, отсылка к Томам 3–4).
9. `9. Сетевая диагностика и eBPF_XDP — ss, tcpdump, Wireshark, mtr и XDP` (практический разбор pcap-дампа ретрансмитов; отсылка к Томам 3–4 по Nginx/Envoy/K8s).
10. `10. Практика TurboCache step07 — конвейерная обработка (pipelining) и backpressure` (пакетная обработка фреймов TCBP, строгие дедлайны и защита памяти, тег `v0.7.0-step07`).

### Модуль 8. `8. Методология измерений, бенчмаркинг b.Loop и CPU-профилирование` (11 уроков)
1. `1. Мышление Performance Engineering — закон Амдала, закон Литтла и перцентили` (почему среднее врёт, `P95`/`P99`/`P99.9` и Coordinated Omission).
2. `2. Бенчмаркинг в Go 1.24–1.27 — переход на for b.Loop() и анатомия testing.B` (почему `b.Loop()` вытесняет `for i := 0; i < b.N; i++`).
3. `3. Подводные камни бенчмарков — DCE, KeepAlive и антипаттерн StopTimer в цикле` (исправленные примеры `b.ResetTimer()`, глобальный sink внутри цикла, `runtime.KeepAlive` из Go 1.7).
4. `4. Статистическое сравнение с benchstat и контроль регрессий в CI` (`-count=10`, p-value, выявление шума CPU throttling и фоновых процессов).
5. `5. Устройство pprof под капотом — сэмплирование SIGPROF и эндпоинты net_http_pprof` (100 Гц, почему сэмплирование искажает короткие leaf-функции).
6. `6. Анализ CPU-профиля — top, list, disasm и чтение Flamegraph` (flat против cum, поиск горячих путей на реальных профилях).
7. `7. Инлайнинг функций в Go и Profile-Guided Optimization (PGO)` (`inlineMaxBudget = 80` на AST/IR до SSA, сбор `default.pgo` и прирост 2–7%).
8. `8. Ускорение горячего CPU-пути — BCE, девиртуализация и устранение ветвлений` (`-d=ssa/check_bce=1`, замена интерфейсных вызовов на мономорфный путь).
9. `9. Нагрузочное и стресс-тестирование — open-loop против closed-loop` (генераторы нагрузки, разогрев JIT/кэшей, поиск точки насыщения).
10. `10. Безопасный выкат оптимизаций и Performance Gates` (канареечные замеры, алерты по регрессиям аллокаций и CPU).
11. `11. Практика TurboCache — снимаем реальный CPU-профиль, применяем PGO и сверяем в benchstat` (работа в `~/go-textbook-v2-practice-vol5/m08/` и замер `step01` vs `step07`).

### Модуль 9. `9. Профилирование памяти, блокировок, Execution Tracer v2 и FlightRecorder` (11 уроков)
1. `1. Профилирование памяти — alloc_space, inuse_space и миф про delta ?seconds=30` (разбор `pprof.go`: `?seconds=30` не вызывает `runtime.GC()`, зачем нужен `?gc=1`).
2. `2. Поиск утечек памяти — удержанные ссылки, подстроки, таймеры и карты` (диагностика роста `inuse_objects` между снимками `benchstat` / `pprof -diff_base`).
3. `3. Профилировщик утечек горутин goroutineleak в Go 1.26–1.27` (`runtime/pprof.Lookup("goroutineleak")`, граф достижимости каналов и мьютексов).
4. `4. Профили блокировок и конкуренции — block profile против mutex profile` (что реально попадает в `blockevent()`: `chan`/`select`/`sema`, без `netpoller` и `syscall`).
5. `5. Execution Tracer v2 (Go 1.22+) — чтение таймлайна горутин, сети и GC` (почему `trace` видит `netpoller` и `syscall`, поколенческие буферы <1–2% оверхеда).
6. `6. runtime_trace.FlightRecorder в Go 1.25–1.27 — чёрный ящик в продакшене` (непрерывная запись в кольцевой буфер памяти и дамп при аномалии latency).
7. `7. GODEBUG=schedtrace,gctrace и пакеты runtime_metrics и runtime_debug` (программное чтение `/memory/classes/*` и GC-гистограмм без остановки мира).
8. `8. Снижение аллокаций в Go — предвыделение, strconv.Append и переиспользование слайсов` (работа с `bytes.Buffer.Peek` Go 1.26, минимизация `B/op`).
9. `9. Оптимизация I_O и пулов соединений — буферизация, Reset и zero-alloc кодеки` (контроль размеров буферов, снижение числа системных вызовов).
10. `10. Профилирование в продакшене без деградации сервиса` (бюджеты накладных расходов `cpu`, `heap`, `mutex`, `goroutine` при сборе).
11. `11. Практика TurboCache step08 — встроенный FlightRecorder, метрики и ноль утечек` (реализация триггера записи трассы по latency в `TurboCache`, тег `v0.8.0-step08`).

### Модуль 10. `10. Глубокая отладка Delve, Core Dumps, Production Performance и финал TurboCache` (10 уроков)
1. `1. Стратегия отладки сложных системных багов в Go` (воспроизводимость, бинарный поиск по коммитам, изоляция от среды).
2. `2. Отладчик Delve (dlv) и DWARF 5 — точки останова, горутины и дизассемблер` (`dlv debug`, `dlv attach`, инспекция `runtime.g`, условные брейкпоинты).
3. `3. Core Dumps в Linux и Go — GOTRACEBACK=crash и посмертный разбор в dlv core` (`ulimit -c`, анализ падений с `SIGSEGV`/`SIGABRT`, ограничения `-s -w` для DWARF).
4. `4. Отладка гонок данных и дедлоков — -race в staging и дампы SIGQUIT` (чтение TSan-отчётов, распознавание взаимных блокировок и `AB-BA`).
5. `5. Расследование деградации latency — дерево решений CPU vs GC vs Lock vs Kernel` (пошаговый алгоритм корневой причины по `pprof` + `trace` + `perf`).
6. `6. Непрерывное профилирование (Continuous Profiling) и анализ постмортемов` (сбор профилей 24/7 с оверхедом <1%, привязка к релизам).
7. `7. Capacity Planning и управление производительностью на уровне сервиса` (расчёт потолка RPS по профилю CPU/RAM, подбор `GOMAXPROCS` и `GOMEMLIMIT`).
8. `8. Антипаттерны оптимизации — когда код становится быстрее в микробенчмарке и медленнее в проде` (преждевременный `unsafe`, раздутый `sync.Pool`, ложное кэширование).
9. `9. Финал TurboCache (project/final/) — архитектура и подтверждённый разгон в 5–10×+` (сквозной разбор финального кода, таблица реальных замеров `step01 → final` на `go1.27.1`, ветка `main` и тег `v1.0.0`).
10. `10. Итоги Тома 5 — инженерное мышление производительности и карта перехода к Томам 6–7` (цельный цикл «измерение → гипотеза → устройство рантайма/железа → проверка»).
