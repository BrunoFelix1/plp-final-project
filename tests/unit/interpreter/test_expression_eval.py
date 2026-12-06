"""Testes do avaliador de expressões e do estado (ticket 015; Tucker §8.2.3, §7.2.3).

O significado de uma expressão é o valor ``M(e, sigma)`` que ela produz no estado
``sigma``. Cobrem o estado inicial com ``undef``, aritmética com divisão truncada,
relacionais, conversões, curto-circuito e os erros ``E4001``/``E4002`` (D-12).
"""

import dataclasses

import pytest

from clite.ast import nodes
from clite.interpreter.evaluator import Evaluator, RuntimeCliteError
from clite.parser.parser import Parser
from clite.values import (
    ArrayValue,
    BoolValue,
    CharValue,
    DefinedValue,
    FloatValue,
    IntValue,
    State,
    Undef,
)

# Valores de amostra: constantes nomeadas (regra de números mágicos).
SAMPLE_INT = 5
OTHER_INT = 7
ARRAY_SIZE = 10
# Posições na linha 1 das expressões de erro (o parser numera a partir de 1).
FIRST_LINE = 1
VARIABLE_COLUMN = 1
DIVISION_OPERATOR_COLUMN = 3
FLOAT_DIVISION_OPERATOR_COLUMN = 5
RIGHT_DIVISION_OPERATOR_COLUMN = 12
FALSE_OR_DIVISION_OPERATOR_COLUMN = 13

# US1: aritmética com divisão truncada e resto com o sinal do dividendo (D-08).
ARITHMETIC_CASES: list[tuple[str, DefinedValue]] = [
    ("2 * (3 + 4)", IntValue(14)),
    ("7 / 2", IntValue(3)),
    ("-7 / 2", IntValue(-3)),
    ("7 / -2", IntValue(-3)),
    ("-7 % 2", IntValue(-1)),
    ("7 % -2", IntValue(1)),
    ("10 - 4 - 3", IntValue(3)),
    ("1.5 * 2.0", FloatValue(3.0)),
    ("7.0 / 2.0", FloatValue(3.5)),
    ("-2.5", FloatValue(-2.5)),
]

# US1: relacionais produzem bool; false < true; char compara pelo código.
RELATIONAL_CASES: list[tuple[str, DefinedValue]] = [
    ("1 < 2", BoolValue(True)),
    ("2 <= 2", BoolValue(True)),
    ("3 > 4", BoolValue(False)),
    ("4 >= 5", BoolValue(False)),
    ("1 == 1", BoolValue(True)),
    ("2 != 2", BoolValue(False)),
    ("1.5 > 1.0", BoolValue(True)),
    ("false < true", BoolValue(True)),
    ("'a' < 'b'", BoolValue(True)),
]

# US1: conversões explícitas aceitas pelo checker (docs/01 §7.6).
CONVERSION_CASES: list[tuple[str, DefinedValue]] = [
    ("int(3.9)", IntValue(3)),
    ("int(-3.9)", IntValue(-3)),
    ("int('A')", IntValue(65)),
    ("float(2)", FloatValue(2.0)),
    ("char(66)", CharValue("B")),
]


def _declarations() -> list[nodes.Declaration]:
    return [
        nodes.VarDecl(name="x", type="int"),
        nodes.VarDecl(name="f", type="float"),
        nodes.ArrayDecl(name="v", type="int", size=ARRAY_SIZE),
    ]


def test_initial_state_when_variables_declared() -> None:
    """Cada variável começa como ``undef`` do seu tipo (docs/01 §8, FR-002)."""
    estado = State.initial(_declarations())

    assert estado.get("x") == Undef("int")
    assert estado.get("f") == Undef("float")


def test_initial_state_includes_arrays_with_undef() -> None:
    """``ArrayDecl`` entra no estado com posições ``undef`` (ticket 018)."""
    estado = State.initial(_declarations())

    array = estado.get("v")

    assert isinstance(array, ArrayValue)
    assert array.size == ARRAY_SIZE
    assert array.elements == (Undef("int"),) * ARRAY_SIZE


def test_set_then_get_returns_new_value() -> None:
    """Gravar e ler é o contrato usado pelos comandos do 016 (FR-003)."""
    estado = State.initial(_declarations())

    estado.set("x", IntValue(SAMPLE_INT))

    assert estado.get("x") == IntValue(SAMPLE_INT)


def test_snapshot_is_a_copy() -> None:
    """Alterar o snapshot não altera o estado."""
    estado = State.initial(_declarations())

    copia = estado.snapshot()
    copia["x"] = IntValue(OTHER_INT)

    assert estado.get("x") == Undef("int")


def test_values_are_immutable() -> None:
    """Valores são ``frozen``, como os nós da AST (D-02)."""
    valores = [IntValue(SAMPLE_INT), FloatValue(1.0), BoolValue(True), CharValue("a")]

    for valor in valores:
        with pytest.raises(dataclasses.FrozenInstanceError):
            valor.value = None  # type: ignore[misc]


def _state_with_x(value: IntValue | Undef) -> State:
    estado = State.initial([nodes.VarDecl(name="x", type="int")])
    estado.set("x", value)
    return estado


