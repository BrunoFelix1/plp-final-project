"""Guarda mínima contra testes que só comprovam sucesso vazio."""

from pathlib import Path

CONFORMANCE_TEST = Path(__file__).parents[1] / "conformance" / "test_v1_programs.py"
REQUIRED_OBSERVATION = "snapshot()"
REQUIRED_ASSERTION = "assert Evaluator().run(program).snapshot() == expected"


def test_conformance_declara_oraculo_de_estado() -> None:
    source = CONFORMANCE_TEST.read_text(encoding="utf-8")

    assert REQUIRED_OBSERVATION in source
    assert REQUIRED_ASSERTION in source
