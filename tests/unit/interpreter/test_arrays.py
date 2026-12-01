"""Testes de arrays: declaração, acesso e limites (ticket 018).

Tucker e Noonan §11.2 e Apêndice A.10-A.12: um array associa nome, tamanho fixo
e posições; o índice precisa ser ``int`` (checker, ``E3008``) e a faixa
``[0, tamanho)`` é verificada na execução (``E4003``).
"""

import dataclasses

import pytest

from clite.ast import nodes
from clite.interpreter.evaluator import Evaluator, RuntimeCliteError
from clite.parser.parser import Parser, ParserError
from clite.semantic.checker import check_program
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

# Amostras: constantes nomeadas (regra de números mágicos).
ARRAY_SIZE = 10
FIRST_INDEX = 0
SECOND_INDEX = 1
SAMPLE_VALUE = 7
INCREMENT = 2
SUM_VALUE = SAMPLE_VALUE + INCREMENT
CHAR_CODE = 65


def _program(body: str) -> nodes.Program:
    return Parser(f"int main() {{ {body} }}").parse_program()


def _run(body: str) -> State:
    program = _program(body)
    assert check_program(program) == []
    return Evaluator().run(program)


def _runtime_error(body: str) -> RuntimeCliteError:
    with pytest.raises(RuntimeCliteError) as error:
        _run(body)
    return error.value


# ================================================= #
# Foundational: valor de array e estado inicial
# ================================================= #


def test_array_value_when_created() -> None:
    """`ArrayValue` guarda tipo, posições e tamanho (FR-001)."""
    array = ArrayValue("int", (IntValue(SAMPLE_VALUE), Undef("int")))

    assert array.element_type == "int"
    assert array.size == len(array.elements)
    assert type_of(array) == "int"


def test_array_value_is_frozen() -> None:
    """Gravar substitui o valor, sem mutar o array (D-02, R1)."""
    array = ArrayValue("int", (Undef("int"),))

    with pytest.raises(dataclasses.FrozenInstanceError):
        array.element_type = "float"  # type: ignore[misc]


def test_initial_state_when_array_declared() -> None:
    """`int v[10];` aloca dez posições `undef` do tipo (US1.1, FR-001)."""
    state = State.initial([nodes.ArrayDecl(name="v", type="int", size=ARRAY_SIZE)])

    array = state.get("v")

    assert isinstance(array, ArrayValue)
    assert array.size == ARRAY_SIZE
    assert array.elements == (Undef("int"),) * ARRAY_SIZE


def test_snapshot_keeps_previous_array_when_state_changes() -> None:
    """O snapshot não acompanha a troca do array (R1)."""
    state = State.initial([nodes.ArrayDecl(name="v", type="int", size=ARRAY_SIZE)])
    previous = state.get("v")

    state.set("v", ArrayValue("int", (IntValue(SAMPLE_VALUE),)))

    assert state.snapshot()["v"] == ArrayValue("int", (IntValue(SAMPLE_VALUE),))
    assert previous == ArrayValue("int", (Undef("int"),) * ARRAY_SIZE)


def test_parser_rejects_variable_array_size() -> None:
    """`int v[n];` é erro sintático: tamanho é literal (FR-006)."""
    with pytest.raises(ParserError) as error:
        _program("int v[n];")

    assert error.value.code == "E2001"


def test_parser_rejects_missing_array_size() -> None:
    """`int v[];` é erro sintático (FR-006)."""
    with pytest.raises(ParserError) as error:
        _program("int v[];")

    assert error.value.code == "E2001"


# ================================================= #
# US1: declarar, ler e escrever
# ================================================= #


def test_declaration_when_array_and_scalar_mixed() -> None:
    """`int a, b[3];` cria variável simples e array no mesmo estado (US1.3)."""
    state = _run("int a, b[3];")

    assert state.get("a") == Undef("int")
    assert isinstance(state.get("b"), ArrayValue)


def test_write_then_read_when_array_element() -> None:
    """`v[0] = 1; x = v[0];` grava e lê a posição (US1.2, FR-002/FR-003)."""
    state = _run("int v[10]; int x; v[0] = 1; x = v[0];")

    array = state.get("v")

    assert isinstance(array, ArrayValue)
    assert array.elements[FIRST_INDEX] == IntValue(1)
    assert state.get("x") == IntValue(1)


def test_read_when_expression_uses_array_element() -> None:
    """A leitura de `v[i]` participa de expressões como qualquer variável."""
    state = _run(f"int v[3]; int x; v[0] = {SAMPLE_VALUE}; x = v[0] + {INCREMENT};")

    assert state.get("x") == IntValue(SUM_VALUE)


@pytest.mark.parametrize(
    ("declaration", "value", "expected"),
    [
        ("int v[3];", "1", IntValue(1)),
        ("float v[3];", "1", FloatValue(1.0)),
        ("char v[3];", "'a'", CharValue("a")),
        ("bool v[3];", "true", BoolValue(True)),
    ],
)
def test_write_when_array_of_each_primitive(
    declaration: str, value: str, expected: DefinedValue
) -> None:
    """Cada tipo primitivo guarda o valor declarado na posição (US1.4)."""
    state = _run(f"{declaration} v[0] = {value};")

    array = state.get("v")

    assert isinstance(array, ArrayValue)
    assert array.elements[FIRST_INDEX] == expected


