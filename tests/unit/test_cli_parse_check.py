"""Contratos públicos da CLI parse/check (ticket #33)."""

import json
from pathlib import Path

from clite.__main__ import main
from clite.cli import EXIT_OK, EXIT_PROGRAM_ERROR

VALID = """
int main() {
    int total;
    total = 2 + 3;
}
"""


def write_program(tmp_path: Path, source: str = VALID) -> Path:
    path = tmp_path / "programa.clite"
    path.write_text(source, encoding="utf-8")
    return path


def test_parse_imprime_ast_legivel(tmp_path: Path, capsys) -> None:
    result = main(["parse", str(write_program(tmp_path))])

    captured = capsys.readouterr()
    assert result == EXIT_OK
    assert "Program" in captured.out
    assert "VarDecl" in captured.out
    assert "Assign" in captured.out
    assert "total" in captured.out
    assert captured.err == ""


def test_parse_json_eh_objeto_da_ast(tmp_path: Path, capsys) -> None:
    result = main(["parse", "--json", str(write_program(tmp_path))])

    captured = capsys.readouterr()
    document = json.loads(captured.out)
    assert result == EXIT_OK
    assert document["type"] == "Program"
    assert document["declarations"][0]["type"] == "VarDecl"
    assert captured.err == ""


def test_check_nao_executa_e_aceita_programa_valido(tmp_path: Path, capsys) -> None:
    result = main(["check", str(write_program(tmp_path))])

    captured = capsys.readouterr()
    assert result == EXIT_OK
    assert captured.out == ""
    assert captured.err == ""


def test_check_lista_erros_de_tipo(tmp_path: Path, capsys) -> None:
    path = write_program(tmp_path, "int main() { int total; total = true; }")

    result = main(["check", str(path)])

    captured = capsys.readouterr()
    assert result == EXIT_PROGRAM_ERROR
    assert "E3003" in captured.err
    assert "linha" in captured.err
    assert captured.out == ""


def test_check_json_tem_erros_estruturados(tmp_path: Path, capsys) -> None:
    path = write_program(tmp_path, "int main() { int total; total = true; }")

    result = main(["check", "--json", str(path)])

    captured = capsys.readouterr()
    document = json.loads(captured.out)
    assert result == EXIT_PROGRAM_ERROR
    assert document["ok"] is False
    assert document["errors"][0]["code"] == "E3003"
    assert captured.err == ""


def test_parse_invalido_nao_emite_traceback(tmp_path: Path, capsys) -> None:
    result = main(["parse", str(write_program(tmp_path, "int main() {"))])

    captured = capsys.readouterr()
    assert result == EXIT_PROGRAM_ERROR
    assert "E2001" in captured.err
    assert "Traceback" not in captured.err
