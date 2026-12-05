#!/usr/bin/env python3
"""
book/tools/generate_covers.py
Генерация 10 инженерных обложек разделов Тома 5 в едином стиле чертежа
(Bell Labs Technical Journal / Blueprint, 1200x675, светлый фон #fcfaf5 + тёмные линии + акценты #0369a1 и #c2410c,
invert_dark = true, license = "own") и обновление соответствующих media/credits.toml.
"""

import os
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from book.tools.svg_credits import credits_block, write_credits  # noqa: E402
from engine.media import load_credits  # noqa: E402

HEADER = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  <defs>
    <pattern id="minorGrid" width="25" height="25" patternUnits="userSpaceOnUse">
      <path d="M 25 0 L 0 0 0 25" fill="none" stroke="#e2e8f0" stroke-width="0.8"/>
    </pattern>
    <pattern id="majorGrid" width="125" height="125" patternUnits="userSpaceOnUse">
      <rect width="125" height="125" fill="url(#minorGrid)"/>
      <path d="M 125 0 L 0 0 0 125" fill="none" stroke="#cbd5e1" stroke-width="1.4"/>
    </pattern>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#1e293b"/>
    </marker>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#0369a1"/>
    </marker>
    <marker id="arrowOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#c2410c"/>
    </marker>
  </defs>
  <style>
    .bg { fill: #fcfaf5; }
    .frame { fill: none; stroke: #1e293b; stroke-width: 2.5; }
    .inner-frame { fill: none; stroke: #475569; stroke-width: 1; }
    .box { fill: #ffffff; stroke: #1e293b; stroke-width: 2; }
    .box-accent { fill: #f0f9ff; stroke: #0369a1; stroke-width: 2.2; }
    .box-warm { fill: #fff7ed; stroke: #c2410c; stroke-width: 2.2; }
    .box-dark { fill: #f1f5f9; stroke: #334155; stroke-width: 2; }
    .line { fill: none; stroke: #1e293b; stroke-width: 2.2; }
    .line-blue { fill: none; stroke: #0369a1; stroke-width: 2.4; }
    .line-orange { fill: none; stroke: #c2410c; stroke-width: 2.4; }
    .line-dash { fill: none; stroke: #64748b; stroke-width: 1.6; stroke-dasharray: 6 4; }
    .title { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 21px; font-weight: 700; fill: #0f172a; }
    .sub { font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 14px; fill: #334155; }
    .mono { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 14px; fill: #0f172a; }
    .mono-bold { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 15px; font-weight: 700; fill: #0f172a; }
    .mono-blue { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 14px; font-weight: 700; fill: #0369a1; }
    .mono-orange { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 14px; font-weight: 700; fill: #c2410c; }
    .label { font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 13px; fill: #475569; }
    .stamp { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 11px; fill: #475569; letter-spacing: 0.5px; }
  </style>
  <rect width="1200" height="675" class="bg"/>
  <rect x="25" y="25" width="1150" height="625" fill="url(#majorGrid)"/>
  <rect x="25" y="25" width="1150" height="625" class="frame"/>
  <rect x="31" y="31" width="1138" height="613" class="inner-frame"/>
'''


def footer_block(code: str, title: str, subtitle: str) -> str:
    return f'''
  <rect x="31" y="31" width="1138" height="68" fill="#f8fafc" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="31" y="31" width="135" height="68" fill="#0369a1"/>
  <text x="98" y="72" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="22" font-weight="700" fill="#ffffff">{code}</text>
  <text x="188" y="61" class="title">{title}</text>
  <text x="188" y="84" class="sub">{subtitle}</text>

  <rect x="775" y="592" width="394" height="52" fill="#f8fafc" stroke="#1e293b" stroke-width="1.5"/>
  <line x1="910" y1="592" x2="910" y2="644" stroke="#475569" stroke-width="1"/>
  <line x1="1060" y1="592" x2="1060" y2="644" stroke="#475569" stroke-width="1"/>
  <text x="842" y="613" text-anchor="middle" class="stamp">GO-TEXTBOOK-V2</text>
  <text x="842" y="632" text-anchor="middle" class="mono-blue">VOL.5 · GO 1.27</text>
  <text x="985" y="613" text-anchor="middle" class="stamp">ЛИСТ / ЧЕРТЁЖ</text>
  <text x="985" y="632" text-anchor="middle" class="mono">{code}</text>
  <text x="1114" y="613" text-anchor="middle" class="stamp">МАСШТАБ</text>
  <text x="1114" y="632" text-anchor="middle" class="mono">1:1</text>
</svg>
'''


COVERS = [
    {
        "dir": "sources/1. Компилятор Go, SSA, ассемблер Plan 9 и устройство бинарника",
        "filename": "cover-module-01-compiler-ssa-abi.svg",
        "code": "MOD 01",
        "title": "КОМПИЛЯТОР GO, SSA, PLAN 9 ASM И БИНАРНИК",
        "subtitle": "10 глав: rt0_go, syntax/types2/ir, SSA и BCE, ABIInternal без RDX, open-coded defer, .gopclntab и DWARF 5",
        "caption": "Инженерная карта Модуля 1: от исходного текста Go к SSA, регистровому ABIInternal, секции .gopclntab и базовому TurboCache (project/step01/)",
        "alt": "Инженерный чертёж Модуля 1: пайплайн компилятора Go, ABIInternal, open-coded defer, структура ELF и точка отсчёта TurboCache",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. ФРОНТЕНД И SSA</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">syntax → types2 → noder/ir</text>
  <text x="230" y="236" text-anchor="middle" class="label">Inlining (budget 80) и Escape</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">SSA: DCE, CSE, BCE, RegAlloc</text>
  <text x="230" y="327" text-anchor="middle" class="label">-d=ssa/check_bce=1</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. ABIINTERNAL И DEFER</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">AX..R11 (без RDX) · R14 = g</text>
  <text x="600" y="236" text-anchor="middle" class="label">ABIWrapper для reflect и C</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">Open-coded defer (8 / 15)</text>
  <text x="600" y="327" text-anchor="middle" class="label">Без аллокаций _defer на пути</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. ЛИНКЕР И БИНАРНИК</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">ELF + .gopclntab + DWARF 5</text>
  <text x="970" y="236" text-anchor="middle" class="label">-ldflags="-s -w" бережёт строки</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">pwrite linker и Build Modes</text>
  <text x="970" y="327" text-anchor="middle" class="label">pie, c-shared, границы plugin</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">ПУТЬ ИСПОЛНЯЕМОГО ФАЙЛА И СТАРТ TURBOCACHE (STEP 01)</text>
  <rect x="90" y="454" width="220" height="80" class="box-accent"/>
  <text x="200" y="484" text-anchor="middle" class="mono-blue">_rt0_amd64_linux</text>
  <text x="200" y="508" text-anchor="middle" class="label">m0, m.g0, schedinit, main</text>
  <line x1="310" y1="494" x2="365" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="370" y="454" width="340" height="80" class="box-dark"/>
  <text x="540" y="484" text-anchor="middle" class="mono-bold">step01: JSON + global Mutex</text>
  <text x="540" y="508" text-anchor="middle" class="label">~7 430 нс/оп · 716 Б/оп · 13 allocs/оп</text>
  <line x1="710" y1="494" x2="765" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="770" y="454" width="340" height="80" class="box-warm"/>
  <text x="940" y="484" text-anchor="middle" class="mono-orange">Репозиторий ~/turbocache</text>
  <text x="940" y="508" text-anchor="middle" class="label">Ветка feat/baseline · тег v0.1.0-step01</text>
'''
    },
    {
        "dir": "sources/2. Планировщик GMP, горутины, примитивы синхронизации и модель памяти",
        "filename": "cover-module-02-gmp-sync-synctest.svg",
        "code": "MOD 02",
        "title": "ПЛАНИРОВЩИК GMP, СИНХРОНИЗАЦИЯ И SYNCTEST",
        "subtitle": "13 глав: LRQ 256, sysmon, Container-Aware GOMAXPROCS, стеки, hchan, select, Mutex, atomics, TSan v2 и synctest",
        "caption": "Инженерная карта Модуля 2: планировщик G-M-P, каналы hchan, модель памяти Go и детерминированное тестирование TTL через testing/synctest (project/step02/)",
        "alt": "Инженерный чертёж Модуля 2: модель планировщика GMP, каналы hchan, мьютексы, детектор гонок TSan и шардированный TurboCache с synctest",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. ПЛАНИРОВЩИК GMP</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">G + M (m.g0) + P (LRQ 256)</text>
  <text x="230" y="236" text-anchor="middle" class="label">runqputslow(128) и work stealing</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">sysmon и cgroups GOMAXPROCS</text>
  <text x="230" y="327" text-anchor="middle" class="label">SIGURG / Win32 SuspendThread</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. КАНАЛЫ И МЬЮТЕКСЫ</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">hchan: sendq, recvq, sudog</text>
  <text x="600" y="236" text-anchor="middle" class="label">Прямой стек→стек и sellock</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">Mutex Starvation и WaitGroup.Go</text>
  <text x="600" y="327" text-anchor="middle" class="label">1 мс порог, atomic.Pointer[T]</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. MEMORY MODEL И SYNCTEST</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">Happens-Before и TSan v2</text>
  <text x="970" y="236" text-anchor="middle" class="label">4x теневая память (5–10x RSS)</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">testing/synctest (Go 1.25–1.27)</text>
  <text x="970" y="327" text-anchor="middle" class="label">Изолированный bubble и fake clock</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">ШАРДИРОВАНИЕ И TTL В TURBOCACHE (STEP 02)</text>
  <rect x="90" y="454" width="290" height="80" class="box-accent"/>
  <text x="235" y="484" text-anchor="middle" class="mono-blue">64 шарда FNV-1a + RWMutex</text>
  <text x="235" y="508" text-anchor="middle" class="label">Устранение глобального lock</text>
  <line x1="380" y1="494" x2="435" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="440" y="454" width="300" height="80" class="box-dark"/>
  <text x="590" y="484" text-anchor="middle" class="mono-bold">Ленивый и фоновый TTL sweep</text>
  <text x="590" y="508" text-anchor="middle" class="label">wg.Go + context.WithCancel</text>
  <line x1="740" y1="494" x2="795" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="800" y="454" width="310" height="80" class="box-warm"/>
  <text x="955" y="484" text-anchor="middle" class="mono-orange">Тест без sleep: v0.2.0-step02</text>
  <text x="955" y="508" text-anchor="middle" class="label">synctest.Wait() за 0 мс реального времени</text>
'''
    },
    {
        "dir": "sources/3. Память Go — Escape Analysis, аллокатор mheap, Tricolor и Green Tea GC",
        "filename": "cover-module-03-allocator-greentea-gc.svg",
        "code": "MOD 03",
        "title": "ПАМЯТЬ GO: MHEAP, TRICOLOR И GREEN TEA GC",
        "subtitle": "12 глав: Escape Analysis, 68 size classes, Tiny/SizeSpecializedMalloc, Green Tea GC, GOMEMLIMIT, MADV_DONTNEED и weak",
        "caption": "Инженерная карта Модуля 3: аллокатор mcache/mcentral/mheap, спан-ориентированный Green Tea GC (Go 1.26–1.27), weak.Pointer и Zero-GC буферы (project/step03/)",
        "alt": "Инженерный чертёж Модуля 3: аллокатор памяти Go, Green Tea GC по 8-КБ спанам, GOMEMLIMIT и пулы без удержания в куче",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. ESCAPE И АЛЛОКАТОР</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">mcache → mcentral → mheap</text>
  <text x="230" y="236" text-anchor="middle" class="label">68 SizeClasses · 136 SpanClasses</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">Tiny alignUp и SpecializedMalloc</text>
  <text x="230" y="327" text-anchor="middle" class="label">maxStackVarSize = 64 KiB</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. TRICOLOR И GREEN TEA GC</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">Hybrid Write Barrier (wbBuf)</text>
  <text x="600" y="236" text-anchor="middle" class="label">Корни .data/.bss, без STW-стеков</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">Green Tea GC (FIFO 8-КБ спаны)</text>
  <text x="600" y="327" text-anchor="middle" class="label">marks vs scans + векторный обход</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. УПРАВЛЕНИЕ ПАМЯТЬЮ</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">debug.SetMemoryLimit &amp; Pacer</text>
  <text x="970" y="236" text-anchor="middle" class="label">Sys - HeapReleased · 50% limiter</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">MADV_DONTNEED + weak + unique</text>
  <text x="970" y="327" text-anchor="middle" class="label">runtime.AddCleanup вместо Finalizer</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">СНИЖЕНИЕ НАГРУЗКИ НА GC В TURBOCACHE (STEP 03)</text>
  <rect x="90" y="454" width="290" height="80" class="box-accent"/>
  <text x="235" y="484" text-anchor="middle" class="mono-blue">BufferPool (cap &lt;= 64 KiB)</text>
  <text x="235" y="508" text-anchor="middle" class="label">sync.Pool + victim cache</text>
  <line x1="380" y1="494" x2="435" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="440" y="454" width="300" height="80" class="box-dark"/>
  <text x="590" y="484" text-anchor="middle" class="mono-bold">Плоская noscan-арена</text>
  <text x="590" y="508" text-anchor="middle" class="label">[]byte + []slotMeta (0 указателей)</text>
  <line x1="740" y1="494" x2="795" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="800" y="454" width="310" height="80" class="box-warm"/>
  <text x="955" y="484" text-anchor="middle" class="mono-orange">WeakIndex + AddCleanup</text>
  <text x="955" y="508" text-anchor="middle" class="label">Ветка feat/zero-gc-pool · v0.3.0-step03</text>
'''
    },
    {
        "dir": "sources/4. Структуры данных Go, Swiss Tables, система типов, reflect, unsafe и cgo",
        "filename": "cover-module-04-swiss-tables-types-unsafe.svg",
        "code": "MOD 04",
        "title": "SWISS TABLES, ТИПЫ, REFLECT, UNSAFE И CGO",
        "subtitle": "12 глав: slice/growslice, Swiss Tables в Go 1.24–1.27, eface/iface, GCShape, unsafe/cgo, новинки 1.27 и бинарный TCBP",
        "caption": "Инженерная карта Модуля 4: внутренности слайсов и Swiss Tables, интерфейсы eface/iface, GCShape, правила unsafe и протокол TCBP (project/step04/)",
        "alt": "Инженерный чертёж Модуля 4: группы по 8 слотов Swiss Tables, itab, GCShape, unsafe и бинарный фрейм TCBP",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. SLICE, STRING И SWISS TABLES</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">slice + growslice + .rodata</text>
  <text x="230" y="236" text-anchor="middle" class="label">ClassSize округление и strings.Clone</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">Swiss Tables (8 слотов · 7b H2)</text>
  <text x="230" y="327" text-anchor="middle" class="label">internal/runtime/maps + HashTrieMap</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. ТИПЫ, GCSHAPE И REFLECT</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">eface / iface + itab.hash</text>
  <text x="600" y="236" text-anchor="middle" class="label">Fast rejection + сверка _type</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">GCShape (size + ptr bitmap)</text>
  <text x="600" y="327" text-anchor="middle" class="label">ABIWrapper и reflect.TypeAssert</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. UNSAFE, CGO И GO 1.27</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">unsafe 6 правил + cgo g0</text>
  <text x="970" y="236" text-anchor="middle" class="label">Read-only StringData и runtime.Pinner</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">new(expr), errors.AsType, json/v2</text>
  <text x="970" y="327" text-anchor="middle" class="label">simd/archsimd и runtime/secret</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">БИНАРНЫЙ ПРОТОКОЛ TCBP И ZERO-ALLOC PARSER (STEP 04)</text>
  <rect x="90" y="454" width="370" height="80" class="box-accent"/>
  <text x="275" y="484" text-anchor="middle" class="mono-blue">[0x54][Op][KeyLen][ValLen][TTL][Key][Val]</text>
  <text x="275" y="508" text-anchor="middle" class="label">12-байтный заголовок без JSON/base64</text>
  <line x1="460" y1="494" x2="515" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="520" y="454" width="260" height="80" class="box-dark"/>
  <text x="650" y="484" text-anchor="middle" class="mono-bold">ReadFrame в scratch</text>
  <text x="650" y="508" text-anchor="middle" class="label">23.31 нс/оп · 0 Б/оп · 0 allocs</text>
  <line x1="780" y1="494" x2="835" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="840" y="454" width="270" height="80" class="box-warm"/>
  <text x="975" y="484" text-anchor="middle" class="mono-orange">v0.4.0-step04</text>
  <text x="975" y="508" text-anchor="middle" class="label">Read-only unsafe.String lookup</text>
'''
    },
    {
        "dir": "sources/5. Архитектура CPU, кэши и аппаратная модель памяти глазами Go",
        "filename": "cover-module-05-cpu-cache-memory-model.svg",
        "code": "MOD 05",
        "title": "АРХИТЕКТУРА CPU, КЭШИ И МОДЕЛЬ ПАМЯТИ",
        "subtitle": "13 глав: конвейер OoO, Branchless, SIMD, L1/L2/L3 (64 Б), False Sharing, TSO vs ARM64, Padding, TLB, NUMA и AoS/SoA",
        "caption": "Инженерная карта Модуля 5: суперскалярный конвейер, когерентность MESI без False Sharing, модель памяти CPU и кэш-выравнивание TurboCache (project/step05/)",
        "alt": "Инженерный чертёж Модуля 5: кэш-линия 64 байта, MESI и False Sharing, TSO против ARM64, MMU/TLB и выравнивание шардов",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. МИКРОАРХИТЕКТУРА CPU</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">OoO, ROB и Register Renaming</text>
  <text x="230" y="236" text-anchor="middle" class="label">x86-64 против ARM64 на Go</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">Branchless и simd/archsimd</text>
  <text x="230" y="327" text-anchor="middle" class="label">Цена misprediction ~15–20 тактов</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. КЭШИ, MESI И МОДЕЛЬ ПАМЯТИ</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">L1 (~1 нс) → RAM (~100 нс)</text>
  <text x="600" y="236" text-anchor="middle" class="label">Кэш-линия 64 Б и False Sharing</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">TSO (x86) vs Weak (ARM64)</text>
  <text x="600" y="327" text-anchor="middle" class="label">Store Buffer, LSE, 32b vs 64b</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. СТРУКТУРЫ И ВИРТУАЛЬНАЯ ПАМЯТЬ</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">Padding и fieldalignment</text>
  <text x="970" y="236" text-anchor="middle" class="label">[]Entry (AoS/SoA) против []*Entry</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">MMU, TLB, Huge Pages и NUMA</text>
  <text x="970" y="327" text-anchor="middle" class="label">Чиплеты CCX/CCD и локальность</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">УСТРАНЕНИЕ FALSE SHARING В TURBOCACHE (STEP 05)</text>
  <rect x="90" y="454" width="310" height="80" class="box-warm"/>
  <text x="245" y="484" text-anchor="middle" class="mono-orange">Unpadded [64]atomic.Uint64</text>
  <text x="245" y="508" text-anchor="middle" class="label">~6.41 нс/оп (RFO инвалидации MESI)</text>
  <line x1="400" y1="494" x2="465" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="470" y="454" width="310" height="80" class="box-accent"/>
  <text x="625" y="484" text-anchor="middle" class="mono-blue">CounterPadded (_ [56]byte)</text>
  <text x="625" y="508" text-anchor="middle" class="label">~0.31 нс/оп (~20.6x ускорение)</text>
  <line x1="780" y1="494" x2="835" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="840" y="454" width="270" height="80" class="box-dark"/>
  <text x="975" y="484" text-anchor="middle" class="mono-bold">v0.5.0-step05</text>
  <text x="975" y="508" text-anchor="middle" class="label">Изолированные 64-Б PaddedShard</text>
'''
    },
    {
        "dir": "sources/6. Ядро Linux и системное программирование глазами Go",
        "filename": "cover-module-06-linux-kernel-epoll-zerocopy.svg",
        "code": "MOD 06",
        "title": "ЯДРО LINUX И СИСТЕМНОЕ ПРОГРАММИРОВАНИЕ",
        "subtitle": "12 глав: syscalls/vDSO, clone/EEVDF, mmap/OOM, futex, gsignal, epoll, VFS, sendfile/splice, cgroups v2, perf/eBPF",
        "caption": "Инженерная карта Модуля 6: системные вызовы и vDSO, мультиплексирование epoll в netpoller, честный Zero-Copy и настройка сокетов TurboCache (project/step06/)",
        "alt": "Инженерный чертёж Модуля 6: syscalls и vDSO, epoll и netpoller, Page Cache, sendfile и splice, cgroups v2 и writev",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. ПРОЦЕССЫ, ПАМЯТЬ И SYSCALL</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">vDSO, clone3, CoW и EEVDF</text>
  <text x="230" y="236" text-anchor="middle" class="label">time.Now() без входа в кольцо 0</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">mmap, page faults, futex, gsignal</text>
  <text x="230" y="327" text-anchor="middle" class="label">OOM Killer и NotifyContext</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. EPOLL И ЧЕСТНЫЙ ZERO-COPY</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">epoll RB-tree + edge-triggered</text>
  <text x="600" y="236" text-anchor="middle" class="label">epoll / kqueue / IOCP в netpoller</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">sendfile и splice (splice_linux.go)</text>
  <text x="600" y="327" text-anchor="middle" class="label">Только TCPConn/UnixConn/File</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. КОНТЕЙНЕРЫ И ИНСТРУМЕНТЫ</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">8 namespaces + cgroups v2</text>
  <text x="970" y="236" text-anchor="middle" class="label">cpu.max → Container GOMAXPROCS</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">strace, perf, iostat и eBPF</text>
  <text x="970" y="327" text-anchor="middle" class="label">Трассировка без модификации кода</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">СЕТЕВОЙ I/O УРОВНЯ ЯДРА В TURBOCACHE (STEP 06)</text>
  <rect x="90" y="454" width="290" height="80" class="box-accent"/>
  <text x="235" y="484" text-anchor="middle" class="mono-blue">ListenConfig.Control</text>
  <text x="235" y="508" text-anchor="middle" class="label">SO_REUSEADDR + SO_REUSEPORT</text>
  <line x1="380" y1="494" x2="435" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="440" y="454" width="300" height="80" class="box-dark"/>
  <text x="590" y="484" text-anchor="middle" class="mono-bold">net.Buffers → writev</text>
  <text x="590" y="508" text-anchor="middle" class="label">Векторная запись без склейки</text>
  <line x1="740" y1="494" x2="795" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="800" y="454" width="310" height="80" class="box-warm"/>
  <text x="955" y="484" text-anchor="middle" class="mono-orange">BufioPool + v0.6.0-step06</text>
  <text x="955" y="508" text-anchor="middle" class="label">Reader/Writer.Reset() без аллокаций</text>
'''
    },
    {
        "dir": "sources/7. Глубокий сетевой стек Linux, TCP, QUIC и сеть глазами Go",
        "filename": "cover-module-07-netstack-tcp-quic-xdp.svg",
        "code": "MOD 07",
        "title": "СЕТЕВОЙ СТЕК LINUX, TCP, BBR, QUIC И XDP",
        "subtitle": "10 глав: NIC/NAPI/sk_buff, L2/L3, SYN/Accept Queue, Cubic vs BBR, QUIC/HTTP/3, TLS 1.3/kTLS, Transport и pipelining",
        "caption": "Инженерная карта Модуля 7: путь сетевого пакета через NIC/DMA/NAPI в сокет, управление перегрузкой BBR, QUIC/HTTP/3 и конвейеризация TurboCache (project/step07/)",
        "alt": "Инженерный чертёж Модуля 7: путь пакета через NAPI и sk_buff, очереди SYN и Accept, TCP BBR, QUIC и pipelining TCBP",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. ЯДРО И КАРТА СЕТИ</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">NIC → DMA Ring → NAPI → sk_buff</text>
  <text x="230" y="236" text-anchor="middle" class="label">RSS/RPS, Ethernet, ARP, NAT, VXLAN</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">eBPF / XDP против nftables</text>
  <text x="230" y="327" text-anchor="middle" class="label">Ранний дроп/редирект до sk_buff</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. TCP И УЗКИЕ МЕСТА</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">SYN Queue → Accept Queue</text>
  <text x="600" y="236" text-anchor="middle" class="label">Cubic vs BBR · Nagle + Delayed ACK</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">TIME_WAIT, CLOSE_WAIT, Slowloris</text>
  <text x="600" y="327" text-anchor="middle" class="label">ss, tcpdump, Wireshark и mtr</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. QUIC, TLS 1.3 И HTTP</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">QUIC + HTTP/3 без HoL</text>
  <text x="970" y="236" text-anchor="middle" class="label">Независимые потоки поверх UDP</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">net.Resolver, kTLS, http.Transport</text>
  <text x="970" y="327" text-anchor="middle" class="label">MaxIdleConnsPerHost и HTTP/2</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">КОНВЕЙЕРИЗАЦИЯ PIPELINING И BACKPRESSURE В TURBOCACHE (STEP 07)</text>
  <rect x="90" y="454" width="320" height="80" class="box-accent"/>
  <text x="250" y="484" text-anchor="middle" class="mono-blue">Пакет кадров в одном TCP-чтении</text>
  <text x="250" y="508" text-anchor="middle" class="label">Разбор всей пачки из bufio.Reader</text>
  <line x1="410" y1="494" x2="465" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="470" y="454" width="310" height="80" class="box-dark"/>
  <text x="625" y="484" text-anchor="middle" class="mono-bold">br.Buffered() == 0 → 1 Flush</text>
  <text x="625" y="508" text-anchor="middle" class="label">Снижение syscalls в ~16 раз</text>
  <line x1="780" y1="494" x2="835" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="840" y="454" width="270" height="80" class="box-warm"/>
  <text x="975" y="484" text-anchor="middle" class="mono-orange">v0.7.0-step07</text>
  <text x="975" y="508" text-anchor="middle" class="label">Read/WriteDeadline + MaxFrame</text>
'''
    },
    {
        "dir": "sources/8. Методология измерений, бенчмаркинг b.Loop и CPU-профилирование",
        "filename": "cover-module-08-benchmarking-pprof-pgo.svg",
        "code": "MOD 08",
        "title": "МЕТОДОЛОГИЯ ИЗМЕРЕНИЙ, B.LOOP И PPROF CPU",
        "subtitle": "11 глав: Амдал/Литтл, for b.Loop(), DCE и KeepAlive, benchstat, SIGPROF, Flamegraph, инлайнинг AST/IR и PGO",
        "caption": "Инженерная карта Модуля 8: методология замеров без самообмана, for b.Loop(), статистика benchstat, CPU Flamegraph и PGO в TurboCache",
        "alt": "Инженерный чертёж Модуля 8: бенчмаркинг b.Loop, защита от DCE, профилирование CPU SIGPROF, Flamegraph и PGO",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. БЕНЧМАРКИНГ GO 1.27</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">for b.Loop() против b.N</text>
  <text x="230" y="236" text-anchor="middle" class="label">Авто-таймер и защита от DCE</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">Без StopTimer в цикле</text>
  <text x="230" y="327" text-anchor="middle" class="label">KeepAlive (Go 1.7) и ResetTimer</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. СТАТИСТИКА И PPROF CPU</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">benchstat (-count=10, p-val)</text>
  <text x="600" y="236" text-anchor="middle" class="label">Отсеиваем шум и throttling</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">SIGPROF (100 Гц) + Flamegraph</text>
  <text x="600" y="327" text-anchor="middle" class="label">top, list, disasm: flat vs cum</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. PGO И НАГРУЗКА</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">Inlining AST/IR (budget 80)</text>
  <text x="970" y="236" text-anchor="middle" class="label">default.pgo + девиртуализация</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">Open-loop и Coordinated Omission</text>
  <text x="970" y="327" text-anchor="middle" class="label">Честные P95/P99/P999 + Gates</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">ПРОФИЛЬ CPU TURBOCACHE: STEP 01 → FINAL (ГОРЯЧИЙ ПУТЬ)</text>
  <rect x="90" y="454" width="360" height="80" class="box-warm"/>
  <text x="270" y="484" text-anchor="middle" class="mono-orange">step01: Scanner + json + malloc</text>
  <text x="270" y="508" text-anchor="middle" class="label">212 MB alloc за 2 с · jsontext + base64</text>
  <line x1="450" y1="494" x2="525" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="530" y="454" width="580" height="80" class="box-accent"/>
  <text x="820" y="484" text-anchor="middle" class="mono-blue">final: TCBP + memHashAES + mapaccess2_faststr</text>
  <text x="820" y="508" text-anchor="middle" class="label">0 сэмплов mallocgc в топе CPU · +PGO 2–7% на горячем цикле</text>
'''
    },
    {
        "dir": "sources/9. Профилирование памяти, блокировок, Execution Tracer v2 и FlightRecorder",
        "filename": "cover-module-09-memory-trace-flightrecorder.svg",
        "code": "MOD 09",
        "title": "ПАМЯТЬ, TRACE V2, FLIGHTRECORDER И LEAKS",
        "subtitle": "11 глав: alloc_space, правда о ?seconds=30, goroutineleak (1.26+), block vs mutex, Tracer v2, FlightRecorder и zero-alloc",
        "caption": "Инженерная карта Модуля 9: профилирование кучи и горутин (goroutineleak), границы block profile, Execution Tracer v2 и FlightRecorder (project/step08/)",
        "alt": "Инженерный чертёж Модуля 9: pprof heap, профилировщик goroutineleak, block vs mutex, Execution Tracer v2 и FlightRecorder",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. HEAP И GOROUTINELEAK</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">alloc_space vs inuse_space</text>
  <text x="230" y="236" text-anchor="middle" class="label">?seconds=30 без GC · ?gc=1 с GC</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">goroutineleak (Go 1.26–1.27)</text>
  <text x="230" y="327" text-anchor="middle" class="label">Граф достижимости каналов и замков</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. BLOCK, MUTEX И TRACE V2</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">blockevent(): chan / select / sema</text>
  <text x="600" y="236" text-anchor="middle" class="label">Без netpoller и syscalls!</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">Execution Tracer v2 (&lt;1–2% CPU)</text>
  <text x="600" y="327" text-anchor="middle" class="label">Видит сокеты, syscalls и STW</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. FLIGHTRECORDER И ZERO-ALLOC</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">trace.FlightRecorder (Go 1.25+)</text>
  <text x="970" y="236" text-anchor="middle" class="label">Кольцевой буфер + WriteTo на спайке</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">Buffer.Peek, Append*, Reset</text>
  <text x="970" y="327" text-anchor="middle" class="label">runtime/metrics без пауз STW</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">НАБЛЮДАЕМОСТЬ РАНТАЙМА В TURBOCACHE (STEP 08)</text>
  <rect x="90" y="454" width="290" height="80" class="box-accent"/>
  <text x="235" y="484" text-anchor="middle" class="mono-blue">runtime/metrics</text>
  <text x="235" y="508" text-anchor="middle" class="label">/memory/classes/* и /gc/cycles/*</text>
  <line x1="380" y1="494" x2="435" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="440" y="454" width="300" height="80" class="box-dark"/>
  <text x="590" y="484" text-anchor="middle" class="mono-bold">FlightRecorder (512 KiB ring)</text>
  <text x="590" y="508" text-anchor="middle" class="label">Сброс трассы при SlowThreshold</text>
  <line x1="740" y1="494" x2="795" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="800" y="454" width="310" height="80" class="box-warm"/>
  <text x="955" y="484" text-anchor="middle" class="mono-orange">v0.8.0-step08</text>
  <text x="955" y="508" text-anchor="middle" class="label">Контроль goroutineleak = 0</text>
'''
    },
    {
        "dir": "sources/10. Глубокая отладка Delve, Core Dumps, Production Performance и финал TurboCache",
        "filename": "cover-module-10-delve-prod-turbocache-final.svg",
        "code": "MOD 10",
        "title": "DELVE, CORE DUMPS, PRODUCTION И ФИНАЛ TURBOCACHE",
        "subtitle": "10 глав: Delve + DWARF 5, dlv core, race/SIGQUIT, Latency RCA, Continuous Profiling, Capacity Planning и финал TurboCache",
        "caption": "Инженерная карта Модуля 10: отладка Delve с DWARF 5, посмертный анализ Core Dumps, расследование latency и итоговый разгон TurboCache в ~17.6x (final/)",
        "alt": "Инженерный чертёж Модуля 10: отладчик Delve и DWARF 5, Core Dumps, дерево решений latency и итоговый проект TurboCache v1.0.0",
        "body": '''
  <rect x="60" y="135" width="340" height="235" rx="6" class="box-accent"/>
  <text x="230" y="166" text-anchor="middle" class="mono-blue">1. ОТЛАДКА DELVE И CORE DUMPS</text>
  <rect x="85" y="188" width="290" height="72" class="box"/>
  <text x="230" y="214" text-anchor="middle" class="mono-bold">dlv debug / attach + DWARF 5</text>
  <text x="230" y="236" text-anchor="middle" class="label">Инспекция runtime.g и регистров</text>
  <rect x="85" y="278" width="290" height="70" class="box-warm"/>
  <text x="230" y="305" text-anchor="middle" class="mono-orange">GOTRACEBACK=crash + dlv core</text>
  <text x="230" y="327" text-anchor="middle" class="label">Отдельные .debug символы в CI</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-bold">2. ПРОДАКШЕН-ДИАГНОСТИКА</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">Дерево Latency RCA</text>
  <text x="600" y="236" text-anchor="middle" class="label">CPU vs GC vs Lock vs Kernel/Net</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="305" text-anchor="middle" class="mono-blue">Continuous Profiling + Capacity</text>
  <text x="600" y="327" text-anchor="middle" class="label">Pyroscope/Parca, антипаттерны</text>

  <rect x="800" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="970" y="166" text-anchor="middle" class="mono-orange">3. ИТОГИ СЕРИИ РАСЧЁТОВ</text>
  <rect x="825" y="188" width="290" height="72" class="box"/>
  <text x="970" y="214" text-anchor="middle" class="mono-bold">TurboCache v1.0.0 (final/)</text>
  <text x="970" y="236" text-anchor="middle" class="label">0 внешних зависимостей · go 1.27</text>
  <rect x="825" y="278" width="290" height="70" class="box-dark"/>
  <text x="970" y="305" text-anchor="middle" class="mono-bold">Мостик к Томам 6 и 7</text>
  <text x="970" y="327" text-anchor="middle" class="label">DSA/LeetCode и Атлас интервью</text>

  <rect x="60" y="398" width="1080" height="162" rx="6" class="box"/>
  <text x="600" y="428" text-anchor="middle" class="mono-bold">ПОДТВЕРЖДЁННЫЙ РАЗГОН TURBOCACHE (GO 1.27.1 · I9-12900K)</text>
  <rect x="90" y="454" width="310" height="80" class="box-warm"/>
  <text x="245" y="484" text-anchor="middle" class="mono-orange">step01 (JSON / 1 Mutex)</text>
  <text x="245" y="508" text-anchor="middle" class="label">~7 430 нс/оп · 716 Б/оп · 13 allocs</text>
  <line x1="400" y1="494" x2="465" y2="494" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="470" y="454" width="310" height="80" class="box-accent"/>
  <text x="625" y="484" text-anchor="middle" class="mono-blue">final (TCBP + Pipelining)</text>
  <text x="625" y="508" text-anchor="middle" class="label">~421 нс/оп · 0 Б/оп · 0 allocs (~17.6x)</text>
  <line x1="780" y1="494" x2="835" y2="494" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="840" y="454" width="270" height="80" class="box-dark"/>
  <text x="975" y="484" text-anchor="middle" class="mono-bold">Store 3.7x · Padded 20.6x</text>
  <text x="975" y="508" text-anchor="middle" class="label">go test -race PASS · тег v1.0.0</text>
'''
    },
]


def main() -> int:
    for item in COVERS:
        media_dir = os.path.join(ROOT, item["dir"], "media")
        os.makedirs(media_dir, exist_ok=True)
        svg_path = os.path.join(media_dir, item["filename"])
        svg_text = HEADER + item["body"] + footer_block(item["code"], item["title"], item["subtitle"])
        ET.fromstring(svg_text)
        with open(svg_path, "w", encoding="utf-8", newline="\n") as fp:
            fp.write(svg_text)

        credits_path = os.path.join(media_dir, "credits.toml")
        entry = {
            "caption": item["caption"],
            "alt": item["alt"],
            "author": "Серия go-textbook-v2 (собственная схема, стиль инженерного чертежа)",
            "license": "own",
            "invert_dark": True,
        }
        block = credits_block(item["filename"], entry, [f"{item['code']}: обложка раздела"])
        write_credits(credits_path, item["filename"], block)
        load_credits(credits_path)
        size_kb = os.path.getsize(svg_path) / 1024.0
        print(f"OK {item['filename']} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
