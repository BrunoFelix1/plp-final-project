"""Representações determinísticas da AST para inspeção e automação (ticket #33)."""

from __future__ import annotations

import json
from dataclasses import fields, is_dataclass
from typing import cast

type AstJson = dict[str, object]
INDENT_STEP = 2


def _json_value(value: object) -> object:
    if is_dataclass(value):
        result: AstJson = {"type": type(value).__name__}
        for field in fields(value):
            key = "value_type" if field.name == "type" else field.name
            result[key] = _json_value(cast(object, getattr(value, field.name)))
        return result
    if isinstance(value, tuple):
        return [_json_value(item) for item in value]
    if isinstance(value, list):
        return [_json_value(item) for item in value]
    return value


def to_dict(node: object) -> AstJson:
    """Converte um nó da AST em um objeto JSON sem perder posições."""
    result = _json_value(node)
    if not isinstance(result, dict):
        raise TypeError("a raiz da AST deve ser um nó")
    return result


def to_json(node: object) -> str:
    """Serializa a AST com chaves estáveis e UTF-8 legível."""
    return json.dumps(to_dict(node), ensure_ascii=False, sort_keys=True)


def _text_lines(value: object, indent: int = 0, field_name: str | None = None) -> list[str]:
    prefix = " " * indent
    label = f"{field_name}: " if field_name is not None else ""
    if is_dataclass(value):
        lines = [f"{prefix}{label}{type(value).__name__}"]
        for field in fields(value):
            child = cast(object, getattr(value, field.name))
            lines.extend(_text_lines(child, indent + INDENT_STEP, field.name))
        return lines
    if isinstance(value, tuple):
        lines = [f"{prefix}{label}"]
        for item in value:
            lines.extend(_text_lines(item, indent + INDENT_STEP))
        return lines
    if isinstance(value, list):
        lines = [f"{prefix}{label}"]
        for item in value:
            lines.extend(_text_lines(item, indent + INDENT_STEP))
        return lines
    return [f"{prefix}{label}{value!r}"]


def to_text(node: object) -> str:
    """Renderiza a AST como árvore indentada, incluindo campos e posições."""
    return "\n".join(_text_lines(node))
