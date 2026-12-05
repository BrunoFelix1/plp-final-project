"""Testes de conversões explícitas: caminho feliz e faixa de char (ticket 021).

Tucker §6.2 e Apêndice A.4 (A.9): ``int()``, ``float()`` e ``char()`` convertem
explicitamente; ``char(n)`` exige ``n`` em ASCII ``[0, 127]`` e fora da faixa é
``E4004`` na posição da conversão (D-23).
"""

import pytest

from clite.interpreter.evaluator import Evaluator, RuntimeCliteError
from clite.parser.parser import Parser
from clite.semantic.checker import check_program
from clite.values import (
    CharValue,
    DefinedValue,
    FloatValue,
    IntValue,
    State,
)

# Amostras: constantes nomeadas (regra de números mágicos).
CHAR_CODE_A = 65
TRUNCATED = 3
OUT_OF_RANGE_ABOVE = 300
OUT_OF_RANGE_BELOW = -1
FIRST_OUT_OF_RANGE = 128
CHAR_ASCII_MIN = 0
CHAR_ASCII_MAX = 127
# Posição do tipo `char` (a conversão) em `int main() { char c; c = char(300); }`.
FIRST_LINE = 1
CONVERSION_COLUMN = 26
ERROR_CHAR_RANGE = "E4004"

# US2: caminho feliz — int trunca, int(char) dá o código, float(int), char(int).
CONVERSION_CASES: list[tuple[str, DefinedValue]] = [
    ("int(3.9)", IntValue(TRUNCATED)),
    ("int(-3.9)", IntValue(-TRUNCATED)),
    ("int('A')", IntValue(CHAR_CODE_A)),
    ("float(2)", FloatValue(2.0)),
    ("char(65)", CharValue("A")),
    ("char(66)", CharValue("B")),
]


def _evaluate(source: str) -> DefinedValue:
    """Avalia ``source`` (uma expressão) no estado vazio."""
    estado = State.initial([])
    return Evaluator().evaluate(Parser(source).parse(), estado)


def _run(body: str) -> State:
    """Checa e executa ``body`` dentro de ``main``."""
    program = Parser(f"int main() {{ {body} }}").parse_program()
    assert check_program(program) == []
    return Evaluator().run(program)


@pytest.mark.parametrize(("source", "expected"), CONVERSION_CASES)
def test_conversao_quando_operando_aceito(source: str, expected: DefinedValue) -> None:
    """Cada conversão aceita produz o valor esperado (US2, FR-003)."""
    assert _evaluate(source) == expected


@pytest.mark.parametrize("code", [OUT_OF_RANGE_ABOVE, OUT_OF_RANGE_BELOW, FIRST_OUT_OF_RANGE])
def test_char_quando_fora_da_faixa_gera_e4004(code: int) -> None:
    """``char(n)`` fora de ``[0, 127]`` é ``E4004`` na posição da conversão (US1)."""
    with pytest.raises(RuntimeCliteError) as error:
        _run(f"char c; c = char({code});")

    assert (error.value.code, error.value.line, error.value.column) == (
        ERROR_CHAR_RANGE,
        FIRST_LINE,
        CONVERSION_COLUMN,
    )


@pytest.mark.parametrize("code", [CHAR_ASCII_MIN, CHAR_ASCII_MAX])
def test_char_quando_na_borda_aceita(code: int) -> None:
    """``char(0)`` e ``char(127)`` são ASCII válidos (FR-002)."""
    estado = _run(f"char c; c = char({code});")

    assert estado.get("c") == CharValue(chr(code))
