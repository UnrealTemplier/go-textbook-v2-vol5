#!/usr/bin/env python3
"""
book/tools/generate_diagrams.py
Генерация 40 точных технических SVG-схем Тома 5 в едином стиле инженерного чертежа
(1040x460, светлый фон #fcfaf5, тёмный контур #1e293b, акценты #0369a1 и #c2410c,
invert_dark = true, license = "own") и обновление соответствующих media/credits.toml.
"""

import os
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from book.tools.svg_credits import credits_block, write_credits  # noqa: E402
from engine.media import load_credits  # noqa: E402


def wrap_svg(w: int, h: int, title: str, subtitle: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#e2e8f0" stroke-width="0.7"/>
    </pattern>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#1e293b"/>
    </marker>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#0369a1"/>
    </marker>
    <marker id="arrowOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#c2410c"/>
    </marker>
  </defs>
  <style>
    .bg {{ fill: #fcfaf5; }}
    .frame {{ fill: none; stroke: #1e293b; stroke-width: 2; }}
    .box {{ fill: #ffffff; stroke: #1e293b; stroke-width: 1.8; }}
    .box-accent {{ fill: #f0f9ff; stroke: #0369a1; stroke-width: 2; }}
    .box-warm {{ fill: #fff7ed; stroke: #c2410c; stroke-width: 2; }}
    .box-dark {{ fill: #f1f5f9; stroke: #334155; stroke-width: 1.8; }}
    .line {{ fill: none; stroke: #1e293b; stroke-width: 2; }}
    .line-blue {{ fill: none; stroke: #0369a1; stroke-width: 2.2; }}
    .line-orange {{ fill: none; stroke: #c2410c; stroke-width: 2.2; }}
    .line-dash {{ fill: none; stroke: #64748b; stroke-width: 1.6; stroke-dasharray: 6 4; }}
    .h1 {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 17px; font-weight: 700; fill: #0f172a; }}
    .sub {{ font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 12.5px; fill: #334155; }}
    .mono {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13px; fill: #0f172a; }}
    .mono-sm {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 11.5px; fill: #334155; }}
    .mono-bold {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13.5px; font-weight: 700; fill: #0f172a; }}
    .mono-blue {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13.5px; font-weight: 700; fill: #0369a1; }}
    .mono-orange {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13.5px; font-weight: 700; fill: #c2410c; }}
    .label {{ font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 12px; fill: #475569; }}
  </style>
  <rect width="{w}" height="{h}" class="bg"/>
  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" fill="url(#grid)"/>
  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" class="frame"/>
  <rect x="16" y="16" width="{w - 32}" height="58" fill="#f8fafc" stroke="#1e293b" stroke-width="1.6"/>
  <rect x="16" y="16" width="8" height="58" fill="#0369a1"/>
  <text x="38" y="42" class="h1">{title}</text>
  <text x="38" y="63" class="sub">{subtitle}</text>
{body}
</svg>
'''


M1 = "sources/1. Компилятор Go, SSA, ассемблер Plan 9 и устройство бинарника"
M2 = "sources/2. Планировщик GMP, горутины, примитивы синхронизации и модель памяти"
M3 = "sources/3. Память Go — Escape Analysis, аллокатор mheap, Tricolor и Green Tea GC"
M4 = "sources/4. Структуры данных Go, Swiss Tables, система типов, reflect, unsafe и cgo"
M5 = "sources/5. Архитектура CPU, кэши и аппаратная модель памяти глазами Go"
M6 = "sources/6. Ядро Linux и системное программирование глазами Go"
M7 = "sources/7. Глубокий сетевой стек Linux, TCP, QUIC и сеть глазами Go"
M8 = "sources/8. Методология измерений, бенчмаркинг b.Loop и CPU-профилирование"
M9 = "sources/9. Профилирование памяти, блокировок, Execution Tracer v2 и FlightRecorder"
M10 = "sources/10. Глубокая отладка Delve, Core Dumps, Production Performance и финал TurboCache"

DIAGRAMS = [
    # --- МОДУЛЬ 1 ---
    {
        "dir": M1, "filename": "compiler-pipeline-ir-ssa.svg",
        "title": "ПАЙПЛАЙН КОМПИЛЯТОРА GO (SYNTAX → TYPES2 → IR → SSA → OBJ)",
        "subtitle": "Почему Inlining и Escape Analysis работают на ir.Nodes ДО генерации графа SSA",
        "caption": "Фазы компилятора Go: лексика и AST, проверка типов types2, единое представление ir.Nodes, проходы SSA и ассемблер Plan 9",
        "alt": "Схема этапов компиляции Go от исходного кода до объектного файла через ir.Nodes и SSA",
        "body": '''
  <rect x="38" y="115" width="170" height="105" rx="5" class="box"/>
  <text x="123" y="145" text-anchor="middle" class="mono-bold">1. syntax</text>
  <text x="123" y="168" text-anchor="middle" class="label">Лексер + Парсер</text>
  <text x="123" y="188" text-anchor="middle" class="mono-sm">Синтаксис AST</text>
  <line x1="208" y1="167" x2="236" y2="167" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="240" y="115" width="170" height="105" rx="5" class="box"/>
  <text x="325" y="145" text-anchor="middle" class="mono-bold">2. types2</text>
  <text x="325" y="168" text-anchor="middle" class="label">Type Checking</text>
  <text x="325" y="188" text-anchor="middle" class="mono-sm">Generic-инстанциация</text>
  <line x1="410" y1="167" x2="438" y2="167" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="442" y="105" width="240" height="125" rx="6" class="box-accent"/>
  <text x="562" y="135" text-anchor="middle" class="mono-blue">3. noder → ir.Nodes</text>
  <text x="562" y="160" text-anchor="middle" class="mono-sm">Inlining (budget = 80)</text>
  <text x="562" y="180" text-anchor="middle" class="mono-sm">Escape Analysis (heap/stack)</text>
  <text x="562" y="200" text-anchor="middle" class="mono-sm">Девиртуализация PGO</text>
  <line x1="682" y1="167" x2="710" y2="167" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="714" y="105" width="290" height="125" rx="6" class="box-warm"/>
  <text x="859" y="135" text-anchor="middle" class="mono-orange">4. ssagen → SSA → obj</text>
  <text x="859" y="160" text-anchor="middle" class="mono-sm">DCE, CSE, BCE (prove)</text>
  <text x="859" y="180" text-anchor="middle" class="mono-sm">Lowering (x86/ARM64)</text>
  <text x="859" y="200" text-anchor="middle" class="mono-sm">RegAlloc → машинный код</text>

  <rect x="38" y="268" width="966" height="145" rx="6" class="box-dark"/>
  <text x="521" y="298" text-anchor="middle" class="mono-bold">КРИТИЧЕСКИЙ ПОРЯДОК ОПТИМИЗАЦИЙ</text>
  <text x="65" y="330" class="sub">1. Inlining (CanInline, budget=80) работает по IR-узлам до построения SSA: встроенная функция открывает переменные для Escape Analysis.</text>
  <text x="65" y="356" class="sub">2. Escape Analysis (go build -gcflags="-m=2") решает судьбу аллокаций до ssagen (maxStackVarSize = 64 KiB).</text>
  <text x="65" y="382" class="sub">3. SSA-проход prove устраняет лишние проверки границ слайса (-d=ssa/check_bce=1) и мёртвый код перед распределением регистров.</text>
'''
    },
    {
        "dir": M1, "filename": "abi-internal-registers-amd64.svg",
        "title": "РЕГИСТРОВЫЙ ВЫЗОВ ABIINTERNAL (AMD64, GO 1.17+)",
        "subtitle": "9 целочисленных регистров без RDX (closure context), 15 float-регистров и выделенный R14 под текущую горутину g",
        "caption": "Распределение регистров ABIInternal на x86-64: передача аргументов без стека, зарезервированные RDX и R14 и адаптер ABIWrapper",
        "alt": "Карта регистров ABIInternal в Go на архитектуре amd64 с исключением RDX и закреплением R14 за g",
        "body": '''
  <rect x="38" y="100" width="600" height="205" rx="6" class="box-accent"/>
  <text x="338" y="128" text-anchor="middle" class="mono-blue">9 ЦЕЛОЧИСЛЕННЫХ АРГУМЕНТОВ / ВОЗВРАТОВ</text>
  <rect x="58" y="148" width="84" height="52" class="box"/><text x="100" y="179" text-anchor="middle" class="mono-bold">1. RAX</text>
  <rect x="152" y="148" width="84" height="52" class="box"/><text x="194" y="179" text-anchor="middle" class="mono-bold">2. RBX</text>
  <rect x="246" y="148" width="84" height="52" class="box"/><text x="288" y="179" text-anchor="middle" class="mono-bold">3. RCX</text>
  <rect x="340" y="148" width="84" height="52" class="box"/><text x="382" y="179" text-anchor="middle" class="mono-bold">4. RDI</text>
  <rect x="434" y="148" width="84" height="52" class="box"/><text x="476" y="179" text-anchor="middle" class="mono-bold">5. RSI</text>
  <rect x="528" y="148" width="84" height="52" class="box"/><text x="570" y="179" text-anchor="middle" class="mono-bold">6. R8</text>
  <rect x="152" y="218" width="90" height="52" class="box"/><text x="197" y="249" text-anchor="middle" class="mono-bold">7. R9</text>
  <rect x="256" y="218" width="90" height="52" class="box"/><text x="301" y="249" text-anchor="middle" class="mono-bold">8. R10</text>
  <rect x="360" y="218" width="90" height="52" class="box"/><text x="405" y="249" text-anchor="middle" class="mono-bold">9. R11</text>

  <rect x="660" y="100" width="344" height="205" rx="6" class="box-warm"/>
  <text x="832" y="128" text-anchor="middle" class="mono-orange">СПЕЦИАЛЬНЫЕ РЕГИСТРЫ</text>
  <rect x="682" y="148" width="300" height="62" class="box"/>
  <text x="832" y="174" text-anchor="middle" class="mono-orange">RDX — ИСКЛЮЧЁН ИЗ ПУЛА</text>
  <text x="832" y="196" text-anchor="middle" class="label">Указатель контекста замыкания (ctxt)</text>
  <rect x="682" y="222" width="300" height="62" class="box"/>
  <text x="832" y="248" text-anchor="middle" class="mono-blue">R14 (arm64: R28) = *runtime.g</text>
  <text x="832" y="270" text-anchor="middle" class="label">Пролог: CMPQ SP, 16(R14) вместо TLS</text>

  <rect x="38" y="325" width="966" height="92" rx="6" class="box-dark"/>
  <text x="65" y="355" class="mono-bold">Add(a, b int) int под ABIInternal:</text>
  <text x="360" y="355" class="mono-blue">ADDQ BX, AX ; RET (0 обращений к стеку)</text>
  <text x="65" y="385" class="sub">Переход к стековому ABI0 (Plan 9 asm, cgo) и reflect.Value.Call идёт через сгенерированный адаптер ABIWrapper; X0–X14 — 15 float-регистров.</text>
'''
    },
    {
        "dir": M1, "filename": "open-coded-defer-stack.svg",
        "title": "ЭВОЛЮЦИЯ DEFER: ОТ КУЧИ К OPEN-CODED DEFER",
        "subtitle": "Условия инлайнинга отложенных вызовов в эпилог функции без выделения структуры _defer",
        "caption": "Механика open-coded defer в Go: битовая маска deferBits на стеке и ограничения 8 defer / 15 произведений с return",
        "alt": "Сравнение стекового _defer в цикле и быстрого open-coded defer через битовую маску на стеке",
        "body": '''
  <rect x="38" y="102" width="465" height="210" rx="6" class="box-accent"/>
  <text x="270" y="132" text-anchor="middle" class="mono-blue">БЫСТРЫЙ ПУТЬ: OPEN-CODED DEFER (GO 1.14+)</text>
  <rect x="62" y="152" width="417" height="58" class="box"/>
  <text x="270" y="176" text-anchor="middle" class="mono-bold">deferBits uint8 на стеке (1 бит = 1 defer)</text>
  <text x="270" y="196" text-anchor="middle" class="label">Достигли defer mu.Unlock() → ставим бит = 1</text>
  <rect x="62" y="224" width="417" height="68" class="box-dark"/>
  <text x="270" y="248" text-anchor="middle" class="mono-bold">Обычный return: проверка битов в эпилоге</text>
  <text x="270" y="270" text-anchor="middle" class="label">~1–2 нс без вызова runtime.deferprocStack</text>

  <rect x="536" y="102" width="468" height="210" rx="6" class="box-warm"/>
  <text x="770" y="132" text-anchor="middle" class="mono-orange">ГРАНИЦЫ ОТКАТА НА _DEFER</text>
  <rect x="560" y="152" width="420" height="44" class="box"/><text x="770" y="179" text-anchor="middle" class="mono-sm">1. Число defer в функции &gt; 8</text>
  <rect x="560" y="204" width="420" height="44" class="box"/><text x="770" y="231" text-anchor="middle" class="mono-sm">2. (число defer) * (число return) &gt; 15</text>
  <rect x="560" y="256" width="420" height="44" class="box"/><text x="770" y="283" text-anchor="middle" class="mono-sm">3. defer внутри цикла for (динамическое число)</text>

  <rect x="38" y="330" width="966" height="88" rx="6" class="box"/>
  <text x="521" y="360" text-anchor="middle" class="mono-bold">ПРИ ПАНИКЕ ИЛИ RECOVER</text>
  <text x="521" y="388" text-anchor="middle" class="sub">Рантайм читает таблицу open-coded метаданных из .gopclntab, чтобы раскрутить стек даже без списка _defer.</text>
'''
    },
    {
        "dir": M1, "filename": "elf-gopclntab-dwarf5-layout.svg",
        "title": "СТРУКТУРА БИНАРНИКА GO: .GOPCLNTAB И DWARF 5",
        "subtitle": "Почему -ldflags=\"-s -w\" сохраняет номера строк в panic(), но лишает Delve отладочных типов",
        "caption": "Секции ELF-бинарника Go: код .text, таблица .gopclntab (не удаляется -s -w) и отладочные секции DWARF 5",
        "alt": "Схема секций ELF-бинарника Go с разделением на обязательный .gopclntab и удаляемые .symtab и DWARF 5",
        "body": '''
  <rect x="38" y="105" width="225" height="200" rx="6" class="box"/>
  <text x="150" y="135" text-anchor="middle" class="mono-bold">.text + .rodata</text>
  <text x="150" y="165" text-anchor="middle" class="label">Машинный код и строки</text>
  <text x="150" y="195" text-anchor="middle" class="mono-sm">OverlayFS Page Sharing</text>
  <text x="150" y="218" text-anchor="middle" class="label">при общем слое образа</text>
  <text x="150" y="255" text-anchor="middle" class="mono-orange">UPX ломает sharing</text>
  <text x="150" y="278" text-anchor="middle" class="label">(частная анонимная RAM)</text>

  <rect x="285" y="105" width="340" height="200" rx="6" class="box-accent"/>
  <text x="455" y="135" text-anchor="middle" class="mono-blue">.gopclntab (ВСЕГДА В БИНАРНИКЕ)</text>
  <text x="455" y="165" text-anchor="middle" class="mono-sm">PC → файл, строка, имя функции</text>
  <text x="455" y="192" text-anchor="middle" class="mono-sm">Stack Maps для сканера GC</text>
  <text x="455" y="219" text-anchor="middle" class="mono-sm">Open-coded defer и caller PC</text>
  <rect x="308" y="242" width="294" height="44" class="box"/>
  <text x="455" y="269" text-anchor="middle" class="mono-blue">Стек-трейсы panic() работают с -s -w</text>

  <rect x="648" y="105" width="356" height="200" rx="6" class="box-warm"/>
  <text x="826" y="135" text-anchor="middle" class="mono-orange">.symtab И DWARF 5 (GO 1.25+)</text>
  <text x="826" y="165" text-anchor="middle" class="mono-sm">-s удаляет таблицу символов .symtab</text>
  <text x="826" y="192" text-anchor="middle" class="mono-sm">-w отключает секции .debug_* (DWARF 5)</text>
  <text x="826" y="219" text-anchor="middle" class="label">Уменьшает бинарник на 25–35%</text>
  <rect x="670" y="242" width="312" height="44" class="box"/>
  <text x="826" y="269" text-anchor="middle" class="mono-orange">Нужны Delve (dlv) и core dumps</text>

  <rect x="38" y="325" width="966" height="92" rx="6" class="box-dark"/>
  <text x="521" y="356" text-anchor="middle" class="mono-bold">ПРАКТИКА ПРОДАКШЕНА</text>
  <text x="521" y="386" text-anchor="middle" class="sub">Сборка без -s -w + objcopy --only-keep-debug → продакшен-образ с -s -w и отдельный артефакт .debug для посмертного dlv core.</text>
'''
    },

    # --- МОДУЛЬ 2 ---
    {
        "dir": M2, "filename": "gmp-lrq-grq-sysmon.svg",
        "title": "АРХИТЕКТУРА ПЛАНИРОВЩИКА GO: G, M (M.G0), P И SYSMON",
        "subtitle": "Локальная очередь LRQ на 256 слотов, приоритетный runnext, сброс runqputslow(128) и собственный g0 у каждого потока M",
        "caption": "Схема планировщика GMP: локальные очереди P, потоки M со своими стеками g0, глобальная очередь GRQ и системный монитор sysmon",
        "alt": "Схема взаимодействия G, M с g0, P с LRQ 256 и runnext, глобальной очереди и sysmon",
        "body": '''
  <rect x="38" y="100" width="320" height="220" rx="6" class="box-accent"/>
  <text x="198" y="128" text-anchor="middle" class="mono-blue">Процессор P0</text>
  <rect x="60" y="145" width="276" height="42" class="box-warm"/>
  <text x="198" y="171" text-anchor="middle" class="mono-orange">runnext (1 приоритетный слот)</text>
  <rect x="60" y="198" width="276" height="58" class="box"/>
  <text x="198" y="222" text-anchor="middle" class="mono-bold">LRQ: ring buffer [256]*g</text>
  <text x="198" y="242" text-anchor="middle" class="label">257-я G → runqputslow (128 в GRQ)</text>
  <rect x="60" y="268" width="276" height="38" class="box-dark"/>
  <text x="198" y="292" text-anchor="middle" class="mono-sm">M0 + свой m.g0 (стек планировщика)</text>

  <rect x="392" y="100" width="260" height="220" rx="6" class="box"/>
  <text x="522" y="128" text-anchor="middle" class="mono-bold">Глобальная GRQ (sched.runq)</text>
  <text x="522" y="158" text-anchor="middle" class="label">Перелив при переполнении LRQ</text>
  <text x="522" y="180" text-anchor="middle" class="label">Проверка раз в 61 тик (1/61)</text>
  <rect x="415" y="205" width="214" height="96" class="box-dark"/>
  <text x="522" y="232" text-anchor="middle" class="mono-bold">Netpoller (epoll/kqueue)</text>
  <text x="522" y="255" text-anchor="middle" class="label">Асинхронные сокеты без</text>
  <text x="522" y="275" text-anchor="middle" class="label">блокировки потока ОС M</text>

  <rect x="686" y="100" width="318" height="220" rx="6" class="box-warm"/>
  <text x="845" y="128" text-anchor="middle" class="mono-orange">sysmon (поток без P)</text>
  <text x="845" y="160" text-anchor="middle" class="mono-sm">1. Retake: handoffp долгих syscall</text>
  <text x="845" y="184" text-anchor="middle" class="mono-sm">   (20 мкс с LRQ / 10 мс пусто)</text>
  <text x="845" y="212" text-anchor="middle" class="mono-sm">2. Вытеснение &gt;10 мс (SIGURG / Win32)</text>
  <text x="845" y="240" text-anchor="middle" class="mono-sm">3. Container GOMAXPROCS (Go 1.25+)</text>
  <text x="845" y="268" text-anchor="middle" class="mono-sm">4. Принудительный netpoll &amp; GC</text>

  <line x1="358" y1="210" x2="390" y2="210" class="line-orange" marker-end="url(#arrowOrange)"/>
  <line x1="652" y1="210" x2="684" y2="210" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="38" y="338" width="966" height="80" rx="6" class="box-dark"/>
  <text x="521" y="368" text-anchor="middle" class="mono-bold">WORK STEALING: ПОИСК РАБОТЫ В FINDRUNNABLE()</text>
  <text x="521" y="394" text-anchor="middle" class="sub">runnext → локальная LRQ → GRQ (1/61) → Netpoller → кража половины LRQ у случайного соседа P → сон M.</text>
'''
    },
    {
        "dir": M2, "filename": "goroutine-stack-growth-copystack.svg",
        "title": "ДИНАМИЧЕСКИЙ СТЕК ГОРУТИНЫ: ПРОЛОГ И COPYSTACK",
        "subtitle": "Проверка переполнения через регистр R14 (CMPQ SP, 16(R14)) и перенос стека с пересчётом указателей",
        "caption": "Рост стека горутины от 2 КБ: аппаратный пролог с R14, вызов runtime.morestack и перенос кадров через copystack",
        "alt": "Схема пролога стека CMPQ SP, 16(R14) и расширения непрерывного стека горутины через copystack",
        "body": '''
  <rect x="38" y="105" width="290" height="205" rx="6" class="box-accent"/>
  <text x="183" y="135" text-anchor="middle" class="mono-blue">1. Пролог функции</text>
  <rect x="58" y="155" width="250" height="65" class="box"/>
  <text x="183" y="182" text-anchor="middle" class="mono-bold">CMPQ SP, 16(R14)</text>
  <text x="183" y="204" text-anchor="middle" class="label">R14 = *g · 16(R14) = stackguard0</text>
  <rect x="58" y="232" width="250" height="58" class="box-warm"/>
  <text x="183" y="258" text-anchor="middle" class="mono-orange">JLS morestack_noctxt</text>
  <text x="183" y="278" text-anchor="middle" class="label">Или StackPreempt при сигнале</text>
  <line x1="328" y1="205" x2="368" y2="205" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="372" y="105" width="300" height="205" rx="6" class="box"/>
  <text x="522" y="135" text-anchor="middle" class="mono-bold">2. Переход на g0 (newstack)</text>
  <rect x="392" y="155" width="260" height="58" class="box-dark"/>
  <text x="522" y="180" text-anchor="middle" class="mono-bold">Старый стек (2 КБ)</text>
  <text x="522" y="200" text-anchor="middle" class="label">Местные переменные и указатели</text>
  <rect x="392" y="226" width="260" height="64" class="box-accent"/>
  <text x="522" y="252" text-anchor="middle" class="mono-blue">Новый стек (2x = 4 КБ)</text>
  <text x="522" y="274" text-anchor="middle" class="label">memmove + сдвиг указателей + delta</text>
  <line x1="672" y1="205" x2="712" y2="205" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="716" y="105" width="288" height="205" rx="6" class="box-dark"/>
  <text x="860" y="135" text-anchor="middle" class="mono-bold">3. Гарантия безопасности</text>
  <text x="860" y="170" text-anchor="middle" class="mono-sm">Стек непрерывный (contiguous)</text>
  <text x="860" y="196" text-anchor="middle" class="mono-sm">Нет сплит-стеков hot-split</text>
  <text x="860" y="222" text-anchor="middle" class="mono-sm">Указатель на стековую</text>
  <text x="860" y="244" text-anchor="middle" class="mono-sm">переменную не передаётся</text>
  <text x="860" y="266" text-anchor="middle" class="mono-sm">наружу (Escape Analysis)</text>

  <rect x="38" y="330" width="966" height="88" rx="6" class="box"/>
  <text x="521" y="358" text-anchor="middle" class="mono-bold">СЖАТИЕ СТЕКА (SHRINKSTACK)</text>
  <text x="521" y="386" text-anchor="middle" class="sub">Во время GC, если занято &lt; 1/4 стека, рантайм сжимает его вдвое, возвращая память (стартовый минимум 2 КБ против 1–8 МБ у потока ОС).</text>
'''
    },
    {
        "dir": M2, "filename": "hchan-sudog-ring-buffer.svg",
        "title": "КАНАЛ HCHAN: КОЛЬЦЕВОЙ БУФЕР, SUDOG И ПРЯМОЙ ОБМЕН",
        "subtitle": "Механика записи и чтения: lock(c.lock), очереди sendq/recvq, прямой стек→стек и паника closechan",
        "caption": "Устройство runtime.hchan: кольцевой буфер, мьютекс канала, очереди ожидающих горутин sudog и прямая передача между стеками",
        "alt": "Структура runtime.hchan с кольцевым буфером, очередями sendq и recvq и прямой пересылкой стек в стек",
        "body": '''
  <rect x="38" y="102" width="310" height="215" rx="6" class="box-accent"/>
  <text x="193" y="130" text-anchor="middle" class="mono-blue">Отправитель G1</text>
  <rect x="60" y="150" width="266" height="62" class="box"/>
  <text x="193" y="176" text-anchor="middle" class="mono-bold">1. Если есть ждущий в recvq:</text>
  <text x="193" y="198" text-anchor="middle" class="label">Копируем прямо в стек G2 (0 буфера)</text>
  <rect x="60" y="226" width="266" height="72" class="box-warm"/>
  <text x="193" y="252" text-anchor="middle" class="mono-orange">2. Буфер полон (или unbuf):</text>
  <text x="193" y="274" text-anchor="middle" class="label">Создаём sudog → в sendq → gopark</text>

  <rect x="378" y="102" width="300" height="215" rx="6" class="box"/>
  <text x="528" y="130" text-anchor="middle" class="mono-bold">runtime.hchan (в куче)</text>
  <rect x="400" y="148" width="256" height="46" class="box-dark"/>
  <text x="528" y="176" text-anchor="middle" class="mono-sm">buf *unsafe.Pointer (ring, dataqsiz)</text>
  <rect x="400" y="204" width="122" height="46" class="box"/><text x="461" y="232" text-anchor="middle" class="mono-sm">sendx / recvx</text>
  <rect x="534" y="204" width="122" height="46" class="box"/><text x="595" y="232" text-anchor="middle" class="mono-sm">qcount / closed</text>
  <rect x="400" y="260" width="256" height="42" class="box-warm"/>
  <text x="528" y="286" text-anchor="middle" class="mono-orange">lock mutex (внутренний спин/futex)</text>

  <rect x="708" y="102" width="296" height="215" rx="6" class="box-dark"/>
  <text x="856" y="130" text-anchor="middle" class="mono-bold">Получатель G2</text>
  <rect x="730" y="150" width="252" height="62" class="box"/>
  <text x="856" y="176" text-anchor="middle" class="mono-bold">recvq.dequeue() / buf[recvx]</text>
  <text x="856" y="198" text-anchor="middle" class="label">Будит писателя из sendq через goready</text>
  <rect x="730" y="226" width="252" height="72" class="box-warm"/>
  <text x="856" y="252" text-anchor="middle" class="mono-orange">close(ch) → closechan()</text>
  <text x="856" y="274" text-anchor="middle" class="label">recvq → zero, sendq → PANIC</text>

  <line x1="348" y1="180" x2="376" y2="180" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="678" y1="180" x2="706" y2="180" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box"/>
  <text x="521" y="364" text-anchor="middle" class="mono-bold">ВАЖНАЯ ДЕТАЛЬ SELECT (SELLOCK)</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Перед блокировкой select сортирует каналы по адресу hchan и пропускает дубли (if c0 != c), исключая само-deadlock на одном канале.</text>
'''
    },
    {
        "dir": M2, "filename": "synctest-bubble-virtual-clock.svg",
        "title": "ДЕТЕРМИНИРОВАННЫЕ ТЕСТЫ: TESTING/SYNCTEST (GO 1.25–1.27)",
        "subtitle": "Изолированный пузырь горутин (bubble), виртуальные часы 2000-01-01 UTC и критерий durably blocked",
        "caption": "Работа testing/synctest: мгновенная перемотка виртуальных часов в пузыре после входа всех горутин в состояние durably blocked",
        "alt": "Схема работы testing/synctest с изолированным пузырём горутин, виртуальным временем и состоянием durably blocked",
        "body": '''
  <rect x="38" y="102" width="590" height="230" rx="8" class="box-accent"/>
  <text x="333" y="132" text-anchor="middle" class="mono-blue">ИЗОЛИРОВАННЫЙ ПУЗЫРЬ: synctest.Test(t, func(t *testing.T) { ... })</text>
  <rect x="62" y="152" width="165" height="78" class="box"/>
  <text x="144" y="180" text-anchor="middle" class="mono-bold">Test Goroutine</text>
  <text x="144" y="202" text-anchor="middle" class="label">time.Sleep(1500ms)</text>
  <text x="144" y="220" text-anchor="middle" class="mono-sm">synctest.Wait()</text>

  <rect x="252" y="152" width="175" height="78" class="box"/>
  <text x="339" y="180" text-anchor="middle" class="mono-bold">TTL Sweeper G</text>
  <text x="339" y="202" text-anchor="middle" class="label">time.NewTicker(500ms)</text>
  <text x="339" y="220" text-anchor="middle" class="mono-sm">durably blocked</text>

  <rect x="452" y="152" width="154" height="78" class="box-dark"/>
  <text x="529" y="180" text-anchor="middle" class="mono-bold">Fake Clock</text>
  <text x="529" y="202" text-anchor="middle" class="mono-sm">2000-01-01 00:00:00</text>
  <text x="529" y="220" text-anchor="middle" class="label">Прыжок до ближайшего</text>

  <rect x="62" y="246" width="544" height="68" class="box-warm"/>
  <text x="334" y="273" text-anchor="middle" class="mono-orange">Когда ВСЕ горутины в пузыре durably blocked:</text>
  <text x="334" y="295" text-anchor="middle" class="label">Пузырь мгновенно переводит виртуальные часы к ближайшему таймеру (0 мс стены)</text>

  <rect x="656" y="102" width="348" height="230" rx="6" class="box"/>
  <text x="830" y="132" text-anchor="middle" class="mono-bold">ЧТО ТАКОЕ DURABLY BLOCKED?</text>
  <text x="676" y="164" class="mono-blue">Да (пузырь контролирует):</text>
  <text x="676" y="186" class="mono-sm">• time.Sleep / Timer / Ticker</text>
  <text x="676" y="206" class="mono-sm">• chan / select внутри пузыря</text>
  <text x="676" y="226" class="mono-sm">• sync.WaitGroup.Wait / Cond</text>
  <text x="676" y="262" class="mono-orange">Нет (нельзя мешать):</text>
  <text x="676" y="284" class="mono-sm">• sync.Mutex (обычный захват)</text>
  <text x="676" y="304" class="mono-sm">• реальный I/O сети, файлы, внешние G</text>

  <rect x="38" y="348" width="966" height="70" rx="6" class="box-dark"/>
  <text x="521" y="388" text-anchor="middle" class="sub">В TurboCache step02 тест TestStoreTTLSynctest проверяет истечение 1.2s TTL и тикер 500ms детерминированно без единого реального sleep.</text>
'''
    },

    # --- МОДУЛЬ 3 ---
    {
        "dir": M3, "filename": "go-allocator-mcache-mcentral-mheap.svg",
        "title": "ТРЁХУРОВНЕВЫЙ АЛЛОКАТОР GO: MCACHE, MCENTRAL И MHEAP",
        "subtitle": "68 классов размеров (0..67), 136 классов спанов (scan + noscan) и радиксное дерево страниц pageAlloc",
        "caption": "Трёхуровневый аллокатор памяти Go: локальный mcache на каждом P (без блокировок), mcentral по классам и глобальный mheap",
        "alt": "Архитектура аллокатора памяти Go: mcache на 136 спанов, mcentral и mheap с pageAlloc",
        "body": '''
  <rect x="38" y="102" width="295" height="215" rx="6" class="box-accent"/>
  <text x="185" y="130" text-anchor="middle" class="mono-blue">1. mcache (локальный на P)</text>
  <rect x="58" y="150" width="255" height="72" class="box"/>
  <text x="185" y="176" text-anchor="middle" class="mono-bold">alloc [136]*mspan</text>
  <text x="185" y="198" text-anchor="middle" class="label">68 SizeClasses × 2 (scan / noscan)</text>
  <rect x="58" y="236" width="255" height="64" class="box-warm"/>
  <text x="185" y="262" text-anchor="middle" class="mono-orange">Tiny Allocator (&lt;= 16 Б)</text>
  <text x="185" y="282" text-anchor="middle" class="label">0 блокировок · горячий путь</text>
  <line x1="333" y1="205" x2="371" y2="205" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="375" y="102" width="295" height="215" rx="6" class="box"/>
  <text x="522" y="130" text-anchor="middle" class="mono-bold">2. mcentral (глобально × 136)</text>
  <rect x="395" y="150" width="255" height="64" class="box-dark"/>
  <text x="522" y="176" text-anchor="middle" class="mono-bold">partial [2]spanSet</text>
  <text x="522" y="196" text-anchor="middle" class="label">Спаны со свободными слотами</text>
  <rect x="395" y="228" width="255" height="72" class="box-dark"/>
  <text x="522" y="254" text-anchor="middle" class="mono-bold">full [2]spanSet</text>
  <text x="522" y="274" text-anchor="middle" class="label">Полностью занятые (swept/unswept)</text>
  <line x1="670" y1="205" x2="708" y2="205" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="712" y="102" width="292" height="215" rx="6" class="box-warm"/>
  <text x="858" y="130" text-anchor="middle" class="mono-orange">3. mheap + pageAlloc</text>
  <rect x="732" y="150" width="252" height="68" class="box"/>
  <text x="858" y="176" text-anchor="middle" class="mono-bold">Арены по 64 МБ (Linux amd64)</text>
  <text x="858" y="198" text-anchor="middle" class="label">8 КБ страницы · объекты &gt; 32 КБ</text>
  <rect x="732" y="232" width="252" height="68" class="box"/>
  <text x="858" y="258" text-anchor="middle" class="mono-bold">Radix Tree + mmap / madvise</text>
  <text x="858" y="280" text-anchor="middle" class="label">MADV_DONTNEED (Go 1.16+)</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box-dark"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">SIZE SPECIALIZED MALLOC В GO 1.27 (SIZESPECIALIZEDMALLOC = ON)</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Для малых noscan-классов рантайм вызывает специализированные функции mallocgcSmallNoScanSC*, убирая ветвления на горячем пути.</text>
'''
    },
    {
        "dir": M3, "filename": "tiny-allocator-alignup.svg",
        "title": "TINY ALLOCATOR (&lt;= 16 БАЙТ) И ВЫРАВНИВАНИЕ ALIGNUP",
        "subtitle": "Почему int32 после 1-байтового bool встаёт строго на смещение 4, оставляя байты 1..3 под padding",
        "caption": "Упаковка мелких noscan-объектов в 16-байтный Tiny Block с обязательным аппаратным выравниванием tinyoffset через alignUp",
        "alt": "Схема 16-байтного блока Tiny Allocator с bool на смещении 0, padding на 1..3 и int32 на смещении 4..7",
        "body": '''
  <rect x="38" y="110" width="966" height="175" rx="6" class="box"/>
  <text x="521" y="140" text-anchor="middle" class="mono-bold">16-БАЙТНЫЙ TINY BLOCK В MCACHE (TINYOFFSET = 0 → 1 → 4 → 8)</text>

  <rect x="64" y="168" width="60" height="72" class="box-accent"/>
  <text x="94" y="198" text-anchor="middle" class="mono-blue">bool</text>
  <text x="94" y="220" text-anchor="middle" class="mono-sm">off: 0</text>

  <rect x="124" y="168" width="168" height="72" class="box-warm"/>
  <text x="208" y="198" text-anchor="middle" class="mono-orange">PADDING (3 Б)</text>
  <text x="208" y="220" text-anchor="middle" class="mono-sm">off: 1..3 (alignUp)</text>

  <rect x="292" y="168" width="224" height="72" class="box-accent"/>
  <text x="404" y="198" text-anchor="middle" class="mono-blue">int32 (4 байта)</text>
  <text x="404" y="220" text-anchor="middle" class="mono-sm">off: 4..7 (size&amp;3 == 0)</text>

  <rect x="516" y="168" width="460" height="72" class="box-dark"/>
  <text x="746" y="198" text-anchor="middle" class="mono-bold">Свободно 8 байт (off: 8..15)</text>
  <text x="746" y="220" text-anchor="middle" class="label">Доступно для следующих мелких noscan-значений или выровненных структур</text>

  <rect x="38" y="305" width="966" height="113" rx="6" class="box-dark"/>
  <text x="65" y="335" class="mono-bold">ПОЧЕМУ НЕЛЬЗЯ КЛАСТЬ INT32 ПО СМЕЩЕНИЮ 1 (ПРАВИЛО SRC/RUNTIME/MALLOC.GO):</text>
  <text x="65" y="364" class="mono-sm">if size&amp;7 == 0 { off = alignUp(off, 8) } else if size&amp;3 == 0 { off = alignUp(off, 4) } else if size&amp;1 == 0 { off = alignUp(off, 2) }</text>
  <text x="65" y="392" class="sub">Невыровненный int32 на ARM/RISC-V вызывает SIGBUS, а на x86 — расщеплённое чтение шины. Минус Tiny: блок живёт до смерти последнего соседа.</text>
'''
    },
    {
        "dir": M3, "filename": "hybrid-write-barrier-tricolor.svg",
        "title": "CONCURRENT TRICOLOR GC И HYBRID WRITE BARRIER (GO 1.8+)",
        "subtitle": "Объединение барьеров Yuasa (deletion) и Dijkstra (insertion) устранило STW-пересканирование стеков",
        "caption": "Работа гибридного барьера записи при перезаписи указателя во время фазы mark: защита достижимых объектов без повторной остановки стеков",
        "alt": "Схема работы Hybrid Write Barrier с буферизацией старого и нового указателей в wbBuf",
        "body": '''
  <rect x="38" y="102" width="290" height="215" rx="6" class="box"/>
  <text x="183" y="130" text-anchor="middle" class="mono-bold">Три цвета объектов</text>
  <rect x="58" y="150" width="250" height="44" class="box"/><text x="183" y="177" text-anchor="middle" class="mono-sm">Белый: кандидат на Sweep</text>
  <rect x="58" y="204" width="250" height="44" class="box-accent"/><text x="183" y="231" text-anchor="middle" class="mono-blue">Серый: в очереди на скан полей</text>
  <rect x="58" y="258" width="250" height="44" class="box-dark"/><text x="183" y="285" text-anchor="middle" class="mono-bold">Чёрный: проверен (дети серые)</text>

  <rect x="358" y="102" width="646" height="215" rx="6" class="box-warm"/>
  <text x="681" y="130" text-anchor="middle" class="mono-orange">ГИБРИДНЫЙ БАРЬЕР ПРИ ЗАПИСИ *slot = ptr (ТОЛЬКО В ФАЗЕ MARK)</text>
  <rect x="382" y="152" width="286" height="90" class="box"/>
  <text x="525" y="180" text-anchor="middle" class="mono-bold">1. shade(*slot) [Yuasa]</text>
  <text x="525" y="204" text-anchor="middle" class="label">Старый указатель в wbBuf</text>
  <text x="525" y="224" text-anchor="middle" class="label">(не потерять скрытый граф)</text>

  <rect x="692" y="152" width="288" height="90" class="box-accent"/>
  <text x="836" y="180" text-anchor="middle" class="mono-blue">2. if curStackGrey: shade(ptr)</text>
  <text x="836" y="204" text-anchor="middle" class="label">Новый указатель тоже в wbBuf,</text>
  <text x="836" y="224" text-anchor="middle" class="label">пока стек горутины не чёрный</text>

  <text x="681" y="282" text-anchor="middle" class="mono-bold">Локальный буфер P (wbBuf[512]) сбрасывается пакетом без глобального замка</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box-dark"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">КОРНЕВОЕ МНОЖЕСТВО (GC ROOTS) И ОТСУТСТВИЕ STW-ПЕРЕСКАНИРОВАНИЯ</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Стеки горутин сканируются конкурентно 1 раз; глобальные переменные в .data/.bss с указателями тоже входят в корни. STW1 и STW2 &lt; 1 мс.</text>
'''
    },
    {
        "dir": M3, "filename": "greentea-gc-span-queues.svg",
        "title": "GREEN TEA GC (GO 1.25 OPT-IN, GO 1.26–1.27 ПО УМОЛЧАНИЮ)",
        "subtitle": "Переход от случайных прыжков по объектам к пакетному сканированию горячих 8-КБ спанов",
        "caption": "Сравнение классического обхода графа объектов и спан-ориентированного Green Tea GC с битовыми картами marks и scans",
        "alt": "Сравнение классической очереди объектов GC с FIFO-очередью 8-КБ спанов в Green Tea GC",
        "body": '''
  <rect x="38" y="102" width="450" height="225" rx="6" class="box-warm"/>
  <text x="263" y="132" text-anchor="middle" class="mono-orange">КЛАССИЧЕСКИЙ MARK (ДО GO 1.26)</text>
  <rect x="60" y="152" width="406" height="58" class="box"/>
  <text x="263" y="176" text-anchor="middle" class="mono-bold">LIFO-очередь отдельных указателей (gcWork)</text>
  <text x="263" y="196" text-anchor="middle" class="label">Каждый pop ведёт в случайный спан в RAM</text>
  <rect x="60" y="226" width="406" height="80" class="box-dark"/>
  <text x="263" y="254" text-anchor="middle" class="mono-orange">35–90% времени Mark = ожидание DRAM</text>
  <text x="263" y="276" text-anchor="middle" class="label">L1/L2/L3 cache misses (~100 нс на каждый переход)</text>

  <line x1="488" y1="215" x2="532" y2="215" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="536" y="102" width="468" height="225" rx="6" class="box-accent"/>
  <text x="770" y="132" text-anchor="middle" class="mono-blue">GREEN TEA GC (СПАНЫ 8 КБ В GO 1.26–1.27)</text>
  <rect x="558" y="152" width="424" height="58" class="box"/>
  <text x="770" y="176" text-anchor="middle" class="mono-bold">1. Ставим бит в marks и спан в FIFO-очередь</text>
  <text x="770" y="196" text-anchor="middle" class="label">Объект не сканируется сразу при обнаружении</text>
  <rect x="558" y="226" width="424" height="80" class="box"/>
  <text x="770" y="254" text-anchor="middle" class="mono-blue">2. Берём спан целиком: diff = marks ^ scans</text>
  <text x="770" y="276" text-anchor="middle" class="label">Линейный обход объектов в горячих кэш-линиях (+SIMD)</text>

  <rect x="38" y="344" width="966" height="74" rx="6" class="box-dark"/>
  <text x="521" y="385" text-anchor="middle" class="sub">Итог: резкое снижение простоев памяти и нагрузки GC на CPU в микросервисах с миллионами мелких графов (и дополняется noscan Zero-GC).</text>
'''
    },

    # --- МОДУЛЬ 4 ---
    {
        "dir": M4, "filename": "slice-header-growslice.svg",
        "title": "ЗАГОЛОВОК SLICE И РОСТ В GROWSLICE (GO 1.27)",
        "subtitle": "Почему append к make([]int, 0) сразу даёт cap = 4 (32-Б класс размера) и где пролегает порог 256",
        "caption": "Устройство runtime.slice (ptr, len, cap) и формула роста ёмкости growslice с округлением до классов размеров аллокатора",
        "alt": "Схема заголовка слайса из 24 байт и графика переключения коэффициента роста 2x в 1.25x на пороге 256",
        "body": '''
  <rect x="38" y="102" width="380" height="205" rx="6" class="box-accent"/>
  <text x="228" y="130" text-anchor="middle" class="mono-blue">runtime.slice (24 байта на amd64)</text>
  <rect x="60" y="150" width="108" height="75" class="box"/>
  <text x="114" y="182" text-anchor="middle" class="mono-bold">array ptr</text>
  <text x="114" y="204" text-anchor="middle" class="mono-sm">8 байт</text>
  <rect x="174" y="150" width="108" height="75" class="box"/>
  <text x="228" y="182" text-anchor="middle" class="mono-bold">len int</text>
  <text x="228" y="204" text-anchor="middle" class="mono-sm">8 байт</text>
  <rect x="288" y="150" width="108" height="75" class="box"/>
  <text x="342" y="182" text-anchor="middle" class="mono-bold">cap int</text>
  <text x="342" y="204" text-anchor="middle" class="mono-sm">8 байт</text>
  <text x="228" y="264" text-anchor="middle" class="label">Слайсы с общим array делят память (алиасинг)</text>
  <text x="228" y="286" text-anchor="middle" class="mono-orange">Защита: full slice expr s[:2:2]</text>

  <rect x="444" y="102" width="560" height="205" rx="6" class="box"/>
  <text x="724" y="130" text-anchor="middle" class="mono-bold">ФОРМУЛА NEXTSLICECAP + ROUNDUPSIZE</text>
  <rect x="468" y="150" width="248" height="76" class="box-dark"/>
  <text x="592" y="178" text-anchor="middle" class="mono-bold">oldCap &lt; 256</text>
  <text x="592" y="202" text-anchor="middle" class="mono-blue">newcap = 2 × oldCap</text>
  <rect x="734" y="150" width="248" height="76" class="box-warm"/>
  <text x="858" y="178" text-anchor="middle" class="mono-bold">oldCap &gt;= 256</text>
  <text x="858" y="202" text-anchor="middle" class="mono-orange">шаг += (cap + 3*256)/4</text>
  <text x="724" y="258" text-anchor="middle" class="mono-sm">Затем байты округляются до SizeClass (roundupsize)</text>
  <text x="724" y="282" text-anchor="middle" class="label">make([]int, 0) на стеке → 32-Б буфер: первый append даёт cap = 4</text>

  <rect x="38" y="325" width="966" height="93" rx="6" class="box-dark"/>
  <text x="521" y="355" text-anchor="middle" class="mono-bold">ПРЕДВЫДЕЛЕНИЕ MAKE([]T, 0, N)</text>
  <text x="521" y="384" text-anchor="middle" class="sub">Исключает серию промежуточных переаллокаций (0 → 4 → 8 → 16 → 32...) и копирований memmove в горячем цикле.</text>
'''
    },
    {
        "dir": M4, "filename": "swiss-tables-8slot-control-word.svg",
        "title": "SWISS TABLES В GO 1.24–1.27 (INTERNAL/RUNTIME/MAPS)",
        "subtitle": "Группы по 8 слотов, 64-битное управляющее слово ctrl с 7-битными тегами H2 и параллельный SWAR/SIMD-поиск",
        "caption": "Архитектура Swiss Tables в стандартной мапе Go 1.27: 8-слотовая группа с управляющим словом ctrl (H2) и разделением таблицы в directory",
        "alt": "Устройство группы Swiss Table из 8 слотов и 64-битного управляющего слова с 7-битными тегами H2",
        "body": '''
  <rect x="38" y="102" width="585" height="220" rx="6" class="box-accent"/>
  <text x="330" y="130" text-anchor="middle" class="mono-blue">ГРУППА SWISS TABLE (8 СЛОТОВ K/V)</text>
  <rect x="60" y="148" width="540" height="58" class="box"/>
  <text x="330" y="172" text-anchor="middle" class="mono-bold">ctrl uint64: 8 байт метаданных по 1 байту на слот</text>
  <text x="330" y="192" text-anchor="middle" class="mono-sm">[0x80 empty | 0xFE deleted | 0b0xxxxxxx H2 (7 бит хеша)]</text>

  <rect x="60" y="218" width="128" height="82" class="box-dark"/><text x="124" y="252" text-anchor="middle" class="mono-sm">Slot 0 (K, V)</text><text x="124" y="274" text-anchor="middle" class="label">inline &lt;= 128 Б</text>
  <rect x="196" y="218" width="128" height="82" class="box-dark"/><text x="260" y="252" text-anchor="middle" class="mono-sm">Slot 1 (K, V)</text><text x="260" y="274" text-anchor="middle" class="label">1 проверка ctrl</text>
  <rect x="332" y="218" width="128" height="82" class="box-dark"/><text x="396" y="252" text-anchor="middle" class="mono-sm">... Slot 6</text><text x="396" y="274" text-anchor="middle" class="label">без pointer chase</text>
  <rect x="468" y="218" width="132" height="82" class="box-warm"/><text x="534" y="252" text-anchor="middle" class="mono-orange">Slot 7 (K, V)</text><text x="534" y="274" text-anchor="middle" class="label">load factor ~87.5%</text>

  <rect x="650" y="102" width="354" height="220" rx="6" class="box"/>
  <text x="827" y="130" text-anchor="middle" class="mono-bold">АЛГОРИТМ ПОИСКА (PROBE)</text>
  <text x="672" y="162" class="mono-sm">1. hash = memHashAES(key, seed)</text>
  <text x="672" y="186" class="mono-sm">2. H1 (57 бит) → индекс группы</text>
  <text x="672" y="210" class="mono-sm">3. H2 (7 бит) → маска над ctrl</text>
  <text x="672" y="234" class="mono-blue">4. SWAR/SIMD сверяет 8 слотов</text>
  <text x="672" y="258" class="mono-sm">   за 1 такт без сравнения ключей</text>
  <text x="672" y="286" class="label">При &gt;1024 слотах: split table</text>
  <text x="672" y="304" class="label">в directory (постепенный рост)</text>

  <rect x="38" y="340" width="966" height="78" rx="6" class="box-dark"/>
  <text x="521" y="370" text-anchor="middle" class="mono-bold">ОТ КЛАССИЧЕСКОГО BMAP К SWISS TABLES И HASHTRIEMAP</text>
  <text x="521" y="396" text-anchor="middle" class="sub">Исчезли цепочки overflow-бакетов; память компактнее, а в sync.Map (Go 1.24+) работает lock-free чтение по дереву HashTrieMap.</text>
'''
    },
    {
        "dir": M4, "filename": "eface-iface-itab-gcshape.svg",
        "title": "ИНТЕРФЕЙСЫ EFACE / IFACE, ITAB.HASH И GCSHAPE",
        "subtitle": "Быстрая отбраковка по 32-битному хешу + обязательная сверка _type, и разделение int64 vs *int в дженериках",
        "caption": "Внутреннее представление eface и iface с таблицей itab и принцип группировки типов GCShape по размеру, выравниванию и pointer bitmap",
        "alt": "Схема структур eface и iface с itab.hash и правило группировки GCShape с учётом битовой карты указателей",
        "body": '''
  <rect x="38" y="102" width="445" height="215" rx="6" class="box-accent"/>
  <text x="260" y="130" text-anchor="middle" class="mono-blue">eface (any) и iface (методный интерфейс)</text>
  <rect x="60" y="150" width="185" height="65" class="box"/>
  <text x="152" y="176" text-anchor="middle" class="mono-bold">eface (16 Б)</text>
  <text x="152" y="198" text-anchor="middle" class="mono-sm">_type *abi.Type | data</text>
  <rect x="268" y="150" width="195" height="65" class="box"/>
  <text x="365" y="176" text-anchor="middle" class="mono-bold">iface (16 Б)</text>
  <text x="365" y="198" text-anchor="middle" class="mono-sm">tab *itab | data</text>
  <rect x="60" y="232" width="403" height="68" class="box-dark"/>
  <text x="261" y="258" text-anchor="middle" class="mono-bold">x.(T): 1. itab.hash == target.Hash (fast reject)</text>
  <text x="261" y="280" text-anchor="middle" class="label">2. При совпадении обязательна сверка указателей _type</text>

  <rect x="510" y="102" width="494" height="215" rx="6" class="box-warm"/>
  <text x="757" y="130" text-anchor="middle" class="mono-orange">GCSHAPE В ДЖЕНЕРИКАХ: РАЗМЕР + POINTER BITMAP</text>
  <rect x="534" y="152" width="215" height="72" class="box"/>
  <text x="641" y="178" text-anchor="middle" class="mono-bold">int64 (8 Б, bitmap = 0)</text>
  <text x="641" y="202" text-anchor="middle" class="label">Скаляр (GC не сканирует)</text>
  <rect x="768" y="152" width="212" height="72" class="box"/>
  <text x="874" y="178" text-anchor="middle" class="mono-bold">*int (8 Б, bitmap = 1)</text>
  <text x="874" y="202" text-anchor="middle" class="label">Указатель → go.shape.*uint8</text>
  <text x="757" y="264" text-anchor="middle" class="mono-orange">РАЗНЫЕ GCSHAPE, ХОТЯ РАЗМЕР ОДИНАКОВ (8 Б)</text>
  <text x="757" y="288" text-anchor="middle" class="label">Общий код получает словарь *runtime.itab / *dict</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">БОКСИНГ В КУЧУ И КОНСТАНТНЫЙ КЭШ</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Помещение значения в any/iface при побеге в кучу создаёт аллокацию; числа 0..255 читаются из staticuint64s без mallocgc.</text>
'''
    },
    {
        "dir": M4, "filename": "tcbp-binary-frame-layout.svg",
        "title": "БИНАРНЫЙ ПРОТОКОЛ TCBP (TURBOCACHE STEP 04)",
        "subtitle": "Замена JSON+base64 на фиксированный 12-байтный заголовок BigEndian и zero-alloc чтение в scratch",
        "caption": "Формат кадра запроса и ответа TCBP: поля magic, op, keyLen, valLen, ttlSec и read-only unsafe.String для поиска в мапе",
        "alt": "Раскладка бинарного кадра TCBP с 12-байтным заголовком запроса, 5-байтным ответом и контрактом unsafe.String",
        "body": '''
  <rect x="38" y="102" width="966" height="145" rx="6" class="box-accent"/>
  <text x="521" y="130" text-anchor="middle" class="mono-blue">ЗАПРОС TCBP (REQUEST FRAME): 12 БАЙТ ЗАГОЛОВОК + ПОЛЕЗНАЯ НАГРУЗКА</text>
  <rect x="60" y="150" width="95" height="72" class="box-warm"/><text x="107" y="180" text-anchor="middle" class="mono-orange">magic</text><text x="107" y="202" text-anchor="middle" class="mono-sm">1 Б (0x54)</text>
  <rect x="160" y="150" width="90" height="72" class="box"/><text x="205" y="180" text-anchor="middle" class="mono-bold">op</text><text x="205" y="202" text-anchor="middle" class="mono-sm">1 Б (1/2/3)</text>
  <rect x="255" y="150" width="125" height="72" class="box"/><text x="317" y="180" text-anchor="middle" class="mono-bold">keyLen</text><text x="317" y="202" text-anchor="middle" class="mono-sm">2 Б uint16 BE</text>
  <rect x="385" y="150" width="135" height="72" class="box"/><text x="452" y="180" text-anchor="middle" class="mono-bold">valLen</text><text x="452" y="202" text-anchor="middle" class="mono-sm">4 Б uint32 BE</text>
  <rect x="525" y="150" width="135" height="72" class="box"/><text x="592" y="180" text-anchor="middle" class="mono-bold">ttlSec</text><text x="592" y="202" text-anchor="middle" class="mono-sm">4 Б uint32 BE</text>
  <rect x="665" y="150" width="150" height="72" class="box-dark"/><text x="740" y="180" text-anchor="middle" class="mono-bold">Key</text><text x="740" y="202" text-anchor="middle" class="mono-sm">keyLen байт</text>
  <rect x="820" y="150" width="160" height="72" class="box-dark"/><text x="900" y="180" text-anchor="middle" class="mono-bold">Value</text><text x="900" y="202" text-anchor="middle" class="mono-sm">valLen байт</text>

  <rect x="38" y="268" width="440" height="145" rx="6" class="box"/>
  <text x="258" y="298" text-anchor="middle" class="mono-bold">ОТВЕТ TCBP (RESPONSE): 5 БАЙТ + VAL</text>
  <rect x="62" y="318" width="110" height="70" class="box-accent"/><text x="117" y="348" text-anchor="middle" class="mono-blue">status</text><text x="117" y="370" text-anchor="middle" class="mono-sm">1 Б (OK/Miss)</text>
  <rect x="180" y="318" width="135" height="70" class="box"/><text x="247" y="348" text-anchor="middle" class="mono-bold">valLen</text><text x="247" y="370" text-anchor="middle" class="mono-sm">4 Б uint32</text>
  <rect x="323" y="318" width="135" height="70" class="box-dark"/><text x="390" y="348" text-anchor="middle" class="mono-bold">Value</text><text x="390" y="370" text-anchor="middle" class="mono-sm">0..valLen Б</text>

  <rect x="504" y="268" width="500" height="145" rx="6" class="box-warm"/>
  <text x="754" y="298" text-anchor="middle" class="mono-orange">КОНТРАКТ БЕЗОПАСНОСТИ UNSAFE.STRING</text>
  <text x="526" y="328" class="mono-sm">k := unsafe.String(unsafe.SliceData(keyBytes), len(keyBytes))</text>
  <text x="526" y="354" class="label">1. Валиден только для поиска sh.data[k] под мьютексом.</text>
  <text x="526" y="376" class="label">2. При сохранении в мапу (OpSet) всегда копируется string(keyBytes),</text>
  <text x="526" y="396" class="label">   иначе следующий кадр перезатрёт scratch и ключ в мапе!</text>
'''
    },

    # --- МОДУЛЬ 5 ---
    {
        "dir": M5, "filename": "cpu-ooo-pipeline-rob.svg",
        "title": "СУПЕРСКАЛЯРНЫЙ КОНВЕЙЕР CPU И OUT-OF-ORDER (OOO)",
        "subtitle": "Register Renaming, буфер переупорядочивания (ROB) и цена ошибки предсказателя ветвлений (Misprediction)",
        "caption": "Внутреннее устройство современного ядра x86-64/ARM64: фронтенд Fetch/Decode, окно ROB и исполнительные порты ALU/Load/Store",
        "alt": "Схема суперскалярного ядра CPU с Register Renaming, окном Reorder Buffer и сбросом при ошибке ветвления",
        "body": '''
  <rect x="38" y="102" width="215" height="205" rx="6" class="box"/>
  <text x="145" y="132" text-anchor="middle" class="mono-bold">1. In-Order Frontend</text>
  <rect x="58" y="152" width="175" height="44" class="box-dark"/><text x="145" y="179" text-anchor="middle" class="mono-sm">Fetch + L1i Cache</text>
  <rect x="58" y="206" width="175" height="44" class="box-accent"/><text x="145" y="233" text-anchor="middle" class="mono-blue">Branch Predictor (BPU)</text>
  <rect x="58" y="260" width="175" height="36" class="box-dark"/><text x="145" y="283" text-anchor="middle" class="mono-sm">Decode → μOps</text>
  <line x1="253" y1="205" x2="291" y2="205" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="295" y="102" width="380" height="205" rx="6" class="box-accent"/>
  <text x="485" y="132" text-anchor="middle" class="mono-blue">2. Out-of-Order Execution Engine</text>
  <rect x="315" y="150" width="165" height="136" class="box"/>
  <text x="397" y="178" text-anchor="middle" class="mono-bold">Register Renaming</text>
  <text x="397" y="202" text-anchor="middle" class="label">Убирает ложные WAW/WAR</text>
  <text x="397" y="226" text-anchor="middle" class="mono-bold">ROB (256–600 μOps)</text>
  <text x="397" y="250" text-anchor="middle" class="label">Окно параллелизма</text>
  <rect x="494" y="150" width="162" height="136" class="box-dark"/>
  <text x="575" y="178" text-anchor="middle" class="mono-bold">Исполн. порты</text>
  <text x="575" y="204" text-anchor="middle" class="mono-sm">ALU / SIMD / MUL</text>
  <text x="575" y="228" text-anchor="middle" class="mono-sm">Load / Store (AGU)</text>
  <text x="575" y="252" text-anchor="middle" class="mono-sm">Branch Unit</text>
  <line x1="675" y1="205" x2="713" y2="205" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="717" y="102" width="287" height="205" rx="6" class="box-warm"/>
  <text x="860" y="132" text-anchor="middle" class="mono-orange">3. Retire и Misprediction</text>
  <rect x="737" y="152" width="247" height="60" class="box"/>
  <text x="860" y="178" text-anchor="middle" class="mono-bold">In-Order Commit (Retire)</text>
  <text x="860" y="198" text-anchor="middle" class="label">Фиксирует результат по программе</text>
  <rect x="737" y="224" width="247" height="66" class="box"/>
  <text x="860" y="250" text-anchor="middle" class="mono-orange">Промах предсказания: 15–20 тактов</text>
  <text x="860" y="272" text-anchor="middle" class="label">Сброс всех спекулятивных μOps</text>

  <rect x="38" y="325" width="966" height="93" rx="6" class="box-dark"/>
  <text x="521" y="355" text-anchor="middle" class="mono-bold">ВЫВОД ДЛЯ GO-КОДА</text>
  <text x="521" y="384" text-anchor="middle" class="sub">Непредсказуемый if по случайным данным (50/50) бьёт больнее умножения: branchless маски и две независимые суммы загружают порты ALU на 100%.</text>
'''
    },
    {
        "dir": M5, "filename": "cache-line-mesi-false-sharing.svg",
        "title": "ПРОТОКОЛ MESI И FALSE SHARING НА 64-БАЙТНОЙ КЭШ-ЛИНИИ",
        "subtitle": "Реальный замер TurboCache step05 (i9-12900K): 6.41 нс/оп в одной линии → 0.31 нс/оп после выравнивания",
        "caption": "Механизм ложного разделения (False Sharing) в L1d кэше и устранение RFO-инвалидаций через 64-байтный padding в CounterPadded",
        "alt": "Схема протокола когерентности кэшей MESI при False Sharing и изолированных счётчиках CounterPadded",
        "body": '''
  <rect x="38" y="102" width="465" height="225" rx="6" class="box-warm"/>
  <text x="270" y="130" text-anchor="middle" class="mono-orange">FALSE SHARING (COUNTERUNPADDED: ~6.41 НС/ОП)</text>
  <rect x="64" y="150" width="180" height="60" class="box"/><text x="154" y="176" text-anchor="middle" class="mono-bold">Core 0 (L1d)</text><text x="154" y="198" text-anchor="middle" class="mono-sm">пишет counters[0]</text>
  <rect x="296" y="150" width="180" height="60" class="box"/><text x="386" y="176" text-anchor="middle" class="mono-bold">Core 1 (L1d)</text><text x="386" y="198" text-anchor="middle" class="mono-sm">пишет counters[1]</text>
  <rect x="64" y="232" width="412" height="72" class="box"/>
  <text x="270" y="258" text-anchor="middle" class="mono-orange">Общая кэш-линия 64 Б: [c0 (8B)][c1 (8B)]...[c7 (8B)]</text>
  <text x="270" y="282" text-anchor="middle" class="label">Постоянный RFO (Read For Ownership) и состояние Invalid</text>

  <rect x="536" y="102" width="468" height="225" rx="6" class="box-accent"/>
  <text x="770" y="130" text-anchor="middle" class="mono-blue">ИЗОЛЯЦИЯ (COUNTERPADDED: ~0.31 НС/ОП · 20.6x)</text>
  <rect x="562" y="150" width="190" height="60" class="box"/><text x="657" y="176" text-anchor="middle" class="mono-bold">Core 0 (L1d · M)</text><text x="657" y="198" text-anchor="middle" class="mono-sm">Линия A [c0 + 56B pad]</text>
  <rect x="788" y="150" width="190" height="60" class="box"/><text x="883" y="176" text-anchor="middle" class="mono-bold">Core 1 (L1d · M)</text><text x="883" y="198" text-anchor="middle" class="mono-sm">Линия B [c1 + 56B pad]</text>
  <rect x="562" y="232" width="416" height="72" class="box-dark"/>
  <text x="770" y="258" text-anchor="middle" class="mono-blue">Каждая кэш-линия остаётся в состоянии Modified (M)</text>
  <text x="770" y="282" text-anchor="middle" class="label">0 межъядерного трафика шины когерентности на горячем пути</text>

  <rect x="38" y="344" width="966" height="74" rx="6" class="box"/>
  <text x="521" y="385" text-anchor="middle" class="sub">В TurboCache step05 оба счётчика hits/misses и блокировка шарда изолированы в PaddedShard (64 Б padding), исключая взаимное выбивание ядер.</text>
'''
    },
    {
        "dir": M5, "filename": "struct-padding-fieldalignment.svg",
        "title": "ВЫРАВНИВАНИЕ ПОЛЕЙ СТРУКТУРЫ И FIELDALIGNMENT",
        "subtitle": "Как порядок полей в Go-структуре сжимает память на 33% и уплотняет слайсы в кэш-линиях",
        "caption": "Сравнение раскладки полей в структуре Go с лишним padding (24 байта) и после перестановки по убыванию выравнивания (16 байт)",
        "alt": "Диаграмма раскладки полей структуры в памяти: 24 байта с дырами padding против 16 байт после оптимизации",
        "body": '''
  <rect x="38" y="105" width="966" height="125" rx="6" class="box-warm"/>
  <text x="521" y="134" text-anchor="middle" class="mono-orange">ПЛОХОЙ ПОРЯДОК: { FlagA bool; Timestamp int64; FlagB bool } = 24 БАЙТА (9 БАЙТ ПОТЕРЯНЫ)</text>
  <rect x="64" y="154" width="60" height="54" class="box"/><text x="94" y="186" text-anchor="middle" class="mono-sm">FlagA 1B</text>
  <rect x="124" y="154" width="220" height="54" class="box-dark"/><text x="234" y="186" text-anchor="middle" class="mono-orange">pad 7B</text>
  <rect x="344" y="154" width="260" height="54" class="box-accent"/><text x="474" y="186" text-anchor="middle" class="mono-blue">Timestamp int64 (8B)</text>
  <rect x="604" y="154" width="60" height="54" class="box"/><text x="634" y="186" text-anchor="middle" class="mono-sm">FlagB 1B</text>
  <rect x="664" y="154" width="220" height="54" class="box-dark"/><text x="774" y="186" text-anchor="middle" class="mono-orange">tail pad 7B</text>

  <rect x="38" y="250" width="966" height="125" rx="6" class="box-accent"/>
  <text x="521" y="279" text-anchor="middle" class="mono-blue">ОПТИМАЛЬНО (FIELDALIGNMENT): { Timestamp int64; FlagA bool; FlagB bool } = 16 БАЙТ (-33% ПАМЯТИ)</text>
  <rect x="64" y="298" width="260" height="54" class="box"/><text x="194" y="330" text-anchor="middle" class="mono-blue">Timestamp int64 (8B)</text>
  <rect x="324" y="298" width="60" height="54" class="box"/><text x="354" y="330" text-anchor="middle" class="mono-sm">FlagA</text>
  <rect x="384" y="298" width="60" height="54" class="box"/><text x="414" y="330" text-anchor="middle" class="mono-sm">FlagB</text>
  <rect x="444" y="298" width="180" height="54" class="box-dark"/><text x="534" y="330" text-anchor="middle" class="mono-sm">tail pad 6B</text>
  <text x="790" y="330" text-anchor="middle" class="mono-bold">4 структуры в 64-Б кэш-линии вместо 2</text>

  <rect x="38" y="390" width="966" height="36" rx="4" class="box-dark"/>
  <text x="521" y="413" text-anchor="middle" class="mono-sm">Инструмент проверки: go run golang.org/x/tools/go/analysis/passes/fieldalignment/cmd/fieldalignment ./...</text>
'''
    },
    {
        "dir": M5, "filename": "mmu-4level-pagetable-tlb.svg",
        "title": "АППАРАТНАЯ ТРАНСЛЯЦИЯ АДРЕСОВ: MMU, 4-УРОВНЕВЫЙ PAGE WALK И TLB",
        "subtitle": "Почему промах TLB превращает одно обращение к памяти в 4 дополнительных чтения таблицы страниц (или 1 при Huge Pages)",
        "caption": "Трансляция виртуального адреса в физический через быстрый кэш TLB и медленный 4-уровневый обход таблиц страниц (PML4 → PDPT → PD → PT)",
        "alt": "Схема работы MMU: попадание в TLB за 1 такт против четырёхступенчатого обхода таблиц страниц при промахе",
        "body": '''
  <rect x="38" y="102" width="210" height="190" rx="6" class="box"/>
  <text x="143" y="132" text-anchor="middle" class="mono-bold">Виртуальный адрес</text>
  <text x="143" y="160" text-anchor="middle" class="mono-sm">48 бит (4 уровня × 9 бит</text>
  <text x="143" y="182" text-anchor="middle" class="mono-sm">+ 12 бит offset = 4 КБ)</text>
  <rect x="58" y="205" width="170" height="66" class="box-accent"/>
  <text x="143" y="232" text-anchor="middle" class="mono-blue">TLB Cache (MMU)</text>
  <text x="143" y="254" text-anchor="middle" class="label">Hit: ~0–1 нс (в L1d)</text>

  <line x1="248" y1="238" x2="296" y2="238" class="line-orange" marker-end="url(#arrowOrange)"/>
  <text x="272" y="226" text-anchor="middle" class="mono-orange">Miss</text>

  <rect x="300" y="102" width="704" height="190" rx="6" class="box-warm"/>
  <text x="652" y="132" text-anchor="middle" class="mono-orange">АППАРАТНЫЙ PAGE TABLE WALK ПРИ ПРОМАХЕ TLB (ДО 4 ЧТЕНИЙ ПАМЯТИ)</text>
  <rect x="322" y="156" width="120" height="64" class="box"/><text x="382" y="184" text-anchor="middle" class="mono-bold">CR3 → PML4</text><text x="382" y="204" text-anchor="middle" class="mono-sm">[47:39]</text>
  <line x1="442" y1="188" x2="464" y2="188" class="line" marker-end="url(#arrow)"/>
  <rect x="468" y="156" width="120" height="64" class="box"/><text x="528" y="184" text-anchor="middle" class="mono-bold">PDPT</text><text x="528" y="204" text-anchor="middle" class="mono-sm">[38:30]</text>
  <line x1="588" y1="188" x2="610" y2="188" class="line" marker-end="url(#arrow)"/>
  <rect x="614" y="156" width="120" height="64" class="box"/><text x="674" y="184" text-anchor="middle" class="mono-bold">PD (2 МБ!)</text><text x="674" y="204" text-anchor="middle" class="mono-sm">[29:21]</text>
  <line x1="734" y1="188" x2="756" y2="188" class="line" marker-end="url(#arrow)"/>
  <rect x="760" y="156" width="110" height="64" class="box"/><text x="815" y="184" text-anchor="middle" class="mono-bold">PT (4 КБ)</text><text x="815" y="204" text-anchor="middle" class="mono-sm">[20:12]</text>
  <line x1="870" y1="188" x2="892" y2="188" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="896" y="156" width="90" height="64" class="box-accent"/><text x="941" y="184" text-anchor="middle" class="mono-blue">RAM</text><text x="941" y="204" text-anchor="middle" class="mono-sm">+offset</text>
  <text x="652" y="264" text-anchor="middle" class="label">Huge Pages (2 МБ) покрывают в 512 раз больше памяти одной записью TLB (исключая уровень PT)</text>

  <rect x="38" y="310" width="966" height="108" rx="6" class="box-dark"/>
  <text x="521" y="340" text-anchor="middle" class="mono-bold">ЛОКАЛЬНОСТЬ ДЛЯ TLB + ЛОВУШКА THP</text>
  <text x="521" y="368" text-anchor="middle" class="sub">Плотные массивы []Entry держатся в нескольких 4-КБ страницах. При THP (Transparent Huge Pages) Go выставляет MADV_NOHUGEPAGE или</text>
  <text x="521" y="392" text-anchor="middle" class="sub">испытывает задержки при defrag ядра (madvise MADV_DONTNEED работает по 4-КБ страницам).</text>
'''
    },
    # --- МОДУЛЬ 6 ---
    {
        "dir": M6, "filename": "linux-syscall-vdso-vs-int.svg",
        "title": "SYSCALL VS VDSO: ПЕРЕХОД В KERNEL SPACE ПРОТИВ USER SPACE",
        "subtitle": "Почему чтение времени через time.Now() и clock_gettime не вызывает системного переключения контекста",
        "caption": "Сравнение стоимости классического системного вызова через SYSCALL/SYSRET и быстрого чтения времени через отображаемую ядром страницу vDSO",
        "alt": "Схема выполнения системного вызова в Ring 0 и обхода переключения контекста через vDSO в User Space",
        "body": '''
  <rect x="38" y="102" width="465" height="215" rx="6" class="box-warm"/>
  <text x="270" y="132" text-anchor="middle" class="mono-orange">ОБЫЧНЫЙ SYSCALL (RING 3 → RING 0 → RING 3)</text>
  <rect x="62" y="152" width="417" height="58" class="box"/>
  <text x="270" y="176" text-anchor="middle" class="mono-bold">1. Сохранение регистров, инструкция SYSCALL</text>
  <text x="270" y="196" text-anchor="middle" class="label">Сброс конвейера + PTI/Spectre митигации (50–300 нс)</text>
  <rect x="62" y="226" width="417" height="72" class="box-dark"/>
  <text x="270" y="252" text-anchor="middle" class="mono-bold">2. Ядро Linux + entersyscall() в Go</text>
  <text x="270" y="274" text-anchor="middle" class="label">При долгом вызове sysmon открепляет P (handoffp)</text>

  <rect x="536" y="102" width="468" height="215" rx="6" class="box-accent"/>
  <text x="770" y="132" text-anchor="middle" class="mono-blue">VDSO (VIRTUAL DYNAMIC SHARED OBJECT: ~15–25 НС)</text>
  <rect x="560" y="152" width="420" height="58" class="box"/>
  <text x="770" y="176" text-anchor="middle" class="mono-bold">1. Read-only страница ядра в памяти процесса</text>
  <text x="770" y="196" text-anchor="middle" class="label">Ядро периодически обновляет базу времени + TSC</text>
  <rect x="560" y="226" width="420" height="72" class="box"/>
  <text x="770" y="252" text-anchor="middle" class="mono-blue">2. runtime.nanotime1() → walltime() в Ring 3</text>
  <text x="770" y="274" text-anchor="middle" class="label">0 переключений контекста · используется в time.Now()</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box-dark"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">ВЛИЯНИЕ КОНТЕЙНЕРОВ И SECCOMP</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Фильтры seccomp-bpf добавляют проверку аргументов к каждому настоящему syscall, а vDSO остаётся чисто локальным чтением в User Space.</text>
'''
    },
    {
        "dir": M6, "filename": "epoll-rbtree-netpoller.svg",
        "title": "EPOLL В ЯДРЕ LINUX И NETPOLLER В РАНТАЙМЕ GO",
        "subtitle": "Красно-чёрное дерево дескрипторов, список готовых событий rdllist и пробуждение горутины через goready",
        "caption": "Связка структур ядра (epoll RB-tree + rdllist в edge-triggered режиме) с парковкой и пробуждением горутин в Go netpoller",
        "alt": "Схема работы epoll_ctl и epoll_wait с RB-деревом ядра и пробуждением горутин через netpollready",
        "body": '''
  <rect x="38" y="102" width="320" height="220" rx="6" class="box-accent"/>
  <text x="198" y="130" text-anchor="middle" class="mono-blue">1. Горутина G1 (net.Conn.Read)</text>
  <rect x="60" y="152" width="276" height="58" class="box"/>
  <text x="198" y="176" text-anchor="middle" class="mono-bold">read() вернул EAGAIN</text>
  <text x="198" y="196" text-anchor="middle" class="label">Сокет неблокирующий (O_NONBLOCK)</text>
  <rect x="60" y="226" width="276" height="76" class="box-warm"/>
  <text x="198" y="254" text-anchor="middle" class="mono-orange">gopark(waitReasonIOWait)</text>
  <text x="198" y="276" text-anchor="middle" class="label">Поток M свободен для другой G!</text>
  <line x1="358" y1="210" x2="392" y2="210" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="396" y="102" width="320" height="220" rx="6" class="box"/>
  <text x="556" y="130" text-anchor="middle" class="mono-bold">2. Ядро Linux (eventpoll)</text>
  <rect x="418" y="152" width="276" height="66" class="box-dark"/>
  <text x="556" y="178" text-anchor="middle" class="mono-bold">RB-Tree всех сокетов (O(log N))</text>
  <text x="556" y="198" text-anchor="middle" class="label">EPOLLET (Edge-Triggered) + EPOLLRDHUP</text>
  <rect x="418" y="232" width="276" height="70" class="box-accent"/>
  <text x="556" y="258" text-anchor="middle" class="mono-blue">rdllist (готовые дескрипторы)</text>
  <text x="556" y="278" text-anchor="middle" class="label">IRQ от NIC переносит fd в список за O(1)</text>
  <line x1="716" y1="210" x2="750" y2="210" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="754" y="102" width="250" height="220" rx="6" class="box-dark"/>
  <text x="879" y="130" text-anchor="middle" class="mono-bold">3. Go netpoll()</text>
  <text x="879" y="164" text-anchor="middle" class="mono-sm">epoll_wait(epfd, ...)</text>
  <text x="879" y="190" text-anchor="middle" class="mono-sm">pollDesc.rg / wg → G1</text>
  <text x="879" y="218" text-anchor="middle" class="mono-blue">netpollready → goready(G1)</text>
  <text x="879" y="246" text-anchor="middle" class="label">G1 возвращается в runnext</text>
  <text x="879" y="268" text-anchor="middle" class="label">или локальную LRQ</text>

  <rect x="38" y="338" width="966" height="80" rx="6" class="box"/>
  <text x="521" y="366" text-anchor="middle" class="mono-bold">НЕ ПОПАДАЕТ В BLOCK PROFILE!</text>
  <text x="521" y="392" text-anchor="middle" class="sub">netpollblock не вызывает blockevent() — сетевые ожидания видны в Execution Tracer v2 (runtime/trace), а не в /debug/pprof/block.</text>
'''
    },
    {
        "dir": M6, "filename": "zero-copy-sendfile-splice-limits.svg",
        "title": "ЧЕСТНЫЙ ZERO-COPY: SENDFILE / SPLICE И МИФ HTTP-ПРОКСИ",
        "subtitle": "Когда данные идут минуя User Space, и почему io.Copy(w, resp.Body) копирует через буфер в Go",
        "caption": "Сравнение настоящего Zero-Copy (sendfile из файла в сокет, splice между сокетами) и деградации в userspace при обёртках *http.body / *bufio.Reader",
        "alt": "Схема работы sendfile и splice в ядре Linux и ограничений spliceFrom в пакете net Go",
        "body": '''
  <rect x="38" y="102" width="465" height="215" rx="6" class="box-accent"/>
  <text x="270" y="132" text-anchor="middle" class="mono-blue">ЧЕСТНЫЙ ZERO-COPY (0 КОПИРОВАНИЙ В USER SPACE)</text>
  <rect x="62" y="152" width="417" height="68" class="box"/>
  <text x="270" y="178" text-anchor="middle" class="mono-bold">sendfile: *os.File → *net.TCPConn</text>
  <text x="270" y="200" text-anchor="middle" class="label">Page Cache ядра → DMA на NIC (io.Copy(tcpConn, file))</text>
  <rect x="62" y="232" width="417" height="68" class="box"/>
  <text x="270" y="258" text-anchor="middle" class="mono-bold">splice: *net.TCPConn ↔ *net.TCPConn / UnixConn</text>
  <text x="270" y="280" text-anchor="middle" class="label">Через внутренний pipe ядра (только прямые сокеты!)</text>

  <rect x="536" y="102" width="468" height="215" rx="6" class="box-warm"/>
  <text x="770" y="132" text-anchor="middle" class="mono-orange">КОГДА SPLICE НЕ СРАБОТАЕТ (SRC/NET/SPLICE_LINUX.GO)</text>
  <rect x="560" y="152" width="420" height="72" class="box"/>
  <text x="770" y="178" text-anchor="middle" class="mono-orange">io.Copy(w, resp.Body) в HTTP-прокси</text>
  <text x="770" y="200" text-anchor="middle" class="label">resp.Body = *http.body поверх *bufio.Reader → default: false!</text>
  <rect x="560" y="236" width="420" height="64" class="box-dark"/>
  <text x="770" y="262" text-anchor="middle" class="mono-bold">Chunked / TLS / gzip → io.CopyBuffer</text>
  <text x="770" y="282" text-anchor="middle" class="label">Обычное копирование через 32-КБ буфер в User Space</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box-dark"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">РЕАЛЬНАЯ ПРОИЗВОДИТЕЛЬНОСТЬ</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Для TLS-трафика нужен kTLS либо передача через явные буферы sync.Pool, а splice проверяйте через strace по наличию sys_splice.</text>
'''
    },
    {
        "dir": M6, "filename": "linux-cgroups-v2-gomaxprocs.svg",
        "title": "CGROUPS V2 И CONTAINER-AWARE GOMAXPROCS (GO 1.25–1.27)",
        "subtitle": "Автоматическое чтение cpu.max и избежание CPU throttling в Kubernetes без внешних библиотек",
        "caption": "Взаимодействие cgroups v2 (cpu.max, memory.max) с рантаймом Go 1.27: обновление GOMAXPROCS и мягкий предел памяти GOMEMLIMIT",
        "alt": "Схема чтения лимитов cgroups v2 cpu.max и memory.max рантаймом Go 1.25-1.27 для настройки GOMAXPROCS",
        "body": '''
  <rect x="38" y="102" width="325" height="215" rx="6" class="box-warm"/>
  <text x="200" y="132" text-anchor="middle" class="mono-orange">ПОД / КОНТЕЙНЕР (CGROUPS V2)</text>
  <rect x="60" y="152" width="280" height="68" class="box"/>
  <text x="200" y="178" text-anchor="middle" class="mono-bold">/sys/fs/cgroup/cpu.max</text>
  <text x="200" y="200" text-anchor="middle" class="mono-sm">200000 100000 → квота 2.0 vCPU</text>
  <rect x="60" y="232" width="280" height="68" class="box"/>
  <text x="200" y="258" text-anchor="middle" class="mono-bold">/sys/fs/cgroup/memory.max</text>
  <text x="200" y="280" text-anchor="middle" class="mono-sm">Лимит памяти → OOM Killer</text>

  <line x1="363" y1="186" x2="405" y2="186" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="363" y1="266" x2="405" y2="266" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="410" y="102" width="594" height="215" rx="6" class="box-accent"/>
  <text x="707" y="132" text-anchor="middle" class="mono-blue">АДАПТАЦИЯ В РАНТАЙМЕ GO 1.25–1.27 (SRC/RUNTIME/CGROUP_LINUX.GO)</text>
  <rect x="434" y="152" width="546" height="68" class="box"/>
  <text x="707" y="178" text-anchor="middle" class="mono-bold">min(NumCPU, affinity, ceil(quota)) → GOMAXPROCS = 2</text>
  <text x="707" y="200" text-anchor="middle" class="label">sysmon периодически пересчитывает при смене квоты (SetDefaultGOMAXPROCS)</text>
  <rect x="434" y="232" width="546" height="68" class="box-dark"/>
  <text x="707" y="258" text-anchor="middle" class="mono-bold">GOMEMLIMIT = ~80–90% от memory.max (runtime/debug)</text>
  <text x="707" y="280" text-anchor="middle" class="label">Pacer ускоряет GC до подхода к OOM; MADV_DONTNEED сразу снижает RSS</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">ЧТО ДАЁТ CONTAINER-AWARE GOMAXPROCS</text>
  <text x="521" y="390" text-anchor="middle" class="sub">На хосте с 64 ядрами и квотой 2 vCPU Go больше не создаёт 64 потока P, устраняя лишний GC-оверхед и throttling CFS/EEVDF.</text>
'''
    },

    # --- МОДУЛЬ 7 ---
    {
        "dir": M7, "filename": "linux-netstack-nic-napi-skbuff.svg",
        "title": "ПУТЬ СЕТЕВОГО ПАКЕТА В ЯДРЕ LINUX (RX PATH)",
        "subtitle": "От сетевой карты (NIC) и DMA Ring Buffer через NAPI, sk_buff и RSS к сокету Go",
        "caption": "Трасса входящего сетевого пакета в Linux: DMA-кольцо карты, NAPI polling в NET_RX_SOFTIRQ, структура sk_buff и очередь сокета",
        "alt": "Схема прохождения входящего пакета от сетевой карты через DMA, NAPI, sk_buff и RSS в сокет приложения",
        "body": '''
  <rect x="38" y="108" width="165" height="190" rx="6" class="box-dark"/>
  <text x="120" y="140" text-anchor="middle" class="mono-bold">1. NIC + DMA</text>
  <text x="120" y="172" text-anchor="middle" class="mono-sm">RX Ring Buffer</text>
  <text x="120" y="196" text-anchor="middle" class="label">Прямая запись</text>
  <text x="120" y="216" text-anchor="middle" class="label">в RAM без CPU</text>
  <text x="120" y="252" text-anchor="middle" class="mono-orange">RSS хеш → IRQ</text>
  <line x1="203" y1="203" x2="235" y2="203" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="239" y="108" width="185" height="190" rx="6" class="box-warm"/>
  <text x="331" y="140" text-anchor="middle" class="mono-orange">2. XDP / NAPI</text>
  <text x="331" y="172" text-anchor="middle" class="mono-sm">Драйвер XDP hook</text>
  <text x="331" y="196" text-anchor="middle" class="label">DROP / TX / PASS</text>
  <text x="331" y="232" text-anchor="middle" class="mono-bold">NET_RX_SOFTIRQ</text>
  <text x="331" y="254" text-anchor="middle" class="label">Пакетный poll budget</text>
  <line x1="424" y1="203" x2="456" y2="203" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="460" y="108" width="235" height="190" rx="6" class="box-accent"/>
  <text x="577" y="140" text-anchor="middle" class="mono-blue">3. sk_buff + IP/TCP</text>
  <text x="577" y="172" text-anchor="middle" class="mono-sm">head / data / tail / end</text>
  <text x="577" y="196" text-anchor="middle" class="label">L2 → nftables → IP → TCP</text>
  <text x="577" y="226" text-anchor="middle" class="mono-sm">Сдвиг указателя data</text>
  <text x="577" y="248" text-anchor="middle" class="label">(без копирования payload)</text>
  <line x1="695" y1="203" x2="727" y2="203" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="731" y="108" width="273" height="190" rx="6" class="box"/>
  <text x="867" y="140" text-anchor="middle" class="mono-bold">4. struct sock → Go</text>
  <text x="867" y="172" text-anchor="middle" class="mono-sm">sk_receive_queue</text>
  <text x="867" y="196" text-anchor="middle" class="label">sk_data_ready() будит epoll</text>
  <text x="867" y="228" text-anchor="middle" class="mono-blue">netpoll → goready(G)</text>
  <text x="867" y="252" text-anchor="middle" class="label">read() копирует в user buf</text>

  <rect x="38" y="320" width="966" height="98" rx="6" class="box-dark"/>
  <text x="521" y="350" text-anchor="middle" class="mono-bold">ГДЕ ТЕРЯЮТСЯ ПАКЕТЫ ПОД НАГРУЗКОЙ</text>
  <text x="521" y="378" text-anchor="middle" class="sub">Переполнение RX Ring (ethtool -S), перекос одного ядра без RSS, лимит net.core.netdev_max_backlog и переполнение rmem сокета.</text>
'''
    },
    {
        "dir": M7, "filename": "tcp-syn-accept-queues.svg",
        "title": "ОЧЕРЕДИ TCP-РУКОПОЖАТИЯ: SYN QUEUE И ACCEPT QUEUE",
        "subtitle": "Почему всплеск подключений вызывает тихие сбросы при маленьком net.core.somaxconn",
        "caption": "Две очереди ядра Linux при установке TCP-соединения: SYN Queue (SYN_RECV) и Accept Queue (ESTABLISHED до вызова Accept() в Go)",
        "alt": "Схема SYN Queue и Accept Queue при TCP 3-way handshake и роль параметров somaxconn и tcp_max_syn_backlog",
        "body": '''
  <rect x="38" y="105" width="210" height="195" rx="6" class="box"/>
  <text x="143" y="135" text-anchor="middle" class="mono-bold">Клиент</text>
  <text x="143" y="175" text-anchor="middle" class="mono-blue">1. SYN →</text>
  <text x="143" y="215" text-anchor="middle" class="mono-sm">← 2. SYN + ACK</text>
  <text x="143" y="255" text-anchor="middle" class="mono-orange">3. ACK →</text>
  <line x1="248" y1="202" x2="286" y2="202" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="290" y="105" width="320" height="195" rx="6" class="box-accent"/>
  <text x="450" y="135" text-anchor="middle" class="mono-blue">SYN Queue (полуоткрытые)</text>
  <text x="450" y="168" text-anchor="middle" class="mono-sm">Состояние: SYN_RECV</text>
  <text x="450" y="196" text-anchor="middle" class="label">Размер: tcp_max_syn_backlog</text>
  <rect x="315" y="218" width="270" height="62" class="box-warm"/>
  <text x="450" y="244" text-anchor="middle" class="mono-orange">При SYN-флуде: tcp_syncookies=1</text>
  <text x="450" y="264" text-anchor="middle" class="label">Кодирует параметры в ISN без памяти</text>
  <line x1="610" y1="202" x2="648" y2="202" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="652" y="105" width="352" height="195" rx="6" class="box-warm"/>
  <text x="828" y="135" text-anchor="middle" class="mono-orange">Accept Queue (готовые сокеты)</text>
  <text x="828" y="168" text-anchor="middle" class="mono-sm">Состояние: ESTABLISHED</text>
  <text x="828" y="196" text-anchor="middle" class="label">Размер: min(backlog, somaxconn)</text>
  <rect x="676" y="218" width="304" height="62" class="box"/>
  <text x="828" y="244" text-anchor="middle" class="mono-bold">listener.Accept() в Go</text>
  <text x="828" y="264" text-anchor="middle" class="label">При переполнении ACK игнорируется (ListenOverflows)</text>

  <rect x="38" y="320" width="966" height="98" rx="6" class="box-dark"/>
  <text x="521" y="350" text-anchor="middle" class="mono-bold">ДИАГНОСТИКА В LINUX: SS -LNT И NSTAT</text>
  <text x="521" y="378" text-anchor="middle" class="sub">В ss -lnt колонка Recv-Q показывает текущую заполненность Accept Queue, а Send-Q — предел somaxconn (по умолчанию 4096 в свежих ядрах).</text>
'''
    },
    {
        "dir": M7, "filename": "tcp-cubic-vs-bbr-vs-quic.svg",
        "title": "CONGESTION CONTROL: CUBIC VS BBR И УХОД ОТ HOL В QUIC",
        "subtitle": "Почему потери пакетов обрушивают окно в Cubic, а BBR измеряет узкое место и минимальный RTT",
        "caption": "Сравнение реакции на потери в TCP Cubic и модели BBR (BtlBw × RTprop), а также независимая доставка потоков в QUIC / HTTP/3",
        "alt": "Графики окна перегрузки TCP Cubic и BBR и схема устранения Head-of-Line Blocking в QUIC",
        "body": '''
  <rect x="38" y="102" width="465" height="215" rx="6" class="box"/>
  <text x="270" y="130" text-anchor="middle" class="mono-bold">TCP CUBIC (LOSS-BASED) ПРОТИВ BBR</text>
  <rect x="62" y="150" width="417" height="68" class="box-warm"/>
  <text x="270" y="176" text-anchor="middle" class="mono-orange">Cubic: потеря пакета = затор → cwnd × 0.7</text>
  <text x="270" y="198" text-anchor="middle" class="label">Раздувает буферы маршрутизаторов (Bufferbloat)</text>
  <rect x="62" y="232" width="417" height="68" class="box-accent"/>
  <text x="270" y="258" text-anchor="middle" class="mono-blue">BBR: pacing по BtlBw (полоса) и min RTT</text>
  <text x="270" y="280" text-anchor="middle" class="label">Держит очередь у минимума BDP, устойчив к 1–2% потерь</text>

  <rect x="536" y="102" width="468" height="215" rx="6" class="box-accent"/>
  <text x="770" y="130" text-anchor="middle" class="mono-blue">HTTP/2 (TCP HOL) ПРОТИВ HTTP/3 (QUIC / UDP)</text>
  <rect x="560" y="150" width="420" height="68" class="box-warm"/>
  <text x="770" y="176" text-anchor="middle" class="mono-orange">HTTP/2: 1 потерянный TCP-пакет тормозит ВСЕ потоки</text>
  <text x="770" y="198" text-anchor="middle" class="label">Ядро не отдаёт байты до ретрансмита (Head-of-Line)</text>
  <rect x="560" y="232" width="420" height="68" class="box"/>
  <text x="770" y="258" text-anchor="middle" class="mono-blue">QUIC: потоки изолированы + 1-RTT TLS 1.3</text>
  <text x="770" y="280" text-anchor="middle" class="label">Потеря в Stream 1 не блокирует Stream 2 и Stream 3</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box-dark"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">ЛОКАЛЬНАЯ АНОМАЛИЯ В TCP: NAGLE + DELAYED ACK</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Склейка мелких записей Наглом + ожидание Delayed ACK дают паузы по 40 мс; Go по умолчанию ставит TCP_NODELAY = 1.</text>
'''
    },
    {
        "dir": M7, "filename": "tcbp-pipelining-batch-flush.svg",
        "title": "PIPELINING В TURBOCACHE STEP 07: ПАКЕТНОЕ ЧТЕНИЕ И FLUSH",
        "subtitle": "Замена 16 последовательных round-trip и Flush на конвейер из буфера bufio.Reader",
        "caption": "Принцип работы ServePipelined в TurboCache step07: обработка всех доступных в буфере кадров перед единым сетевым Flush",
        "alt": "Сравнение одиночных запросов-ответов и конвейерного батча из 16 операций TCBP с проверкой br.Buffered()",
        "body": '''
  <rect x="38" y="102" width="430" height="215" rx="6" class="box-warm"/>
  <text x="253" y="130" text-anchor="middle" class="mono-orange">БЕЗ PIPELINING (1 OP = 1 RTT + 2 SYSCALL)</text>
  <text x="64" y="166" class="mono-sm">Client: write(req1) → ждёт RTT → read(resp1)</text>
  <text x="64" y="192" class="mono-sm">Client: write(req2) → ждёт RTT → read(resp2)</text>
  <text x="64" y="218" class="mono-sm">...</text>
  <text x="64" y="244" class="mono-sm">Client: write(req16) → ждёт RTT → read(resp16)</text>
  <text x="253" y="286" text-anchor="middle" class="mono-orange">Итого step01/single: ~5 350–7 430 нс/оп</text>

  <line x1="468" y1="210" x2="512" y2="210" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="516" y="102" width="488" height="215" rx="6" class="box-accent"/>
  <text x="760" y="130" text-anchor="middle" class="mono-blue">PIPELINING STEP 07 (BR.BUFFERED() == 0 → 1 FLUSH)</text>
  <rect x="540" y="152" width="440" height="62" class="box"/>
  <text x="760" y="178" text-anchor="middle" class="mono-bold">Client QueueGet × 16 → 1 writev/Flush</text>
  <text x="760" y="198" text-anchor="middle" class="label">16 кадров уходят одним TCP-сегментом</text>
  <rect x="540" y="228" width="440" height="70" class="box-dark"/>
  <text x="760" y="254" text-anchor="middle" class="mono-blue">Server читает из 32-КБ bufio.Reader подряд</text>
  <text x="760" y="276" text-anchor="middle" class="label">Flush только когда br.Buffered() == 0 → ~421 нс/оп!</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">ЗАЩИТА BACKPRESSURE И SLOWLORIS</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Ограничители FlushEvery, MaxFrameSize и SetReadDeadline/SetWriteDeadline не дают мелкому клиенту повесить горутину или память.</text>
'''
    },

    # --- МОДУЛЬ 8 ---
    {
        "dir": M8, "filename": "tail-latency-percentiles-p99.svg",
        "title": "ПОЧЕМУ СРЕДНЕЕ ВРЁТ: ПЕРЦЕНТИЛИ P50 / P99 / P99.9",
        "subtitle": "Закон Амдала, закон Литтла (L = λ × W) и усиление хвостовых задержек при веерных вызовах",
        "caption": "Распределение задержек сервиса: маскировка хвоста P99/P99.9 средним арифметическим и связь с пропускной способностью",
        "alt": "График правостороннего распределения задержек с отметками mean, P50, P95, P99 и P99.9",
        "body": '''
  <rect x="38" y="102" width="600" height="225" rx="6" class="box"/>
  <text x="338" y="130" text-anchor="middle" class="mono-bold">РАСПРЕДЕЛЕНИЕ ЗАДЕРЖЕК (ДЛИННЫЙ ПРАВЫЙ ХВОСТ)</text>
  <line x1="78" y1="286" x2="600" y2="286" class="line"/>
  <line x1="78" y1="150" x2="78" y2="286" class="line"/>
  <rect x="108" y="165" width="44" height="121" class="box-accent"/>
  <rect x="160" y="185" width="44" height="101" class="box-accent"/>
  <rect x="212" y="220" width="44" height="66" class="box-dark"/>
  <rect x="264" y="250" width="44" height="36" class="box-dark"/>
  <rect x="316" y="264" width="44" height="22" class="box-dark"/>
  <rect x="368" y="272" width="44" height="14" class="box-warm"/>
  <rect x="420" y="276" width="44" height="10" class="box-warm"/>
  <rect x="472" y="279" width="44" height="7" class="box-warm"/>
  <rect x="524" y="281" width="44" height="5" class="box-warm"/>

  <line x1="155" y1="145" x2="155" y2="296" class="line-blue"/>
  <text x="155" y="312" text-anchor="middle" class="mono-blue">P50: 1.2 мс</text>
  <line x1="255" y1="145" x2="255" y2="296" class="line-dash"/>
  <text x="255" y="312" text-anchor="middle" class="mono-sm">Avg: 4.5 мс</text>
  <line x1="415" y1="145" x2="415" y2="296" class="line-orange"/>
  <text x="415" y="312" text-anchor="middle" class="mono-orange">P99: 48 мс</text>
  <line x1="540" y1="145" x2="540" y2="296" class="line-orange"/>
  <text x="540" y="312" text-anchor="middle" class="mono-orange">P99.9: 190 мс</text>

  <rect x="660" y="102" width="344" height="225" rx="6" class="box-accent"/>
  <text x="832" y="130" text-anchor="middle" class="mono-blue">ТРИ ЗАКОНА ИНЖЕНЕРА</text>
  <text x="682" y="164" class="mono-bold">1. Амдал: S = 1 / ((1-p) + p/N)</text>
  <text x="682" y="186" class="label">10% под Mutex ограничивают 10x</text>
  <text x="682" y="218" class="mono-bold">2. Литтл: L = λ × W</text>
  <text x="682" y="240" class="label">Рост W надувает очередь L</text>
  <text x="682" y="272" class="mono-orange">3. Coordinated Omission</text>
  <text x="682" y="294" class="label">Closed-loop скрывает спайки пауз</text>

  <rect x="38" y="344" width="966" height="74" rx="6" class="box-dark"/>
  <text x="521" y="385" text-anchor="middle" class="sub">Для замера хвостовых задержек под постоянным RPS используйте open-loop генераторы (фиксированный интервал отправки запросов).</text>
'''
    },
    {
        "dir": M8, "filename": "pprof-cpu-flamegraph-turbocache.svg",
        "title": "РЕАЛЬНЫЙ CPU FLAMEGRAPH: TURBOCACHE STEP01 VS FINAL (GO 1.27.1)",
        "subtitle": "Снятие профиля через go test -cpuprofile (SIGPROF 100 Гц): исчезновение json, base64, Scanner и mallocgc",
        "caption": "Сопоставление реальных сэмплов CPU-профиля step01 (JSON + Mutex + mallocgcSmallNoScanSC*) и final (TCBP + memHashAES + mapaccess2_faststr)",
        "alt": "Сравнительный Flamegraph CPU-профиля TurboCache step01 и final по реальным замерам Go 1.27.1",
        "body": '''
  <rect x="38" y="102" width="465" height="225" rx="6" class="box-warm"/>
  <text x="270" y="130" text-anchor="middle" class="mono-orange">STEP 01 CPU (1.78s SAMPLES, 7430 NS/OP)</text>
  <rect x="60" y="270" width="420" height="36" class="box-dark"/>
  <text x="270" y="293" text-anchor="middle" class="mono-sm">BenchmarkTCPStep01_Loopback (100%)</text>
  <rect x="60" y="230" width="240" height="36" class="box"/>
  <text x="180" y="253" text-anchor="middle" class="mono-sm">Syscall6 + netpoll (71%)</text>
  <rect x="304" y="230" width="176" height="36" class="box-warm"/>
  <text x="392" y="253" text-anchor="middle" class="mono-orange">handleConn (41.6% cum)</text>
  <rect x="304" y="190" width="90" height="36" class="box"/>
  <text x="349" y="213" text-anchor="middle" class="mono-sm">Scanner (10.7%)</text>
  <rect x="398" y="190" width="82" height="36" class="box"/>
  <text x="439" y="213" text-anchor="middle" class="mono-sm">jsontext</text>
  <rect x="304" y="150" width="176" height="36" class="box-warm"/>
  <text x="392" y="173" text-anchor="middle" class="mono-sm">base64 + mallocgcSmallSC3/6</text>

  <rect x="536" y="102" width="468" height="225" rx="6" class="box-accent"/>
  <text x="770" y="130" text-anchor="middle" class="mono-blue">FINAL CPU (PIPELINED 16 OPS, ~421 NS/OP)</text>
  <rect x="560" y="270" width="420" height="36" class="box-dark"/>
  <text x="770" y="293" text-anchor="middle" class="mono-sm">BenchmarkTCPFinal_Pipelined (16× пропускная способность)</text>
  <rect x="560" y="230" width="260" height="36" class="box"/>
  <text x="690" y="253" text-anchor="middle" class="mono-sm">Syscall6 + netpoll (batch I/O)</text>
  <rect x="824" y="230" width="156" height="36" class="box-accent"/>
  <text x="902" y="253" text-anchor="middle" class="mono-blue">FlushAndReadBatch</text>
  <rect x="824" y="190" width="156" height="36" class="box"/>
  <text x="902" y="213" text-anchor="middle" class="mono-sm">fnv1a + memHashAES</text>
  <rect x="824" y="150" width="156" height="36" class="box-accent"/>
  <text x="902" y="173" text-anchor="middle" class="mono-blue">mapaccess2_faststr (0 GC)</text>

  <rect x="38" y="344" width="966" height="74" rx="6" class="box"/>
  <text x="521" y="385" text-anchor="middle" class="sub">Ширина столбца в Flamegraph = доля времени CPU (включая детей cum). В final полностью исчезли json, base64, Scanner и mallocgc.</text>
'''
    },
    {
        "dir": M8, "filename": "pgo-inlining-devirt-loop.svg",
        "title": "ИНЛАЙНИНГ (AST/IR BUDGET = 80) И PROFILE-GUIDED OPTIMIZATION",
        "subtitle": "Замкнутый цикл PGO: продакшен-профиль pprof повышает бюджет горячих вызовов и снимает интерфейсную косвенность",
        "caption": "Цикл PGO в Go: снятие CPU-профиля с продакшена в default.pgo, увеличение бюджета инлайнинга и спекулятивная девиртуализация",
        "alt": "Схема работы PGO в компиляторе Go с циклом обратной связи через default.pgo",
        "body": '''
  <rect x="38" y="105" width="220" height="190" rx="6" class="box"/>
  <text x="148" y="135" text-anchor="middle" class="mono-bold">1. Прод-сборка</text>
  <text x="148" y="168" text-anchor="middle" class="mono-sm">Сбор CPU pprof</text>
  <text x="148" y="194" text-anchor="middle" class="label">60 секунд под реальным</text>
  <text x="148" y="216" text-anchor="middle" class="label">трафиком (/debug/pprof)</text>
  <rect x="58" y="236" width="180" height="42" class="box-accent"/><text x="148" y="262" text-anchor="middle" class="mono-blue">default.pgo</text>
  <line x1="258" y1="200" x2="300" y2="200" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="304" y="105" width="380" height="190" rx="6" class="box-accent"/>
  <text x="494" y="135" text-anchor="middle" class="mono-blue">2. Компилятор на фазе IR (до SSA!)</text>
  <rect x="326" y="156" width="336" height="58" class="box"/>
  <text x="494" y="180" text-anchor="middle" class="mono-bold">CanInline + hairyVisitor (AST/IR)</text>
  <text x="494" y="200" text-anchor="middle" class="label">Обычный budget = 80 → PGO hot = до 2000</text>
  <rect x="326" y="224" width="336" height="54" class="box-warm"/>
  <text x="494" y="248" text-anchor="middle" class="mono-orange">Спекулятивная девиртуализация</text>
  <text x="494" y="268" text-anchor="middle" class="label">if impl == *FastStore { inline } else { iface }</text>
  <line x1="684" y1="200" x2="726" y2="200" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="730" y="105" width="274" height="190" rx="6" class="box-dark"/>
  <text x="867" y="135" text-anchor="middle" class="mono-bold">3. Результат (-pgo=auto)</text>
  <text x="867" y="172" text-anchor="middle" class="mono-blue">+2% … +7% скорости CPU</text>
  <text x="867" y="200" text-anchor="middle" class="label">Лучше BCE и Escape Analysis</text>
  <text x="867" y="224" text-anchor="middle" class="label">без правки исходного кода</text>
  <text x="867" y="258" text-anchor="middle" class="mono-sm">Сверка через benchstat</text>

  <rect x="38" y="315" width="966" height="103" rx="6" class="box"/>
  <text x="521" y="348" text-anchor="middle" class="mono-bold">ТОЧНАЯ МЕХАНИКА БЮДЖЕТА</text>
  <text x="521" y="378" text-anchor="middle" class="sub">Инлайнинг в cmd/compile/internal/inline оценивает сложность синтаксических узлов *ir.Func (AST/IR) ДО построения графа SSA.</text>
'''
    },
    {
        "dir": M8, "filename": "bench-dce-and-bloop-anatomy.svg",
        "title": "АНАТОМИЯ TESTING.B: FOR B.LOOP() И ЗАЩИТА ОТ DCE",
        "subtitle": "Почему for b.Loop() заменяет b.N + ResetTimer и как компилятор выкидывает mёртвый код при sink вне цикла",
        "caption": "Сравнение устаревшего цикла b.N (и ошибки выноса результата за цикл) с каноническим циклом for b.Loop() в Go 1.24–1.27",
        "alt": "Схема работы for b.Loop() и ловушки Dead Code Elimination при сохранении результата вне тела цикла",
        "body": '''
  <rect x="38" y="102" width="465" height="215" rx="6" class="box-warm"/>
  <text x="270" y="130" text-anchor="middle" class="mono-orange">ОШИБКИ КЛАССИЧЕСКИХ БЕНЧМАРКОВ</text>
  <rect x="60" y="150" width="420" height="68" class="box"/>
  <text x="270" y="176" text-anchor="middle" class="mono-orange">1. StopTimer/StartTimer внутри for i &lt; b.N</text>
  <text x="270" y="198" text-anchor="middle" class="label">+60–100 нс на таймеры, НО аллокации всё равно считаются!</text>
  <rect x="60" y="232" width="420" height="68" class="box"/>
  <text x="270" y="258" text-anchor="middle" class="mono-orange">2. Присвоение sink = r ПОСЛЕ цикла (DSE)</text>
  <text x="270" y="280" text-anchor="middle" class="label">SSA видит перезапись r и считает лишь последнюю итерацию</text>

  <rect x="536" y="102" width="468" height="215" rx="6" class="box-accent"/>
  <text x="770" y="130" text-anchor="middle" class="mono-blue">КАНОН GO 1.24–1.27: FOR B.LOOP()</text>
  <rect x="560" y="150" width="420" height="68" class="box"/>
  <text x="770" y="176" text-anchor="middle" class="mono-blue">Автоматический ResetTimer + StopTimer</text>
  <text x="770" y="198" text-anchor="middle" class="label">Функция вызывается ровно 1 раз; setup до цикла не учитывается</text>
  <rect x="560" y="232" width="420" height="68" class="box-dark"/>
  <text x="770" y="258" text-anchor="middle" class="mono-bold">Аргументы и результат удерживаются от DCE</text>
  <text x="770" y="280" text-anchor="middle" class="label">Для старого b.N: sink внутри цикла + runtime.KeepAlive (Go 1.7+)</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">ПРАВДА О B.RESETTIMER()</text>
  <text x="521" y="390" text-anchor="middle" class="sub">b.ResetTimer() честно обнуляет таймер и счётчики аллокаций (b.N — лишь предел цикла, а не накопленное состояние). В b.Loop() не нужен.</text>
'''
    },

    # --- МОДУЛЬ 9 ---
    {
        "dir": M9, "filename": "pprof-allocs-step01-vs-final.svg",
        "title": "ПРОФИЛЬ ALLOC_SPACE: TURBOCACHE STEP01 VS FINAL",
        "subtitle": "Реальные замеры memprofile на go1.27.1: 212.29 МБ выделений за 2 секунды против 0 Б/оп в final",
        "caption": "Разбор реального профиля аллокаций TurboCache step01 (bytes.Clone, reflect.unsafe_New, slices.Grow, Server.Get) против 0 аллокаций в final",
        "alt": "Сравнительная диаграмма аллокаций памяти TurboCache step01 (212.29 МБ за 2 с) и final (0 Б/оп)",
        "body": '''
  <rect x="38" y="102" width="560" height="225" rx="6" class="box-warm"/>
  <text x="318" y="130" text-anchor="middle" class="mono-orange">STEP 01 ALLOC_SPACE (212.29 МБ ЗА 2.0 С = 716 Б/ОП)</text>
  <rect x="62" y="152" width="380" height="32" class="box"/><text x="74" y="173" class="mono-sm">bytes.Clone / Scanner / Client.Do (44+40 MB, 39.6%)</text>
  <rect x="62" y="192" width="240" height="32" class="box"/><text x="74" y="213" class="mono-sm">reflect.unsafe_New (23.5 MB, 11.1%)</text>
  <rect x="62" y="232" width="210" height="32" class="box"/><text x="74" y="253" class="mono-sm">slices.Grow + writeResp (39.0 MB)</text>
  <rect x="62" y="272" width="190" height="32" class="box"/><text x="74" y="293" class="mono-sm">Server.Get copy + json.v2 (23.5 MB)</text>

  <rect x="622" y="102" width="382" height="225" rx="6" class="box-accent"/>
  <text x="813" y="130" text-anchor="middle" class="mono-blue">FINAL (TCBP + POOL + GETAPPEND)</text>
  <rect x="646" y="156" width="334" height="72" class="box"/>
  <text x="813" y="184" text-anchor="middle" class="mono-blue">0 Б/оп · 0 allocs/оп</text>
  <text x="813" y="206" text-anchor="middle" class="label">Буферы переиспользуются на стеке и в пулах</text>
  <rect x="646" y="240" width="334" height="64" class="box-dark"/>
  <text x="813" y="266" text-anchor="middle" class="mono-bold">?seconds=30 vs ?gc=1 (pprof.go)</text>
  <text x="813" y="288" text-anchor="middle" class="label">Дельта ?seconds не вызывает runtime.GC()</text>

  <rect x="38" y="344" width="966" height="74" rx="6" class="box"/>
  <text x="521" y="385" text-anchor="middle" class="sub">Для поиска утечек сравнивайте два снимка inuse_space через -diff_base, а для давления на GC — смотрите поток alloc_space / alloc_objects.</text>
'''
    },
    {
        "dir": M9, "filename": "goroutineleak-reachability-graph.svg",
        "title": "ПРОФИЛИРОВЩИК GOROUTINELEAK В GO 1.26–1.27",
        "subtitle": "Автоматическое обнаружение навечно зависших горутин по графу достижимости GC",
        "caption": "Механика работы runtime/pprof.Lookup(\"goroutineleak\"): проверка достижимости каналов и мьютексов из активных горутин и корней GC",
        "alt": "Граф достижимости сборщика мусора для выявления утекших горутин в профилировщике goroutineleak",
        "body": '''
  <rect x="38" y="105" width="230" height="190" rx="6" class="box-accent"/>
  <text x="153" y="135" text-anchor="middle" class="mono-blue">Активные корни GC</text>
  <text x="153" y="168" text-anchor="middle" class="mono-sm">Работающие G</text>
  <text x="153" y="192" text-anchor="middle" class="mono-sm">Глобальные (.data/.bss)</text>
  <text x="153" y="216" text-anchor="middle" class="mono-sm">Netpoller / Сигналы</text>
  <text x="153" y="254" text-anchor="middle" class="label">Достижим ли канал</text>
  <text x="153" y="274" text-anchor="middle" class="label">снаружи?</text>

  <line x1="268" y1="168" x2="340" y2="168" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="344" y="105" width="300" height="90" rx="6" class="box"/>
  <text x="494" y="135" text-anchor="middle" class="mono-blue">Канал chA (ДОСТИЖИМ)</text>
  <text x="494" y="160" text-anchor="middle" class="label">Кто-то живой держит ссылку → может разбудить</text>
  <text x="494" y="180" text-anchor="middle" class="mono-sm">G1: штатное ожидание</text>

  <rect x="344" y="210" width="300" height="90" rx="6" class="box-warm"/>
  <text x="494" y="240" text-anchor="middle" class="mono-orange">Канал chB (НЕДОСТИЖИМ)</text>
  <text x="494" y="264" text-anchor="middle" class="label">Нет ни одной живой ссылки на chB</text>
  <text x="494" y="284" text-anchor="middle" class="mono-orange">G2: состояние _Gleaked (УТЕЧКА)</text>

  <rect x="670" y="105" width="334" height="195" rx="6" class="box-dark"/>
  <text x="837" y="135" text-anchor="middle" class="mono-bold">API И ПРАКТИКА</text>
  <text x="837" y="168" text-anchor="middle" class="mono-sm">pprof.Lookup("goroutineleak")</text>
  <text x="837" y="196" text-anchor="middle" class="label">Вызов запускает специальный цикл</text>
  <text x="837" y="216" text-anchor="middle" class="label">разметки findGoroutineLeaks().</text>
  <text x="837" y="248" text-anchor="middle" class="mono-blue">Эндпоинт: /debug/pprof/goroutineleak</text>
  <text x="837" y="274" text-anchor="middle" class="label">В отличие от Count() в обычном goroutine</text>

  <rect x="38" y="320" width="966" height="98" rx="6" class="box"/>
  <text x="521" y="350" text-anchor="middle" class="mono-bold">ПОЧЕМУ РАНЬШЕ ЭТО БЫЛО НЕВОЗМОЖНО</text>
  <text x="521" y="378" text-anchor="middle" class="sub">Сборщик мусора не собирает заблокированные горутины, а обычный дамп смешивал спящих воркеров пула с навсегда забытыми G2.</text>
'''
    },
    {
        "dir": M9, "filename": "block-mutex-trace-coverage.svg",
        "title": "ГРАНИЦЫ ВИДИМОСТИ: BLOCK VS MUTEX VS EXECUTION TRACER V2",
        "subtitle": "Почему /debug/pprof/block НЕ регистрирует сетевой I/O и системные вызовы ядра",
        "caption": "Матрица покрытия инструментов диагностики Go: blockprofile (chan/select/sema), mutexprofile (contention) и Execution Tracer v2 (всё, включая сеть и syscall)",
        "alt": "Матрица сравнения событий, фиксируемых block profile, mutex profile и Execution Tracer v2",
        "body": '''
  <rect x="38" y="102" width="966" height="220" rx="6" class="box"/>
  <text x="205" y="132" text-anchor="middle" class="mono-bold">ИСТОЧНИК ЗАДЕРЖКИ</text>
  <text x="455" y="132" text-anchor="middle" class="mono-blue">block profile</text>
  <text x="665" y="132" text-anchor="middle" class="mono-bold">mutex profile</text>
  <text x="875" y="132" text-anchor="middle" class="mono-orange">Tracer v2 (trace)</text>
  <line x1="38" y1="145" x2="1004" y2="145" class="line"/>

  <text x="55" y="176" class="mono-sm">1. chan / select (chan.go, select.go)</text>
  <text x="455" y="176" text-anchor="middle" class="mono-blue">ДА (blockevent)</text>
  <text x="665" y="176" text-anchor="middle" class="label">НЕТ</text>
  <text x="875" y="176" text-anchor="middle" class="mono-blue">ДА</text>

  <text x="55" y="212" class="mono-sm">2. Mutex / RWMutex / WaitGroup (sema.go)</text>
  <text x="455" y="212" text-anchor="middle" class="mono-blue">ДА (ждущий)</text>
  <text x="665" y="212" text-anchor="middle" class="mono-blue">ДА (держатель Unlock)</text>
  <text x="875" y="212" text-anchor="middle" class="mono-blue">ДА</text>

  <text x="55" y="248" class="mono-orange">3. Сеть / Сокеты (netpoller)</text>
  <text x="455" y="248" text-anchor="middle" class="mono-orange">НЕТ (нет blockevent!)</text>
  <text x="665" y="248" text-anchor="middle" class="label">НЕТ</text>
  <text x="875" y="248" text-anchor="middle" class="mono-blue">ДА (traceBlockNet)</text>

  <text x="55" y="284" class="mono-orange">4. Системные вызовы (disk / cgo) и STW</text>
  <text x="455" y="284" text-anchor="middle" class="mono-orange">НЕТ</text>
  <text x="665" y="284" text-anchor="middle" class="label">НЕТ</text>
  <text x="875" y="284" text-anchor="middle" class="mono-blue">ДА (Syscall + Proc + GC)</text>

  <rect x="38" y="340" width="966" height="78" rx="6" class="box-dark"/>
  <text x="521" y="370" text-anchor="middle" class="mono-bold">EXECUTION TRACER V2 (GO 1.22+)</text>
  <text x="521" y="396" text-anchor="middle" class="sub">Поколенческие буферы снизили накладные расходы трассировки до &lt;1–2% CPU и позволили сделать FlightRecorder постоянно активным.</text>
'''
    },
    {
        "dir": M9, "filename": "flight-recorder-ring-buffer.svg",
        "title": "RUNTIME/TRACE.FLIGHTRECORDER (GO 1.25–1.27)",
        "subtitle": "Чёрный ящик в памяти: запись последних секунд трассы и мгновенный сброс при спайке latency",
        "caption": "Схема работы FlightRecorder в TurboCache step08: непрерывная перезапись кольцевых поколений трассы и дамп WriteTo при превышении SlowThreshold",
        "alt": "Схема кольцевого буфера runtime/trace.FlightRecorder с триггером сброса при превышении порога latency",
        "body": '''
  <rect x="38" y="102" width="560" height="215" rx="6" class="box-accent"/>
  <text x="318" y="132" text-anchor="middle" class="mono-blue">КОЛЬЦЕВОЙ БУФЕР В RAM (MINAGE = 2s, MAXBYTES = 512 KiB)</text>
  <rect x="64" y="160" width="120" height="70" class="box-dark"/><text x="124" y="192" text-anchor="middle" class="mono-sm">Gen T-3</text><text x="124" y="214" text-anchor="middle" class="label">вытесняется</text>
  <rect x="194" y="160" width="120" height="70" class="box"/><text x="254" y="192" text-anchor="middle" class="mono-bold">Gen T-2</text><text x="254" y="214" text-anchor="middle" class="label">в окне</text>
  <rect x="324" y="160" width="120" height="70" class="box"/><text x="384" y="192" text-anchor="middle" class="mono-bold">Gen T-1</text><text x="384" y="214" text-anchor="middle" class="label">в окне</text>
  <rect x="454" y="160" width="120" height="70" class="box-warm"/><text x="514" y="192" text-anchor="middle" class="mono-orange">Gen T (Now)</text><text x="514" y="214" text-anchor="middle" class="mono-sm">Спайк 25 мс!</text>
  <text x="318" y="274" text-anchor="middle" class="sub">Оверхед &lt;1–2% CPU, 0 записей на диск в штатном режиме</text>

  <line x1="598" y1="205" x2="646" y2="205" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="650" y="102" width="354" height="215" rx="6" class="box-warm"/>
  <text x="827" y="132" text-anchor="middle" class="mono-orange">ТРИГГЕР В TURBOCACHE STEP 08</text>
  <text x="827" y="168" text-anchor="middle" class="mono-sm">if d &gt;= SlowThreshold &amp;&amp;</text>
  <text x="827" y="190" text-anchor="middle" class="mono-sm">   captured.CompareAndSwap(false, true)</text>
  <rect x="676" y="212" width="302" height="44" class="box"/>
  <text x="827" y="239" text-anchor="middle" class="mono-blue">fr.WriteTo(&amp;traceBuf)</text>
  <text x="827" y="284" text-anchor="middle" class="label">Далее: go tool trace incident.out</text>

  <rect x="38" y="335" width="966" height="83" rx="6" class="box-dark"/>
  <text x="521" y="363" text-anchor="middle" class="mono-bold">ПОЧЕМУ ЭТО РЕШАЕТ ГЛАВНУЮ БОЛЬ ПРОДАКШЕНА</text>
  <text x="521" y="390" text-anchor="middle" class="sub">Редкий спайк P99.9 невозможно поймать ручным запуском trace Start() постфактум — FlightRecorder уже хранит его последние секунды.</text>
'''
    },

    # --- МОДУЛЬ 10 ---
    {
        "dir": M10, "filename": "delve-dwarf5-core-workflow.svg",
        "title": "DELVE, DWARF 5 И ПОСМЕРТНЫЙ АНАЛИЗ CORE DUMPS",
        "subtitle": "Как сохранить маленький продакшен-бинарник и при этом иметь полные типы в dlv core",
        "caption": "Пайплайн раздельных debug-символов DWARF 5 (Go 1.25–1.27) и посмертного анализа Core Dump через GOTRACEBACK=crash и dlv core",
        "alt": "Схема разделения бинарника с -s -w и отдельного файла .debug для расследования Core Dump в Delve",
        "body": '''
  <rect x="38" y="105" width="230" height="190" rx="6" class="box-accent"/>
  <text x="153" y="135" text-anchor="middle" class="mono-blue">1. Сборка CI (Go 1.27)</text>
  <text x="153" y="168" text-anchor="middle" class="mono-sm">go build (без -s -w)</text>
  <text x="153" y="194" text-anchor="middle" class="label">DWARF 5 включён по умолчанию</text>
  <text x="153" y="220" text-anchor="middle" class="mono-sm">objcopy --only-keep-debug</text>
  <text x="153" y="246" text-anchor="middle" class="mono-blue">→ app.debug (в артефакты)</text>
  <line x1="268" y1="200" x2="306" y2="200" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="310" y="105" width="320" height="190" rx="6" class="box"/>
  <text x="470" y="135" text-anchor="middle" class="mono-bold">2. Продакшен-образ + Падение</text>
  <rect x="330" y="156" width="280" height="58" class="box-dark"/>
  <text x="470" y="180" text-anchor="middle" class="mono-bold">app (strip + .gopclntab)</text>
  <text x="470" y="200" text-anchor="middle" class="label">Паники печатают строки даже с -s -w</text>
  <rect x="330" y="224" width="280" height="54" class="box-warm"/>
  <text x="470" y="248" text-anchor="middle" class="mono-orange">GOTRACEBACK=crash + ulimit -c</text>
  <text x="470" y="268" text-anchor="middle" class="label">Ядро сбрасывает core.&lt;pid&gt; (RAM + reg)</text>
  <line x1="630" y1="200" x2="668" y2="200" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="672" y="105" width="332" height="190" rx="6" class="box-warm"/>
  <text x="838" y="135" text-anchor="middle" class="mono-orange">3. Посмертный разбор (dlv core)</text>
  <text x="838" y="168" text-anchor="middle" class="mono-sm">dlv core app.full core.1234</text>
  <text x="838" y="198" text-anchor="middle" class="label">goroutines · gr &lt;id&gt; · bt</text>
  <text x="838" y="222" text-anchor="middle" class="label">locals · args · regs · disassemble</text>
  <text x="838" y="256" text-anchor="middle" class="mono-blue">Повтор по Build ID без репродукции</text>

  <rect x="38" y="315" width="966" height="103" rx="6" class="box-dark"/>
  <text x="521" y="348" text-anchor="middle" class="mono-bold">ЖИВАЯ ОТЛАДКА БЕЗ REBUILD</text>
  <text x="521" y="378" text-anchor="middle" class="sub">При отладке в staging собирайте с -gcflags="all=-N -l", чтобы отключение оптимизаций и инлайнинга не прятало локальные переменные.</text>
'''
    },
    {
        "dir": M10, "filename": "latency-rca-decision-tree.svg",
        "title": "ДЕРЕВО РАССЛЕДОВАНИЯ ДЕГРАДАЦИИ LATENCY (RCA)",
        "subtitle": "Систематическое разделение причин: On-CPU, GC Pauses/Assists, Lock Contention или Kernel/Network",
        "caption": "Пошаговый алгоритм диагностики роста задержек P99 в Go-сервисе с помощью pprof CPU/Mutex, runtime/metrics, FlightRecorder и perf",
        "alt": "Дерево решений для диагностики корневой причины деградации latency в продакшене",
        "body": '''
  <rect x="360" y="95" width="320" height="52" rx="6" class="box-warm"/>
  <text x="520" y="126" text-anchor="middle" class="mono-orange">Выросла P99 Latency сервиса</text>

  <line x1="520" y1="147" x2="150" y2="188" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="520" y1="147" x2="395" y2="188" class="line-orange" marker-end="url(#arrowOrange)"/>
  <line x1="520" y1="147" x2="645" y2="188" class="line" marker-end="url(#arrow)"/>
  <line x1="520" y1="147" x2="890" y2="188" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="38" y="192" width="224" height="145" rx="6" class="box-accent"/>
  <text x="150" y="220" text-anchor="middle" class="mono-blue">1. Насыщен CPU?</text>
  <text x="150" y="246" text-anchor="middle" class="mono-sm">pprof CPU Flamegraph</text>
  <text x="150" y="270" text-anchor="middle" class="label">Парсинг / JSON / хеши</text>
  <text x="150" y="294" text-anchor="middle" class="label">Или GC Assists (gctrace)</text>
  <text x="150" y="318" text-anchor="middle" class="mono-sm">cgroups throttling (nr_throttled)</text>

  <rect x="282" y="192" width="226" height="145" rx="6" class="box-warm"/>
  <text x="395" y="220" text-anchor="middle" class="mono-orange">2. Аллокации и GC?</text>
  <text x="395" y="246" text-anchor="middle" class="mono-sm">pprof alloc_space</text>
  <text x="395" y="270" text-anchor="middle" class="label">Mutator Assists тормозят</text>
  <text x="395" y="294" text-anchor="middle" class="label">горутины до STW</text>
  <text x="395" y="318" text-anchor="middle" class="mono-sm">runtime/metrics + GOMEMLIMIT</text>

  <rect x="528" y="192" width="230" height="145" rx="6" class="box"/>
  <text x="643" y="220" text-anchor="middle" class="mono-bold">3. Ожидание замков?</text>
  <text x="643" y="246" text-anchor="middle" class="mono-sm">pprof mutex + block</text>
  <text x="643" y="270" text-anchor="middle" class="label">Конкуренция на Mutex</text>
  <text x="643" y="294" text-anchor="middle" class="label">или переполненном chan</text>
  <text x="643" y="318" text-anchor="middle" class="mono-sm">Шардирование + атомики</text>

  <rect x="778" y="192" width="226" height="145" rx="6" class="box-dark"/>
  <text x="891" y="220" text-anchor="middle" class="mono-bold">4. Сеть / Диск / Ядро?</text>
  <text x="891" y="246" text-anchor="middle" class="mono-sm">FlightRecorder / trace</text>
  <text x="891" y="270" text-anchor="middle" class="label">(block profile это НЕ видит!)</text>
  <text x="891" y="294" text-anchor="middle" class="label">ss, tcpdump, iostat</text>
  <text x="891" y="318" text-anchor="middle" class="mono-sm">Ретрансмиты / fsync / DNS</text>

  <rect x="38" y="355" width="966" height="63" rx="6" class="box"/>
  <text x="521" y="392" text-anchor="middle" class="sub">Правило расследования: сначала разделяйте On-CPU и Off-CPU время в Execution Tracer, затем спускайтесь к узкому инструменту.</text>
'''
    },
    {
        "dir": M10, "filename": "continuous-profiling-pipeline.svg",
        "title": "CONTINUOUS PROFILING В ПРОДАКШЕНЕ (&lt; 1% ОВЕРХЕДА)",
        "subtitle": "Непрерывный сбор CPU/Heap профилей по релизам и расследование постмортемов без воспроизведения бага",
        "caption": "Архитектура непрерывного профилирования продакшен-сервисов на Go: агентный сбор pprof, тегирование версиями Git и diff между релизами",
        "alt": "Схема пайплайна Continuous Profiling от подов с pprof до хранилища профилей и сравнения релизов",
        "body": '''
  <rect x="38" y="110" width="290" height="190" rx="6" class="box-accent"/>
  <text x="183" y="140" text-anchor="middle" class="mono-blue">1. Продакшен-поды Go</text>
  <rect x="60" y="162" width="246" height="58" class="box"/>
  <text x="183" y="186" text-anchor="middle" class="mono-bold">/debug/pprof (10 с раз в 60 с)</text>
  <text x="183" y="206" text-anchor="middle" class="label">CPU (100 Гц) · allocs · goroutine</text>
  <rect x="60" y="230" width="246" height="52" class="box-dark"/>
  <text x="183" y="261" text-anchor="middle" class="mono-sm">Оверхед &lt; 0.5–1% CPU</text>
  <line x1="328" y1="205" x2="376" y2="205" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="380" y="110" width="290" height="190" rx="6" class="box"/>
  <text x="525" y="140" text-anchor="middle" class="mono-bold">2. Хранилище (Pyroscope / Parca)</text>
  <text x="525" y="176" text-anchor="middle" class="mono-sm">Индексация по меткам:</text>
  <text x="525" y="200" text-anchor="middle" class="label">service, pod, git_sha, version</text>
  <text x="525" y="232" text-anchor="middle" class="mono-blue">Склейка с DWARF / символами</text>
  <text x="525" y="256" text-anchor="middle" class="label">Стектрейсы + исходные строки</text>
  <line x1="670" y1="205" x2="718" y2="205" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="722" y="110" width="282" height="190" rx="6" class="box-warm"/>
  <text x="863" y="140" text-anchor="middle" class="mono-orange">3. Diff и Постмортем</text>
  <text x="863" y="176" text-anchor="middle" class="mono-bold">v1.4.2 vs v1.4.3</text>
  <text x="863" y="204" text-anchor="middle" class="label">+35% alloc_space в парсере</text>
  <text x="863" y="232" text-anchor="middle" class="label">Поиск регрессии по PR</text>
  <text x="863" y="260" text-anchor="middle" class="mono-sm">Триггер на откат Canary</text>

  <rect x="38" y="320" width="966" height="98" rx="6" class="box-dark"/>
  <text x="521" y="352" text-anchor="middle" class="mono-bold">СИНЕРГИЯ С FLIGHTRECORDER</text>
  <text x="521" y="382" text-anchor="middle" class="sub">Continuous Profiling даёт макрокартину по часам и релизам, а FlightRecorder сохраняет микроскопический таймлайн конкретной миллисекунды сбоя.</text>
'''
    },
    {
        "dir": M10, "filename": "turbocache-speedup-chart.svg",
        "title": "ИТОГОВЫЙ РАЗГОН TURBOCACHE: STEP 01 → FINAL (GO 1.27.1)",
        "subtitle": "Подтверждённые замеры на Intel Core i9-12900K: ~17.6x по пропускной способности TCP и 0 аллокаций",
        "caption": "Итоговое сравнение метрик производительности TurboCache step01 и final (задержка операции, аллокации памяти, False Sharing)",
        "alt": "Диаграмма сравнения производительности TurboCache step01 и final: 7430 нс/оп против 421 нс/оп и снижение аллокаций до нуля",
        "body": '''
  <rect x="38" y="102" width="465" height="225" rx="6" class="box"/>
  <text x="270" y="130" text-anchor="middle" class="mono-bold">TCP KV ЗАПРОС (НА ОПЕРАЦИЮ, НС/ОП)</text>
  <text x="64" y="168" class="mono-sm">step01 (JSON + 1 Mutex): ~7 430 нс/оп (716 Б/оп)</text>
  <rect x="64" y="178" width="410" height="32" class="box-warm"/>
  <text x="269" y="199" text-anchor="middle" class="mono-orange">1.0x (13 allocs/op)</text>

  <text x="64" y="236" class="mono-sm">final single (TCBP 1 op): ~5 350 нс/оп (0 Б/оп)</text>
  <rect x="64" y="246" width="295" height="28" class="box-dark"/>
  <text x="211" y="265" text-anchor="middle" class="mono-sm">~1.4x (ограничено 1 RTT loopback)</text>

  <text x="64" y="294" class="mono-blue">final pipelined (batch 16): ~421 нс/оп (0 Б/оп)</text>
  <rect x="64" y="302" width="24" height="18" class="box-accent"/>
  <text x="240" y="316" class="mono-blue">~17.6x ускорение · 0 allocs/op!</text>

  <rect x="536" y="102" width="468" height="225" rx="6" class="box-accent"/>
  <text x="770" y="130" text-anchor="middle" class="mono-blue">ВНУТРИПРОЦЕССНЫЕ УЗЛЫ (STEP05 + FINAL)</text>
  <rect x="560" y="152" width="420" height="72" class="box"/>
  <text x="770" y="178" text-anchor="middle" class="mono-bold">Store Parallel (64 шарда + unsafe lookup):</text>
  <text x="770" y="202" text-anchor="middle" class="mono-blue">96.2 нс (64 Б) → 26.1 нс (0 Б) = ~3.7x быстрее</text>
  <rect x="560" y="236" width="420" height="72" class="box"/>
  <text x="770" y="262" text-anchor="middle" class="mono-bold">Counters (False Sharing → 64-Б Padding):</text>
  <text x="770" y="286" text-anchor="middle" class="mono-blue">6.41 нс/оп → 0.31 нс/оп = ~20.6x быстрее</text>

  <rect x="38" y="344" width="966" height="74" rx="6" class="box-dark"/>
  <text x="521" y="385" text-anchor="middle" class="sub">Все 9 пакетов (step01..step08, final) проходят go vet и go test -race -count=1 на go1.27.1 с нулём внешних зависимостей.</text>
'''
    },
]


def main() -> int:
    for item in DIAGRAMS:
        media_dir = os.path.join(ROOT, item["dir"], "media")
        os.makedirs(media_dir, exist_ok=True)
        svg_path = os.path.join(media_dir, item["filename"])
        svg_text = wrap_svg(1040, 440, item["title"], item["subtitle"], item["body"])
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
        block = credits_block(item["filename"], entry, [f"{item['title']}"])
        write_credits(credits_path, item["filename"], block)
        load_credits(credits_path)
        size_kb = os.path.getsize(svg_path) / 1024.0
        print(f"OK {item['dir']}/media/{item['filename']} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

