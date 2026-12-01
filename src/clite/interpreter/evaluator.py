"""Avaliador de expressões (ticket 015; Tucker e Noonan §8.2.3, Apêndice A).

Semântica operacional: o significado de uma expressão ``e`` num estado ``sigma`` é o
valor ``M(e, sigma)``. O ``Evaluator`` é a função ``M`` escrita em Python, um caso
por nó da AST (D-02). Supõe a expressão já checada (#13): não refaz tipos.
"""

from __future__ import annotations

import operator
from collections.abc import Callable
from typing import Any, assert_never

from clite.ast import nodes
from clite.values import (
    BoolValue,
    CharValue,
    DefinedValue,
    FloatValue,
    IntValue,
    State,
    Undef,
)

# Códigos E4xxx desta fatia (docs/06 §4; formato em D-12).
ERROR_CODE_UNDEFINED = "E4001"
ERROR_CODE_DIVISION_BY_ZERO = "E4002"
ERROR_CODE_UNSUPPORTED = "E9000"

# Folhas constantes da AST: viram o valor tipado correspondente.
Literal = nodes.IntLiteral | nodes.FloatLiteral | nodes.BoolLiteral | nodes.CharLiteral
LITERAL_NODES = (nodes.IntLiteral, nodes.FloatLiteral, nodes.BoolLiteral, nodes.CharLiteral)


def _truncated_division(dividend: int, divisor: int) -> int:
    """Quociente truncado em direção a zero (docs/01 §8); o ``//`` arredonda para baixo."""
    quotient = abs(dividend) // abs(divisor)
    return quotient if (dividend < 0) == (divisor < 0) else -quotient


def _truncated_remainder(dividend: int, divisor: int) -> int:
    """Resto com o sinal do dividendo (D-08): ``a - b * (a / b)``."""
    return dividend - divisor * _truncated_division(dividend, divisor)


# Operador → função, por tipo dos operandos (o checker garante tipos iguais).
INT_ARITHMETIC: dict[str, Callable[[int, int], int]] = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": _truncated_division,
    "%": _truncated_remainder,
}
FLOAT_ARITHMETIC: dict[str, Callable[[float, float], float]] = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}
# Relacionais comparam o valor Python: bool tem false < true; char compara pelo código.
RELATIONAL_OPERATORS: dict[str, Callable[[Any, Any], bool]] = {
    "<": operator.lt,
    "<=": operator.le,
    ">": operator.gt,
    ">=": operator.ge,
    "==": operator.eq,
    "!=": operator.ne,
}
# Divisor zero é E4002 em int e em float (D-20: sem inf/nan do IEEE 754).
DIVISION_OPERATORS = frozenset({"/", "%"})
# Curto-circuito (Tucker §7.2.3): valor do esquerdo que já decide o resultado.
SHORT_CIRCUIT_VALUES: dict[str, bool] = {"&&": False, "||": True}


class RuntimeCliteError(Exception):
    """Erro de execução: para no primeiro (D-12), com código, linha e coluna."""

    def __init__(self, line: int, column: int, message: str, code: str) -> None:
        self.code = code
        self.line = line
        self.column = column
        self.message = message
        super().__init__(f"erro {self.code} (linha {line}, coluna {column}): {message}")


