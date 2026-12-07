"""Avaliador de expressões (ticket 015; Tucker e Noonan §8.2.3, Apêndice A).

Semântica operacional: o significado de uma expressão ``e`` num estado ``sigma`` é o
valor ``M(e, sigma)``. O ``Evaluator`` é a função ``M`` escrita em Python, um caso
por nó da AST (D-02). Supõe a expressão já checada (#13): não refaz tipos.
"""

from __future__ import annotations

import operator
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, cast

from clite.ast import nodes
from clite.errors import RuntimeCliteError
from clite.symbols import ClassTable, ConstructorInfo, MethodInfo
from clite.values import (
    ArrayValue,
    BoolValue,
    CharValue,
    DefinedValue,
    FloatValue,
    IntValue,
    ObjectValue,
    State,
    Undef,
    Value,
    type_of,
)

# Códigos E4xxx desta fatia (docs/06 §4; formato em D-12).
ERROR_CODE_UNDEFINED = "E4001"
ERROR_CODE_DIVISION_BY_ZERO = "E4002"
ERROR_CODE_INDEX_OUT_OF_RANGE = "E4003"
ERROR_CODE_CHAR_RANGE = "E4004"
ERROR_CODE_UNSUPPORTED = "E9000"
ERROR_CODE_UNDEFINED_FIELD = "E4102"
ERROR_CODE_UNDEFINED_OBJECT = "E4101"
ERROR_CODE_MISSING_RETURN = "E4103"
VOID_CALL_RESULT = 0

# Faixa ASCII aceita por char(n) (docs/01 §7.6, D-23).
CHAR_ASCII_MIN = 0
CHAR_ASCII_MAX = 127

# Folhas constantes da AST: viram o valor tipado correspondente.
Literal = nodes.IntLiteral | nodes.FloatLiteral | nodes.BoolLiteral | nodes.CharLiteral
RuntimeValue = DefinedValue | ObjectValue
LITERAL_NODES = (nodes.IntLiteral, nodes.FloatLiteral, nodes.BoolLiteral, nodes.CharLiteral)


@dataclass
class Frame:
    bindings: dict[str, Value]
    this: ObjectValue | None = None