def test_write_when_source_is_char_in_int_array() -> None:
    """A escrita alarga `char → int` como a atribuição simples (FR-003, D-19)."""
    state = _run("int v[3]; v[0] = 'A';")

    array = state.get("v")

    assert isinstance(array, ArrayValue)
    assert array.elements[FIRST_INDEX] == IntValue(CHAR_CODE)


# ================================================= #
# US2: tipo do índice
# ================================================= #

FLOAT_INDEX_COLUMN = 47


def test_index_when_float_is_e3008() -> None:
    """`v[1.0]` é rejeitado pelo checker antes da execução (US2.1, FR-004)."""
    errors = check_program(_program("float f; int v[10]; int x; x = v[1.0];"))

    assert [error.code for error in errors] == ["E3008"]
    assert (errors[0].line, errors[0].column) == (1, FLOAT_INDEX_COLUMN)


def test_index_when_int_expression_is_accepted() -> None:
    """`v[i + 1]` é expressão `int` válida (US2.2)."""
    state = _run("int v[3]; int i; int x; i = 0; v[i + 1] = 1; x = v[i + 1];")

    assert state.get("x") == IntValue(1)


def test_array_without_index_is_e3009() -> None:
    """Usar o array como variável simples continua `E3009` (US2.3)."""
    errors = check_program(_program("int v[3]; int x; x = v;"))

    assert [error.code for error in errors] == ["E3009"]


def test_index_on_scalar_is_e3009() -> None:
    """Aplicar índice a variável simples continua `E3009` (US2.3)."""
    errors = check_program(_program("int x; int y; y = x[0];"))

    assert [error.code for error in errors] == ["E3009"]


# ================================================= #
# US3: limites e undef
# ================================================= #

UPPER_LIMIT_READ_COLUMN = 36
UPPER_LIMIT_WRITE_COLUMN = 25
NEGATIVE_INDEX_COLUMN = 36
UNDEF_ELEMENT_COLUMN = 36
UNDEF_INDEX_COLUMN = 45
EMPTY_ARRAY_COLUMN = 35


def test_read_when_index_equals_size_is_e4003() -> None:
    """`v[10]` em `int v[10]` é `E4003` na posição do acesso (US3.1)."""
    error = _runtime_error("int v[10]; int x; x = v[10];")

    assert (error.code, error.line, error.column) == ("E4003", 1, UPPER_LIMIT_READ_COLUMN)


def test_write_when_index_equals_size_is_e4003() -> None:
    """A escrita no limite também é `E4003` (US3.1, FR-005)."""
    error = _runtime_error("int v[10]; v[10] = 1;")

    assert (error.code, error.line, error.column) == ("E4003", 1, UPPER_LIMIT_WRITE_COLUMN)


def test_read_when_index_is_negative_is_e4003() -> None:
    """`v[-1]` é `E4003`, não erro de tipo (US3.2)."""
    error = _runtime_error("int v[10]; int x; x = v[-1];")

    assert (error.code, error.line, error.column) == ("E4003", 1, NEGATIVE_INDEX_COLUMN)


def test_read_when_last_position_is_valid() -> None:
    """`v[9]` é a última posição válida de `int v[10];` (US3.3)."""
    state = _run(f"int v[10]; int x; v[9] = {SAMPLE_VALUE}; x = v[9];")

    assert state.get("x") == IntValue(SAMPLE_VALUE)


def test_read_when_position_is_undef_is_e4001() -> None:
    """Ler posição ainda `undef` é `E4001` (US3.4, Edge Cases)."""
    error = _runtime_error("int v[10]; int x; x = v[0];")

    assert (error.code, error.line, error.column) == ("E4001", 1, UNDEF_ELEMENT_COLUMN)


def test_index_when_undef_is_e4001_before_bounds() -> None:
    """Índice `undef` falha antes da checagem de faixa (US3.5)."""
    error = _runtime_error("int v[10]; int i; int x; x = v[i];")

    assert (error.code, error.line, error.column) == ("E4001", 1, UNDEF_INDEX_COLUMN)


def test_write_when_array_is_empty_is_e4003() -> None:
    """`int v[0];` é array vazio; todo acesso é `E4003` (D-21)."""
    error = _runtime_error("int v[0]; int x; x = v[0];")

    assert (error.code, error.line, error.column) == ("E4003", 1, EMPTY_ARRAY_COLUMN)


def test_error_in_source_keeps_array_unchanged() -> None:
    """A fonte é avaliada antes de gravar: com erro, a posição não muda (US3.4)."""
    program = _program("int v[10]; v[0] = 1; v[1] = 1 / 0;")
    state = State.initial(program.declarations)

    with pytest.raises(RuntimeCliteError):
        for command in program.commands:
            Evaluator().execute(command, state)

    array = state.get("v")

    assert isinstance(array, ArrayValue)
    assert array.elements[FIRST_INDEX] == IntValue(1)
    assert array.elements[SECOND_INDEX] == Undef("int")
