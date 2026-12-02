"""Testes do executor de comandos e laços (ticket 016; Tucker §8.2.2, §7.5, A.4).

Um comando é uma função de estado: ``M(c, sigma)`` devolve o novo estado. Cobrem
atribuição (com alargamento da D-19), bloco, ``skip``, ``if``, ``while`` e os erros
do avaliador que interrompem a execução (D-12).
"""

import ast
from pathlib import Path

import pytest

from clite.interpreter import evaluator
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
    Value,
    type_of,
)

# Valores de amostra: constantes nomeadas (regra de números mágicos).
SAMPLE_INT = 5
SAMPLE_FLOAT = 1.5

# US1: (corpo de main, variável, valor final esperado).
ASSIGNMENT_CASES: list[tuple[str, str, Value]] = [
    ("int x; x = 1; x = x + 2;", "x", IntValue(3)),
    ("float f; f = 1;", "f", FloatValue(1.0)),
    ("float f; f = 1; f = f / 2.0;", "f", FloatValue(0.5)),
    ("int i; i = 'A';", "i", IntValue(65)),
    ("int i; i = 'A'; i = i + 1;", "i", IntValue(66)),
]
# US2: (corpo de main, variável, valor final esperado).
CONTROL_FLOW_CASES: list[tuple[str, str, Value]] = [
    ("int x; int y; x = 5; if (x > 3) y = 1; else y = 2;", "y", IntValue(1)),
    ("int x; int y; x = 1; if (x > 3) y = 1; else y = 2;", "y", IntValue(2)),
    ("int x; int y; x = 1; y = 9; if (x > 3) y = 1;", "y", IntValue(9)),
    ("int i; int s; i = 1; s = 0; while (i <= 10) { s = s + i; i = i + 1; }", "s", IntValue(55)),
    ("int i; int s; i = 1; s = 0; while (i <= 10) { s = s + i; i = i + 1; }", "i", IntValue(11)),
    ("int i; i = 7; while (i < 0) i = i + 1;", "i", IntValue(7)),
]
# Voltas suficientes para estourar uma pilha recursiva (limite do Python ≈ 1000).
LONG_LOOP_ITERATIONS = 10_000
# US3: posições na linha 1 de "int main() { <corpo> }" (o corpo começa na coluna 14).
FIRST_LINE = 1
UNDEF_CONDITION_COLUMN = 28
LOOP_DIVISION_COLUMN = 57
ASSIGNMENT_DIVISION_COLUMN = 34
PREVIOUS_VALUE = 7
ARRAY_SUM = 3
# US1.4: programas que não alteram o estado inicial.
NO_EFFECT_BODIES = ["int x;", "int x; { }", "int x; ;", "int x; { ; { } }"]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Undef("float"), "float"),
        (IntValue(SAMPLE_INT), "int"),
        (FloatValue(SAMPLE_FLOAT), "float"),
        (BoolValue(True), "bool"),
        (CharValue("a"), "char"),
    ],
)
def test_type_of_returns_declared_type_when_value_given(value: Value, expected: str) -> None:
    """O tipo vem do valor atual: ``Undef(t)`` ou a classe do valor (R3)."""
    assert type_of(value) == expected


def _run(body: str) -> State:
    """Executa ``int main() { body }`` e devolve o estado final."""
    programa = Parser(f"int main() {{ {body} }}").parse_program()
    return Evaluator().run(programa)


@pytest.mark.parametrize(("body", "name", "expected"), ASSIGNMENT_CASES)
def test_assignment_updates_state_when_source_defined(
    body: str, name: str, expected: DefinedValue
) -> None:
    """Atribuição grava a fonte; ``float ← int`` e ``int ← char`` alargam (US1.1-3, D-19)."""
    assert _run(body).get(name) == expected


@pytest.mark.parametrize("body", NO_EFFECT_BODIES)
def test_empty_block_and_skip_keep_initial_state(body: str) -> None:
    """Bloco vazio e ``skip`` não alteram o estado: tudo continua ``undef`` (US1.4)."""
    assert _run(body).snapshot() == {"x": Undef("int")}


def test_executor_does_not_depend_on_semantic_phase() -> None:
    """O executor não repete a checagem: não importa ``clite.semantic`` (US1.5)."""
    arvore = ast.parse(Path(evaluator.__file__).read_text(encoding="utf-8"))
    modulos = {
        node.module or "" for node in ast.walk(arvore) if isinstance(node, ast.ImportFrom)
    } | {
        alias.name
        for node in ast.walk(arvore)
        if isinstance(node, ast.Import)
        for alias in node.names
    }

    assert not any(modulo.startswith("clite.semantic") for modulo in modulos)


@pytest.mark.parametrize(("body", "name", "expected"), CONTROL_FLOW_CASES)
def test_control_flow_runs_only_selected_commands(
    body: str, name: str, expected: DefinedValue
) -> None:
    """``if`` executa só o ramo certo; ``while`` repete até a condição falhar (US2.1-4)."""
    assert _run(body).get(name) == expected


def test_long_loop_does_not_overflow_stack() -> None:
    """``while`` iterativo: muitas voltas terminam sem ``RecursionError`` (R1)."""
    corpo = f"int i; i = 0; while (i < {LONG_LOOP_ITERATIONS}) i = i + 1;"

    assert _run(corpo).get("i") == IntValue(LONG_LOOP_ITERATIONS)


def _runtime_error(body: str) -> RuntimeCliteError:
    with pytest.raises(RuntimeCliteError) as erro:
        _run(body)
    return erro.value


def test_undefined_condition_raises_e4001_at_variable() -> None:
    """Condição com ``undef`` interrompe com ``E4001`` na posição de ``x`` (US3.1)."""
    erro = _runtime_error("int x; while (x > 0) ;")

    assert (erro.code, erro.line, erro.column) == ("E4001", FIRST_LINE, UNDEF_CONDITION_COLUMN)


def test_division_by_zero_inside_loop_stops_execution() -> None:
    """``1 / 0`` no corpo do laço dá ``E4002`` no operador (US3.2, D-12)."""
    erro = _runtime_error("int i; int y; i = 0; while (i < 3) { y = 1 / i; i = i + 1; }")

    assert (erro.code, erro.line, erro.column) == ("E4002", FIRST_LINE, LOOP_DIVISION_COLUMN)


def test_failed_assignment_keeps_previous_value() -> None:
    """A fonte é avaliada antes de gravar: com erro, o alvo não muda (US3.3)."""
    programa = Parser(f"int main() {{ int x; x = {PREVIOUS_VALUE}; x = 1 / 0; }}").parse_program()
    estado = State.initial(programa.declarations)
    executor = Evaluator()

    with pytest.raises(RuntimeCliteError) as erro:
        for comando in programa.commands:
            executor.execute(comando, estado)

    assert (erro.value.code, erro.value.column) == ("E4002", ASSIGNMENT_DIVISION_COLUMN)
    assert estado.get("x") == IntValue(PREVIOUS_VALUE)


def test_array_assignment_when_supported() -> None:
    """Atribuição a ``v[i]`` grava a posição (ticket 018)."""
    estado = _run("int v[3]; v[0] = 1; v[1] = v[0] + 2;")

    array = estado.get("v")

    assert isinstance(array, ArrayValue)
    assert array.elements[0] == IntValue(1)
    assert array.elements[1] == IntValue(ARRAY_SUM)