class Evaluator:
    """Visitante de expressões: devolve ``M(e, sigma)`` sem alterar estado nem AST."""

    def evaluate(self, expression: nodes.Expression, state: State) -> DefinedValue:
        """Valor da expressão no estado; lança ``RuntimeCliteError`` no primeiro erro."""
        if isinstance(expression, LITERAL_NODES):
            return _literal(expression)
        match expression:
            case nodes.VarRef():
                return self._variable(expression, state)
            case nodes.ArrayRef():
                raise _error(expression, "arrays ainda não são executados (ticket 018)")
            case nodes.Binary():
                return self._binary(expression, state)
            case nodes.Unary():
                return self._unary(expression, state)
            case nodes.Convert():
                return self._convert(expression, state)
            case _:
                assert_never(expression)

    def _variable(self, node: nodes.VarRef, state: State) -> DefinedValue:
        value = state.get(node.name)
        if isinstance(value, Undef):
            message = f"variável '{node.name}' usada sem valor (undef)"
            raise _error(node, message, ERROR_CODE_UNDEFINED)
        return value

    def _binary(self, node: nodes.Binary, state: State) -> DefinedValue:
        if node.op in SHORT_CIRCUIT_VALUES:
            return self._logical(node, state)
        left = self.evaluate(node.left, state)
        right = self.evaluate(node.right, state)
        if node.op in RELATIONAL_OPERATORS:
            return BoolValue(RELATIONAL_OPERATORS[node.op](left.value, right.value))
        return self._arithmetic(node, left, right)

    def _logical(self, node: nodes.Binary, state: State) -> BoolValue:
        """``a && b`` ≡ ``if a then b else false``; ``a || b`` ≡ ``if a then true else b``."""
        left = self.evaluate(node.left, state)
        if left.value == SHORT_CIRCUIT_VALUES[node.op]:
            return BoolValue(SHORT_CIRCUIT_VALUES[node.op])
        return BoolValue(bool(self.evaluate(node.right, state).value))

    def _arithmetic(
        self, node: nodes.Binary, left: DefinedValue, right: DefinedValue
    ) -> DefinedValue:
        if node.op in DIVISION_OPERATORS and right.value == 0:
            raise _error(node, "divisão por zero", ERROR_CODE_DIVISION_BY_ZERO)
        match left, right:
            case IntValue(value=left_int), IntValue(value=right_int):
                return IntValue(INT_ARITHMETIC[node.op](left_int, right_int))
            case FloatValue(value=left_float), FloatValue(value=right_float):
                return FloatValue(FLOAT_ARITHMETIC[node.op](left_float, right_float))
        raise _unchecked(node)

    def _unary(self, node: nodes.Unary, state: State) -> DefinedValue:
        operand = self.evaluate(node.operand, state)
        match node.op, operand:
            case "-", IntValue(value=number):
                return IntValue(-number)
            case "-", FloatValue(value=number):
                return FloatValue(-number)
            case "!", BoolValue(value=flag):
                return BoolValue(not flag)
        raise _unchecked(node)

    def _convert(self, node: nodes.Convert, state: State) -> DefinedValue:
        operand = self.evaluate(node.operand, state)
        match node.target_type, operand:
            case "int", FloatValue(value=number):
                return IntValue(int(number))  # int() trunca em direção a zero
            case "int", CharValue(value=character):
                return IntValue(ord(character))
            case "float", IntValue(value=number):
                return FloatValue(float(number))
            case "char", IntValue(value=number):
                return CharValue(chr(number))  # fora de ASCII: ticket 021
        raise _unchecked(node)


def _literal(node: Literal) -> DefinedValue:
    """Literal → valor tipado correspondente."""
    match node:
        case nodes.IntLiteral(value=value):
            return IntValue(value)
        case nodes.FloatLiteral(value=value):
            return FloatValue(value)
        case nodes.BoolLiteral(value=value):
            return BoolValue(value)
        case nodes.CharLiteral(value=value):
            return CharValue(value)
        case _:
            assert_never(node)


def _error(
    node: nodes.Expression, message: str, code: str = ERROR_CODE_UNSUPPORTED
) -> RuntimeCliteError:
    """Erro de execução na posição do nó."""
    return RuntimeCliteError(node.line, node.column, message, code)


def _unchecked(node: nodes.Expression) -> RuntimeCliteError:
    """Combinação que o checker (#13) rejeita: só ocorre se ele for pulado."""
    return _error(node, "expressão não checada: tipos incompatíveis com o operador")
