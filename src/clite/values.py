"""Valores em tempo de execução, incluindo ``undef`` e instâncias de classe."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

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


DefinedValue = IntValue | FloatValue | BoolValue | CharValue
Value = DefinedValue | Undef


class State:
    """Estado sigma: mapa plano nome → valor de todas as variáveis (escopo único, D-06)."""

    def __init__(self, bindings: dict[str, Value]) -> None:
        self._bindings = dict(bindings)

    @classmethod
    def initial(cls, declarations: Iterable[nodes.Declaration]) -> State:
        """Estado inicial: ``undef`` do tipo de cada variável; arrays só no ticket 018."""
        return cls(
            {
                declaration.name: Undef(declaration.type)
                for declaration in declarations
                if isinstance(declaration, nodes.VarDecl)
            }
        )

    def get(self, name: str) -> Value:
        """Valor atual de ``name``; o checker garante que o nome existe."""
        return self._bindings[name]

    def set(self, name: str, value: Value) -> None:
        """Troca o valor de ``name`` (contrato usado pelos comandos do 016)."""
        self._bindings[name] = value

    def snapshot(self) -> dict[str, Value]:
        """Cópia do mapa nome → valor, para inspeção."""
        return dict(self._bindings)


# Tipo de cada valor definido; o estado só guarda valores do tipo declarado.
VALUE_TYPES: dict[type[DefinedValue], nodes.CliteType] = {
    IntValue: "int",
    FloatValue: "float",
    BoolValue: "bool",
    CharValue: "char",
}


def type_of(value: Value) -> nodes.CliteType:
    """Tipo declarado da variável que guarda ``value``: ``Undef(t)`` dá ``t``."""
    if isinstance(value, Undef):
        return value.type
    return VALUE_TYPES[type(value)]
