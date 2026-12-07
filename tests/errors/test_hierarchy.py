"""Hierarquias inválidas devem terminar com diagnóstico, inclusive pela CLI."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from clite.parser.parser import Parser
from clite.semantic.checker import check_program

PROGRAM_TIMEOUT_SECONDS = 5
ROOT = Path(__file__).resolve().parents[2]
CYCLIC_SOURCE = "class A extends B { int f() { return 1; } } class B extends A { } int main() { }"
UNKNOWN_SOURCE = "class A extends Ausente { } int main() { }"


@pytest.mark.parametrize("command", ["check", "run"])
@pytest.mark.parametrize("source", [CYCLIC_SOURCE, UNKNOWN_SOURCE])
def test_hierarquia_invalida_termina_com_codigo_e_posicao(
    command: str, source: str, tmp_path: Path
) -> None:
    path = tmp_path / "hierarquia.clite"
    path.write_text(source, encoding="utf-8")
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "src")
    environment["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [sys.executable, "-m", "clite", command, str(path)],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=PROGRAM_TIMEOUT_SECONDS,
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert "erro E3102 (linha 1, coluna 1)" in result.stderr
    assert "Traceback" not in result.stderr


def test_hierarquia_invalida_preserva_erro_independente_de_declaracao() -> None:
    source = "class A extends Ausente {} int main() { int n; int n; }"
    errors = check_program(Parser(source).parse_program())
    assert [error.code for error in errors] == ["E3102", "E3002"]
