"""Valores em tempo de execução, incluindo ``undef`` e instâncias de classe."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import cast

from clite.ast import nodes


@dataclass(frozen=True)
class IntValue:
    """Inteiro de CLite; sem limite de tamanho (int do Python)."""

    value: int


@dataclass(frozen=True)
class FloatValue:
    """Real de CLite; IEEE 754, exceto divisão por zero (D-20)."""

    value: float


@dataclass(frozen=True)
class BoolValue:
    """Booleano de CLite; ``false < true``."""

    value: bool


@dataclass(frozen=True)
class CharValue:
    """Caractere de CLite: uma string de exatamente um caractere."""

    value: str


@dataclass(frozen=True)
class Undef:
    """Ausência de valor de um tipo: estado inicial de toda variável (docs/01 §8)."""

    type: nodes.CliteType


@dataclass(frozen=True)
class ArrayValue:
    """Array de tamanho fixo: tipo dos elementos e posições imutáveis."""

    element_type: nodes.CliteType
    elements: tuple[Value, ...]

    @property
    def size(self) -> int:
        """Número de posições do array (D-11: tamanho fixo)."""
        return len(self.elements)

    def with_element(self, index: int, value: Value) -> ArrayValue:
        """Novo array com a posição trocada; a faixa é validada pelo avaliador."""
        elements = list(self.elements)
        elements[index] = value
        return ArrayValue(self.element_type, tuple(elements))


@dataclass
class ObjectValue:
    """Instância com identidade: o mapa mutável preserva aliasing (docs/06 §4)."""

    class_name: str
    fields: dict[str, Value] = field(default_factory=dict)


DefinedValue = IntValue | FloatValue | BoolValue | CharValue
Value = DefinedValue | Undef | ArrayValue | ObjectValue


class State:
    """Estado sigma: mapa plano nome → valor de todas as variáveis (escopo único, D-06)."""

    def __init__(self, bindings: dict[str, Value]) -> None:
        self._bindings = dict(bindings)

    @classmethod
    def initial(cls, declarations: Iterable[nodes.Declaration]) -> State:
        """Estado inicial: cada variável vira ``undef`` ou um array de posições ``undef``."""
        return cls({declaration.name: _initial_value(declaration) for declaration in declarations})

    def get(self, name: str) -> Value:
        """Valor atual de ``name``; o checker garante que o nome existe."""
        return self._bindings[name]

    def set(self, name: str, value: Value) -> None:
        """Troca o valor de ``name`` (contrato usado pelos comandos do 016)."""
        self._bindings[name] = value

    def snapshot(self) -> dict[str, Value]:
        """Cópia do mapa nome → valor, para inspeção."""
        return dict(self._bindings)


def _initial_value(declaration: nodes.Declaration) -> Value:
    """Valor inicial de uma declaração: ``undef`` ou array de ``undef`` (FR-001)."""
    if isinstance(declaration, nodes.ArrayDecl):
        return ArrayValue(
            declaration.type,
            tuple(Undef(declaration.type) for _ in range(declaration.size)),
        )
    return Undef(cast(nodes.CliteType, declaration.type))


# Tipo de cada valor definido; o estado só guarda valores do tipo declarado.
VALUE_TYPES: dict[type[DefinedValue], nodes.CliteType] = {
    IntValue: "int",
    FloatValue: "float",
    BoolValue: "bool",
    CharValue: "char",
}


def type_of(value: Value) -> nodes.TypeName:
    """Tipo declarado da variável que guarda ``value``: ``Undef(t)`` dá ``t``."""
    if isinstance(value, ArrayValue):
        return value.element_type
    if isinstance(value, Undef):
        return value.type
    if isinstance(value, ObjectValue):
        return value.class_name
    value_type = type(value)
    return VALUE_TYPES[value_type]