class _ReturnSignalError(Exception):
    def __init__(self, value: Value | None) -> None:
        self.value = value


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

    def __init__(self) -> None:
        self._classes = ClassTable()
        self._frame: Frame | None = None

    def run(self, program: nodes.Program) -> State:
        """Executa o programa a partir do estado inicial e devolve o estado final."""
        self._classes = ClassTable()
        self._classes.collect(program.classes)
        state = State.initial(program.declarations)
        try:
            for command in program.commands:
                self.execute(command, state)
        except _ReturnSignalError:
            # O checker permite somente return vazio em main.
            pass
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

            case nodes.Return():
                value = self.evaluate(command.expression, state) if command.expression else None
                raise _ReturnSignalError(value)

            case nodes.Call():
                self.evaluate(command.call, state)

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
                    print(cast(DefinedValue, value).value)

            case _:
                raise NotImplementedError("comando não executável")

    def _if(self, node: nodes.If, state: State) -> None:
        if self._holds(node.test, state):
            self.execute(node.then, state)
        elif node.else_branch is not None:
            self.execute(node.else_branch, state)

    def _holds(self, test: nodes.Expression, state: State) -> bool:
        """Valor da condição; o checker garante que ela é ``bool`` (E3005)."""
        return bool(cast(DefinedValue, self.evaluate(test, state)).value)

    def _assign(self, node: nodes.Assign, state: State) -> None:
        """Avalia a fonte antes de gravar: se ela falha, o alvo não muda."""
        if isinstance(node.target, nodes.ArrayRef):
            self._assign_element(node.target, node.source, state)
            return
        if isinstance(node.target, nodes.MemberAccess):
            receiver = self._object(self.evaluate(node.target.receiver, state), node)
            value = cast(DefinedValue, self.evaluate(node.source, state))
            receiver.fields[node.target.name] = _widen(
                value, cast(nodes.CliteType, type_of(receiver.fields[node.target.name]))
            )
            return
        value = cast(DefinedValue, self.evaluate(node.source, state))
        name = node.target.name
        target_type = cast(nodes.CliteType, type_of(self._read_binding(name, state)))
        self._write_binding(name, _widen(value, target_type), state)

    def _assign_element(
        self, target: nodes.ArrayRef, source: nodes.Expression, state: State
    ) -> None:
        """``v[i] = e``: índice, faixa, fonte e alargamento, nessa ordem (FR-003/FR-005)."""
        array = self._array(target, state)
        index = self._element_index(target, array, state)
        value = _widen(cast(DefinedValue, self.evaluate(source, state)), array.element_type)
        self._write_binding(target.name, array.with_element(index, value), state)

    def evaluate(self, expression: nodes.Expression, state: State) -> RuntimeValue:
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
            case nodes.ThisRef():
                if self._frame is None or self._frame.this is None:
                    raise _error(expression, "this fora de método")
                return self._frame.this
            case nodes.NewObject():
                return self._new_object(expression, state)
            case nodes.MemberAccess():
                return self._member(expression, state)
            case nodes.MethodCall():
                return self._call(expression, state)
            case nodes.PrintExpression():
                raise RuntimeCliteError(
                    expression.line,
                    expression.column,
                    "print não pode ser avaliado como expressão",
                    ERROR_CODE_UNSUPPORTED,
                )
            case _:
                raise NotImplementedError("expressão OO ainda não é executável")

    def _variable(self, node: nodes.VarRef, state: State) -> RuntimeValue:
        value = self._read_binding(node.name, state)
        if isinstance(value, ArrayValue):
            raise _error(node, f"array '{node.name}' exige índice (expressão não checada)")
        if isinstance(value, Undef):
            if self._frame is not None and node.name not in self._frame.bindings:
                raise _error(node, f"campo '{node.name}' usado sem valor (undef)", ERROR_CODE_UNDEFINED_FIELD)
            message = f"variável '{node.name}' usada sem valor (undef)"
            raise _error(node, message, ERROR_CODE_UNDEFINED)
        return value

    def _read_binding(self, name: str, state: State) -> Value:
        if self._frame is None:
            return state.get(name)
        if name in self._frame.bindings:
            return self._frame.bindings[name]
        assert self._frame.this is not None
        return self._frame.this.fields[name]

    def _write_binding(self, name: str, value: Value, state: State) -> None:
        if self._frame is None:
            state.set(name, value)
        elif name in self._frame.bindings:
            self._frame.bindings[name] = value
        else:
            assert self._frame.this is not None
            self._frame.this.fields[name] = value

    def _object(self, value: Value, node: Any) -> ObjectValue:
        if isinstance(value, Undef):
            raise _error(node, "objeto usado sem valor (undef)", ERROR_CODE_UNDEFINED_OBJECT)
        if not isinstance(value, ObjectValue):
            raise _error(node, "receptor não é objeto")
        return value

    def _new_object(self, node: nodes.NewObject, state: State) -> ObjectValue:
        info = self._classes.lookup(node.class_name, node.line, node.column)
        fields: dict[str, Value] = {}
        for declaration in self._classes.all_fields(info.name):
            if declaration.size is None:
                fields[declaration.name] = Undef(declaration.type)
            else:
                fields[declaration.name] = ArrayValue(
                    declaration.type,
                    tuple(Undef(declaration.type) for _ in range(declaration.size)),
                )
        value = ObjectValue(info.name, fields)
        arguments = [self.evaluate(argument, state) for argument in node.arguments]
        chain = (*reversed(self._classes.ancestors(info.name)), info)
        for owner in chain:
            if owner.constructor is not None:
                constructor_arguments = arguments if owner is info else []
                self._run_constructor(owner.constructor, value, constructor_arguments, state)
        return value

    def _run_constructor(
        self,
        constructor: ConstructorInfo,
        receiver: ObjectValue,
        arguments: list[RuntimeValue],
        state: State,
    ) -> None:
        bindings: dict[str, Value] = {
            parameter.name: _widen(value, parameter.type)
            for parameter, value in zip(constructor.declaration.parameters, arguments, strict=True)
        }
        bindings.update(
            {
                declaration.name: _initial_runtime_value(declaration)
                for declaration in constructor.declaration.declarations
            }
        )
        previous = self._frame
        self._frame = Frame(bindings, receiver)
        try:
            for command in constructor.declaration.commands:
                self.execute(command, state)
        except _ReturnSignalError as error:
            raise RuntimeCliteError(
                constructor.declaration.line,
                constructor.declaration.column,
                "return ilegal em construtor",
                ERROR_CODE_UNSUPPORTED,
            ) from error
        finally:
            self._frame = previous

    def _member(self, node: nodes.MemberAccess, state: State) -> RuntimeValue:
        obj = self._object(self.evaluate(node.receiver, state), node)
        value = obj.fields[node.name]
        if isinstance(value, Undef):
            raise _error(
                node, f"campo '{node.name}' usado sem valor (undef)", ERROR_CODE_UNDEFINED_FIELD
            )
        return cast(RuntimeValue, value)

    def _method(self, class_name: str, name: str, node: nodes.Expression) -> MethodInfo:
        method = self._classes.dynamic_method(class_name, name)
        if method is not None:
            return method
        raise _error(node, f"método '{name}' não encontrado")

    def _call(self, node: nodes.MethodCall, state: State) -> RuntimeValue:
        if node.receiver is None and self._frame is not None:
            receiver = self._frame.this
        else:
            receiver_expression = cast(nodes.Expression, node.receiver)
            raw_receiver = (
                self._frame.bindings[receiver_expression.name]
                if self._frame is not None
                and isinstance(receiver_expression, nodes.VarRef)
                and receiver_expression.name in self._frame.bindings
                else state.get(receiver_expression.name)
                if isinstance(receiver_expression, nodes.VarRef)
                else None
            )
            if isinstance(raw_receiver, Undef):
                raise _error(node, "objeto usado sem valor (undef)", ERROR_CODE_UNDEFINED_OBJECT)
            receiver = self._object(self.evaluate(receiver_expression, state), node)
        if receiver is None:
            raise _error(node, "chamada sem receptor")
        method = self._method(receiver.class_name, node.name, node)
        arguments = [self.evaluate(argument, state) for argument in node.arguments]
        bindings: dict[str, Value] = {
            declaration.name: _widen(value, declaration.type)
            for declaration, value in zip(method.declaration.parameters, arguments, strict=True)
        }
        bindings.update(
            {
                declaration.name: _initial_runtime_value(declaration)
                for declaration in method.declaration.declarations
            }
        )
        previous = self._frame
        self._frame = Frame(bindings, receiver)
        try:
            try:
                for command in method.declaration.commands:
                    self.execute(command, state)
            except _ReturnSignalError as returned:
                if returned.value is not None:
                    return _widen(cast(RuntimeValue, returned.value), method.return_type)
                return IntValue(VOID_CALL_RESULT)
        finally:
            self._frame = previous
        if method.return_type != "void":
            raise _error(
                node, f"método '{node.name}' terminou sem return", ERROR_CODE_MISSING_RETURN
            )
        return IntValue(VOID_CALL_RESULT)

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
        return cast(DefinedValue, value)

    def _array(self, node: nodes.ArrayRef, state: State) -> ArrayValue:
        """Valor do array; o checker garante que o nome é um ``ArrayDecl``."""
        value = self._read_binding(node.name, state)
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
        left = cast(DefinedValue, self.evaluate(node.left, state))
        right = cast(DefinedValue, self.evaluate(node.right, state))
        if node.op in RELATIONAL_OPERATORS:
            return BoolValue(RELATIONAL_OPERATORS[node.op](left.value, right.value))
        return self._arithmetic(node, left, right)

    def _logical(self, node: nodes.Binary, state: State) -> BoolValue:
        """``a && b`` ≡ ``if a then b else false``; ``a || b`` ≡ ``if a then true else b``."""
        left = cast(BoolValue, self.evaluate(node.left, state))
        if left.value == SHORT_CIRCUIT_VALUES[node.op]:
            return BoolValue(SHORT_CIRCUIT_VALUES[node.op])
        return BoolValue(bool(cast(BoolValue, self.evaluate(node.right, state)).value))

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
        operand = cast(DefinedValue, self.evaluate(node.operand, state))
        match node.op, operand:
            case "-", IntValue(value=number):
                return IntValue(-number)
            case "-", FloatValue(value=number):
                return FloatValue(-number)
            case "!", BoolValue(value=flag):
                return BoolValue(not flag)
        raise _unchecked(node)

    def _convert(self, node: nodes.Convert, state: State) -> DefinedValue:
        operand = cast(DefinedValue, self.evaluate(node.operand, state))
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


def _initial_runtime_value(declaration: nodes.Declaration) -> Value:
    if isinstance(declaration, nodes.ArrayDecl):
        return ArrayValue(
            declaration.type,
            tuple(Undef(declaration.type) for _ in range(declaration.size)),
        )
    return Undef(cast(nodes.CliteType, declaration.type))


def _widen(value: RuntimeValue, target: nodes.TypeName) -> RuntimeValue:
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
