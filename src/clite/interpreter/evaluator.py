"""Avaliador de expressões (ticket 015; Tucker e Noonan §8.2.3, Apêndice A).

Semântica operacional: o significado de uma expressão ``e`` num estado ``sigma`` é o
valor ``M(e, sigma)``. O ``Evaluator`` é a função ``M`` escrita em Python, um caso
por nó da AST (D-02). Supõe a expressão já checada (#13): não refaz tipos.
"""

from __future__ import annotations

import operator
from collections.abc import Callable
from typing import Any

from clite.ast import nodes
from clite.errors import RuntimeCliteError
from clite.values import (
    ArrayValue,
    BoolValue,
    CharValue,
    DefinedValue,
    FloatValue,
    IntValue,
    State,
    Undef,
    type_of,
)

# Códigos E4xxx desta fatia (docs/06 §4; formato em D-12).
ERROR_CODE_UNDEFINED = "E4001"
ERROR_CODE_DIVISION_BY_ZERO = "E4002"
ERROR_CODE_INDEX_OUT_OF_RANGE = "E4003"
ERROR_CODE_CHAR_RANGE = "E4004"
ERROR_CODE_UNSUPPORTED = "E9000"

# Faixa ASCII aceita por char(n) (docs/01 §7.6, D-23).
CHAR_ASCII_MIN = 0
CHAR_ASCII_MAX = 127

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