def _evaluate(source: str, state: State | None = None) -> DefinedValue:
    """Avalia ``source`` (uma expressão) no estado dado; vazio por padrão."""
    estado = state if state is not None else State.initial([])
    return Evaluator().evaluate(Parser(source).parse(), estado)


@pytest.mark.parametrize(("source", "expected"), ARITHMETIC_CASES)
def test_arithmetic_when_operands_defined(source: str, expected: DefinedValue) -> None:
    """``int / int`` trunca em direção a zero; ``%`` segue o dividendo (US1.1-2)."""
    assert _evaluate(source) == expected


@pytest.mark.parametrize(("source", "expected"), RELATIONAL_CASES)
def test_relational_produces_bool(source: str, expected: DefinedValue) -> None:
    """Relacionais devolvem ``bool`` (US1.3)."""
    assert _evaluate(source) == expected


@pytest.mark.parametrize(("source", "expected"), CONVERSION_CASES)
def test_conversion_when_accepted_by_checker(source: str, expected: DefinedValue) -> None:
    """``int(float)`` trunca, ``int(char)`` dá o código, ``char(int)`` o caractere (US1.4)."""
    assert _evaluate(source) == expected


def test_variable_reads_current_value() -> None:
    """``VarRef`` lê o valor do estado (US1.3)."""
    estado = _state_with_x(IntValue(SAMPLE_INT))

    assert _evaluate("x < 10", estado) == BoolValue(True)
    assert _evaluate("-x", estado) == IntValue(-SAMPLE_INT)


def test_evaluation_does_not_change_state() -> None:
    """Avaliar não altera o estado (contrato, Garantias)."""
    estado = _state_with_x(IntValue(SAMPLE_INT))
    antes = estado.snapshot()

    _evaluate("x * x + 1", estado)

    assert estado.snapshot() == antes


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("false && (1 / 0 == 0)", BoolValue(False)),
        ("true || (1 / 0 == 0)", BoolValue(True)),
        ("true && false", BoolValue(False)),
        ("false || true", BoolValue(True)),
    ],
)
def test_logical_short_circuit(source: str, expected: DefinedValue) -> None:
    """``a && b`` ≡ ``if a then b else false``; o direito só se preciso (US2.1-2)."""
    assert _evaluate(source) == expected


def test_short_circuit_skips_undefined_variable() -> None:
    """``undef`` não avaliado por curto-circuito não gera ``E4001`` (US2.4)."""
    estado = _state_with_x(Undef("int"))

    assert _evaluate("false && x > 0", estado) == BoolValue(False)


def test_logical_negation() -> None:
    """``!`` inverte o booleano (US2.4)."""
    assert _evaluate("!true") == BoolValue(False)
    assert _evaluate("!(1 > 2)") == BoolValue(True)


def test_undefined_variable_raises_e4001_at_reference() -> None:
    """Ler ``undef`` deixa o programa sem significado: ``E4001`` no ``x`` (US3.1)."""
    estado = _state_with_x(Undef("int"))

    with pytest.raises(RuntimeCliteError) as erro:
        _evaluate("x + 1", estado)

    assert (erro.value.code, erro.value.line, erro.value.column) == (
        "E4001",
        FIRST_LINE,
        VARIABLE_COLUMN,
    )
    assert str(erro.value).startswith("erro E4001 (linha 1, coluna 1): ")


@pytest.mark.parametrize(
    ("source", "column"),
    [
        ("1 / 0", DIVISION_OPERATOR_COLUMN),
        ("1 % 0", DIVISION_OPERATOR_COLUMN),
        ("1.0 / 0.0", FLOAT_DIVISION_OPERATOR_COLUMN),
        ("true && (1 / 0 == 0)", RIGHT_DIVISION_OPERATOR_COLUMN),
        ("false || (1 / 0 == 0)", FALSE_OR_DIVISION_OPERATOR_COLUMN),
    ],
)
def test_division_by_zero_raises_e4002_at_operator(source: str, column: int) -> None:
    """Divisor zero, ``int`` ou ``float`` (D-20), é ``E4002`` no operador (US3.2, US2.3)."""
    with pytest.raises(RuntimeCliteError) as erro:
        _evaluate(source)

    assert (erro.value.code, erro.value.line, erro.value.column) == ("E4002", FIRST_LINE, column)
    assert "divisão por zero" in str(erro.value)


def test_array_reference_when_element_undef_is_e4001() -> None:
    """Ler posição ``undef`` é ``E4001``; arrays são executados no ticket 018."""
    with pytest.raises(RuntimeCliteError) as erro:
        _evaluate("v[0]", State.initial(_declarations()))

    assert erro.value.code == "E4001"


@pytest.mark.parametrize(
    "expression",
    [
        nodes.Binary(op="+", left=nodes.IntLiteral(value=1), right=nodes.BoolLiteral(value=True)),
        nodes.Unary(op="!", operand=nodes.IntLiteral(value=1)),
        nodes.Convert(target_type="bool", operand=nodes.IntLiteral(value=1)),
    ],
)
def test_unchecked_expression_raises_e9000_when_checker_skipped(
    expression: nodes.Expression,
) -> None:
    """Combinação que o checker (#13) rejeita vira ``E9000``, não exceção do Python."""
    with pytest.raises(RuntimeCliteError) as erro:
        Evaluator().evaluate(expression, State.initial([]))

    assert erro.value.code == "E9000"
