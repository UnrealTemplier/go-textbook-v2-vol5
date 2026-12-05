#!/usr/bin/env python3
"""
Помощник для записи блоков в media/credits.toml при генерации SVG-иллюстраций Тома 5.
"""

import os


def toml_str(value: str) -> str:
    escaped = (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    return f'"{escaped}"'


def credits_block(name: str, entry: dict, comments: list[str]) -> str:
    lines = [f"[{toml_str(name)}]"]
    lines += [f"# {c}" for c in comments]
    for key in ("caption", "alt", "author", "license", "license_url", "source", "modified"):
        if entry.get(key):
            lines.append(f"{key} = {toml_str(entry[key])}")
    if entry.get("invert_dark"):
        lines.append("invert_dark = true")
    return "\n".join(lines) + "\n"


def write_credits(path: str, name: str, block: str) -> None:
    """Дописывает или обновляет таблицу ["name"] в credits.toml."""
    text = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fp:
            text = fp.read()
    header = f"[{toml_str(name)}]"
    lines = text.splitlines(keepends=True)
    start = next((i for i, ln in enumerate(lines) if ln.strip() == header), None)
    if start is not None:
        end = next((i for i in range(start + 1, len(lines)) if lines[i].lstrip().startswith("[")), len(lines))
        lines[start:end] = []
        text = "".join(lines)
    text = text.rstrip("\n")
    text = (text + "\n\n" if text else "") + block
    with open(path, "w", encoding="utf-8", newline="\n") as fp:
        fp.write(text)