class Evaluator:
    """Visitante de expressões: devolve ``M(e, sigma)`` sem alterar estado nem AST."""

    def run(self, program: nodes.Program) -> State:
        """Executa o programa a partir do estado inicial e devolve o estado final."""
        state = State.initial(program.declarations)
        for command in program.commands:
            self.execute(command, state)
        return state

    def execute(self, command: nodes.Command, state: State) -> None:
        """``M(c, sigma)``: aplica o comando ao estado (alterado só via ``State.set``)."""
        match command:
            case nodes.Skip():
                return

            case nodes.Block():
                for child in command.commands:
                    self.execute(child, state)

            case nodes.Assign():
                self._assign(command, state)

            case nodes.If():
                self._if(command, state)

            case nodes.While():
                # Livro: M(while b s, sigma) = M(while b s, M(s, sigma)) se b; senão sigma.
                # A recursão é de cauda: o laço Python dá o mesmo estado sem limite de pilha.
                while self._holds(command.test, state):
                    self.execute(command.body, state)

            # ================================================= #
            # Ticket 017 - Execucao da instrucao Print
            #
            # nodes.Print() --> Identifica o comando print.
            # command.expression --> Expressao a ser avaliada.
            # self.evaluate() --> Calcula o valor da expressao.
            # value.value --> Recupera o valor Python.
            # print() --> Exibe o resultado no terminal.
            # ================================================= #

            case nodes.Print():
                value = self.evaluate(command.expression, state)

                # ================================================= #
                # Booleanos em CLite sao exibidos em minusculas.
                # ================================================= #
                if isinstance(value, BoolValue):
                    print(str(value.value).lower())
                else:
                    print(value.value)

            case _:
                raise NotImplementedError("comando OO ainda não é executável")

    def _if(self, node: nodes.If, state: State) -> None:
        if self._holds(node.test, state):
            self.execute(node.then, state)
        elif node.else_branch is not None:
            self.execute(node.else_branch, state)

    def _holds(self, test: nodes.Expression, state: State) -> bool:
        """Valor da condição; o checker garante que ela é ``bool`` (E3005)."""
        return bool(self.evaluate(test, state).value)

    def _assign(self, node: nodes.Assign, state: State) -> None:
        """Avalia a fonte antes de gravar: se ela falha, o alvo não muda."""
        if isinstance(node.target, nodes.ArrayRef):
            self._assign_element(node.target, node.source, state)
            return
        value = self.evaluate(node.source, state)
        name = node.target.name
        state.set(name, _widen(value, type_of(state.get(name))))

    def _assign_element(
        self, target: nodes.ArrayRef, source: nodes.Expression, state: State
    ) -> None:
        """``v[i] = e``: índice, faixa, fonte e alargamento, nessa ordem (FR-003/FR-005)."""
        array = self._array(target, state)
        index = self._element_index(target, array, state)
        value = _widen(self.evaluate(source, state), array.element_type)
        state.set(target.name, array.with_element(index, value))

    def evaluate(self, expression: nodes.Expression, state: State) -> DefinedValue:
        """Valor da expressão no estado; lança ``RuntimeCliteError`` no primeiro erro."""
        if isinstance(expression, LITERAL_NODES):
            return _literal(expression)
        match expression:
            case nodes.VarRef():
                return self._variable(expression, state)
            case nodes.ArrayRef():
                return self._read_element(expression, state)
            case nodes.Binary():
                return self._binary(expression, state)
            case nodes.Unary():
                return self._unary(expression, state)
            case nodes.Convert():
                return self._convert(expression, state)
            case nodes.PrintExpression():
                raise RuntimeCliteError(
                    expression.line,
                    expression.column,
                    "print não pode ser avaliado como expressão",
                    ERROR_CODE_UNSUPPORTED,
                )
            case _:
                raise NotImplementedError("expressão OO ainda não é executável")

    def _variable(self, node: nodes.VarRef, state: State) -> DefinedValue:
        value = state.get(node.name)
        if isinstance(value, ArrayValue):
            raise _error(node, f"array '{node.name}' exige índice (expressão não checada)")
        if isinstance(value, Undef):
            message = f"variável '{node.name}' usada sem valor (undef)"
            raise _error(node, message, ERROR_CODE_UNDEFINED)
        return value

    def _read_element(self, node: nodes.ArrayRef, state: State) -> DefinedValue:
        """Lê ``v[i]``; posição ``undef`` é ``E4001`` (docs/01 §8)."""
        array = self._array(node, state)
        index = self._element_index(node, array, state)
        value = array.elements[index]
        if isinstance(value, Undef):
            message = f"elemento {index} do array '{node.name}' usado sem valor (undef)"
            raise _error(node, message, ERROR_CODE_UNDEFINED)
        if isinstance(value, ArrayValue):
            raise _error(node, "arrays multidimensionais não existem em CLite (D-11)")
        return value

    def _array(self, node: nodes.ArrayRef, state: State) -> ArrayValue:
        """Valor do array; o checker garante que o nome é um ``ArrayDecl``."""
        value = state.get(node.name)
        if not isinstance(value, ArrayValue):
            raise _error(node, f"'{node.name}' não é array (expressão não checada)")
        return value

    def _element_index(self, node: nodes.ArrayRef, array: ArrayValue, state: State) -> int:
        """Avalia o índice e exige ``0 ≤ i < size`` (``E4003``, FR-005)."""
        value = self.evaluate(node.index, state)
        if not isinstance(value, IntValue):
            raise _error(node.index, "índice de array deve ser int (expressão não checada)")
        if value.value < 0 or value.value >= array.size:
            message = f"índice {value.value} fora de [0, {array.size})"
            raise _error(node, message, ERROR_CODE_INDEX_OUT_OF_RANGE)
        return value.value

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
            case "char", IntValue(value=number) if CHAR_ASCII_MIN <= number <= CHAR_ASCII_MAX:
                return CharValue(chr(number))
            case "char", IntValue(value=number):
                raise _error(
                    node,
                    f"char({number}) fora do intervalo ASCII [{CHAR_ASCII_MIN}, {CHAR_ASCII_MAX}]",
                    ERROR_CODE_CHAR_RANGE,
                )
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
            raise NotImplementedError("nó não suportado")


def _widen(value: DefinedValue, target: nodes.CliteType) -> DefinedValue:
    """Alargamento da atribuição (D-19): ``float ← int`` e ``int ← char``."""
    match target, value:
        case "float", IntValue(value=number):
            return FloatValue(float(number))
        case "int", CharValue(value=character):
            return IntValue(ord(character))
    return value


def _error(
    node: nodes.Expression, message: str, code: str = ERROR_CODE_UNSUPPORTED
) -> RuntimeCliteError:
    """Erro de execução na posição do nó."""
    return RuntimeCliteError(node.line, node.column, message, code)


def _unchecked(node: nodes.Expression) -> RuntimeCliteError:
    """Combinação que o checker (#13) rejeita: só ocorre se ele for pulado."""
    return _error(node, "expressão não checada: tipos incompatíveis com o operador")
