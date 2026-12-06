"""Conformidade v1: programas reais precisam produzir o estado esperado."""

import signal
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest

from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.semantic.checker import ProgramChecker
from clite.values import ArrayValue, IntValue

PROGRAMS = Path(__file__).parent / "programs"
PROGRAM_TIMEOUT_SECONDS = 5
ARITHMETIC_RESULT = -3
LOOP_FINAL_INDEX = 6
LOOP_SUM = 15
ARRAY_SECOND_VALUE = 2
ARRAY_SUM = 3


@contextmanager
def _program_timeout() -> Iterator[None]:
    alarm_signal = getattr(signal, "SIGALRM", None)
    if alarm_signal is None:
        yield
        return

    previous_handler = signal.getsignal(alarm_signal)

    def timeout_handler(_signum: int, _frame: object) -> None:
        raise TimeoutError("programa de conformidade excedeu o timeout")

    signal.signal(alarm_signal, timeout_handler)
    signal.alarm(PROGRAM_TIMEOUT_SECONDS)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(alarm_signal, previous_handler)


@pytest.mark.conformance
@pytest.mark.parametrize(
    ("program_name", "expected"),
    [
        ("aritmetica.clite", {"resultado": IntValue(ARITHMETIC_RESULT)}),
        (
            "controle_fluxo.clite",
            {"i": IntValue(LOOP_FINAL_INDEX), "soma": IntValue(LOOP_SUM)},
        ),
        (
            "arrays.clite",
            {
                "valores": ArrayValue("int", (IntValue(1), IntValue(ARRAY_SECOND_VALUE))),
                "soma": IntValue(ARRAY_SUM),
            },
        ),
    ],
)
def test_programa_valido_produz_estado_observavel(
    program_name: str, expected: dict[str, object]
) -> None:
    source = (PROGRAMS / program_name).read_text(encoding="utf-8")
    program = Parser(source).parse_program()

    with _program_timeout():
        assert ProgramChecker().check_program(program) == []
        assert Evaluator().run(program).snapshot() == expected
