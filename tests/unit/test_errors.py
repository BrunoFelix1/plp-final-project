"""Testes de erros diagnósticos e recuperação (ticket 019).

Compiladores §4.1 e §4.4: erro é dado estruturado (código, linha, coluna,
mensagem) e o parser pode se recuperar para relatar mais de um erro.
"""

from pathlib import Path

import pytest

from clite import cli
from clite.__main__ import main
from clite.cli import EXIT_OK, EXIT_PROGRAM_ERROR, EXIT_USAGE_ERROR
from clite.errors import (
    CliteError,
    LexicalError,
    ParserError,
    RuntimeCliteError,
    SemanticError,
)
from clite.interpreter.evaluator import Evaluator
from clite.lexer.lexer import tokenize
from clite.parser.parser import Parser
from clite.semantic.checker import check_program

# Amostras: constantes nomeadas (regra de números mágicos).
SAMPLE_LINE = 4
SAMPLE_COLUMN = 9
SAMPLE_MESSAGE = "variável 'x' não declarada"
SEMANTIC_CODE = "E3001"
RUNTIME_CODE = "E4002"
FORMAT_PREFIX = "erro "
LEXICAL_RANGE = "E1"
SYNTAX_RANGE = "E2"
TYPE_RANGE = "E3"
RUNTIME_RANGE = "E4"
FORMATTED_SEMANTIC = "erro E3001 (linha 4, coluna 9): variável 'x' não declarada"

# Dois comandos sem ``;``: erros em ``x = 2`` (linha 4) e em ``}`` (linha 5).
TWO_MISSING_SEMICOLONS = "int main() {\n  int x;\n  x = 1\n  x = 2\n}\n"
TWO_MISSING_PRINT_SEMICOLONS = "int main() {\n  int x;\n  print(1)\n  print(2)\n}\n"
THREE_MISSING_SEMICOLONS = "int main() {\n  int x;\n  x = 1\n  x = 2\n  x = 3\n}\n"
FIRST_ERROR_LINE = 4
SECOND_ERROR_LINE = 5
VALID_PROGRAM = "int main() { int x; x = 1; }\n"
LEXICAL_PROGRAM = "int main() { @ }\n"
LEXICAL_AFTER_SYNTAX = "int main() {\n  int x;\n  x = 1\n  x = 2 @\n}\n"
ORPHAN_ELSE = "int main() { else else else"
OPEN_ASSIGNMENT = "int main() { int x; x ="
NOT_IMPLEMENTED = "E9000"
STACK_TRACE = "Traceback"
ERROR_LINE_COUNT_ONE = 1
ERROR_LINE_COUNT_TWO = 2
MANY_ERRORS = 10
INVALID_MAX_ERRORS = "0"
INVALID_UTF8 = "é".encode("latin-1")  # byte solto: inválido em UTF-8


def _program(body: str, declarations: str = "") -> str:
    return f"int main() {{ {declarations} {body} }}"


def _make_errors() -> list[CliteError]:
    return [
        LexicalError(SAMPLE_LINE, SAMPLE_COLUMN, SAMPLE_MESSAGE),
        ParserError(SAMPLE_LINE, SAMPLE_COLUMN, SAMPLE_MESSAGE),
        SemanticError(SAMPLE_LINE, SAMPLE_COLUMN, SAMPLE_MESSAGE, SEMANTIC_CODE),
        RuntimeCliteError(SAMPLE_LINE, SAMPLE_COLUMN, SAMPLE_MESSAGE, RUNTIME_CODE),
    ]


# ---------------------------------------------------------------- formato


def test_formato_unico_da_mensagem() -> None:
    error = SemanticError(SAMPLE_LINE, SAMPLE_COLUMN, SAMPLE_MESSAGE, SEMANTIC_CODE)
    assert str(error) == FORMATTED_SEMANTIC


@pytest.mark.parametrize("error", _make_errors())
def test_formato_toda_subclasse_e_clite_error(error: CliteError) -> None:
    assert isinstance(error, CliteError)
    assert (error.line, error.column) == (SAMPLE_LINE, SAMPLE_COLUMN)
    assert error.message == SAMPLE_MESSAGE
    expected = f"erro {error.code} (linha {SAMPLE_LINE}, coluna {SAMPLE_COLUMN}): "
    assert str(error) == expected + SAMPLE_MESSAGE


def test_formato_faixa_de_codigo_por_subclasse() -> None:
    lexical, syntax, semantic, runtime = _make_errors()
    assert lexical.code.startswith(LEXICAL_RANGE)
    assert syntax.code.startswith(SYNTAX_RANGE)
    assert semantic.code.startswith(TYPE_RANGE)
    assert runtime.code.startswith(RUNTIME_RANGE)


# ------------------------------------------------- código real por fase


def test_formato_erro_real_de_cada_fase() -> None:
    with pytest.raises(LexicalError) as lexical:
        tokenize("@")
    with pytest.raises(ParserError) as syntax:
        Parser(_program("x = 1", "int x;")).parse_program()
    program = Parser(_program("y = 1;")).parse_program()
    semantic = check_program(program)[0]
    divide = Parser(_program("x = 1 / 0;", "int x;")).parse_program()
    with pytest.raises(RuntimeCliteError) as runtime:
        Evaluator().run(divide)
    by_range = [
        (lexical.value, LEXICAL_RANGE),
        (syntax.value, SYNTAX_RANGE),
        (semantic, TYPE_RANGE),
        (runtime.value, RUNTIME_RANGE),
    ]
    for error, prefix in by_range:
        assert isinstance(error, CliteError)
        assert error.code.startswith(prefix)
        assert str(error).startswith(f"{FORMAT_PREFIX}{error.code} (linha ")


# --------------------------------------------------------------------- CLI


def _run_cli(
    args: list[str], source: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> tuple[int, str, str]:
    program = tmp_path / "programa.clite"
    program.write_text(source, encoding="utf-8")
    code = main([args[0], str(program), *args[1:]])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_cli_erro_lexico_sem_stack_trace(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, err = _run_cli(["tokens"], LEXICAL_PROGRAM, tmp_path, capsys)
    assert code == EXIT_PROGRAM_ERROR
    assert out == ""
    assert err.startswith("erro E1001 (linha ")
    assert STACK_TRACE not in err
    assert len(err.splitlines()) == ERROR_LINE_COUNT_ONE


@pytest.mark.parametrize("command", ["parse", "check", "run"])
def test_cli_erro_sintatico_sai_com_um(
    command: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, err = _run_cli([command], TWO_MISSING_SEMICOLONS, tmp_path, capsys)
    assert code == EXIT_PROGRAM_ERROR
    assert out == ""
    assert err.startswith("erro E2001 (linha ")
    assert STACK_TRACE not in err
    assert len(err.splitlines()) == ERROR_LINE_COUNT_ONE


def test_cli_parse_programa_valido_exibe_ast(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, err = _run_cli(["parse"], VALID_PROGRAM, tmp_path, capsys)
    assert code == EXIT_OK
    assert "Program" in out
    assert err == ""


def test_cli_erro_de_fase_que_escapa_vira_formato_unico(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: Path) -> int:
        raise RuntimeCliteError(SAMPLE_LINE, SAMPLE_COLUMN, SAMPLE_MESSAGE, RUNTIME_CODE)

    monkeypatch.setattr(cli, "run_tokens", fail)
    code, _, err = _run_cli(["tokens"], VALID_PROGRAM, tmp_path, capsys)
    assert code == EXIT_PROGRAM_ERROR
    assert err.strip() == "erro E4002 (linha 4, coluna 9): variável 'x' não declarada"


@pytest.mark.parametrize("command", ["parse", "check", "run"])
def test_cli_max_errors_relata_varios_erros(
    command: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = [command, "--max-errors", str(ERROR_LINE_COUNT_TWO)]
    code, out, err = _run_cli(args, TWO_MISSING_SEMICOLONS, tmp_path, capsys)
    lines = err.splitlines()
    assert code == EXIT_PROGRAM_ERROR
    assert out == ""
    assert len(lines) == ERROR_LINE_COUNT_TWO
    assert f"(linha {FIRST_ERROR_LINE}," in lines[0]
    assert f"(linha {SECOND_ERROR_LINE}," in lines[1]


@pytest.mark.parametrize("command", ["parse", "check", "run"])
def test_cli_recuperacao_em_print_nao_executa_programa(
    command: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = [command, "--max-errors", str(ERROR_LINE_COUNT_TWO)]
    if command == "run":
        args.append("--dump-state")
    code, out, err = _run_cli(args, TWO_MISSING_PRINT_SEMICOLONS, tmp_path, capsys)
    lines = err.splitlines()
    assert code == EXIT_PROGRAM_ERROR
    assert out == ""
    assert len(lines) == ERROR_LINE_COUNT_TWO
    assert f"(linha {FIRST_ERROR_LINE}," in lines[0]
    assert f"(linha {SECOND_ERROR_LINE}," in lines[1]
    assert STACK_TRACE not in err


def test_cli_run_preserva_dump_state_com_max_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ["run", "--dump-state", "--max-errors", str(ERROR_LINE_COUNT_TWO)]
    source = _program("x = 1; print(x);", "int x;")
    code, out, err = _run_cli(args, source, tmp_path, capsys)
    assert code == EXIT_OK
    assert out == "1\nx: int = 1\n"
    assert err == ""


def test_cli_max_errors_invalido_e_erro_de_uso(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        _run_cli(["parse", "--max-errors", INVALID_MAX_ERRORS], VALID_PROGRAM, tmp_path, capsys)
    assert exit_info.value.code == EXIT_USAGE_ERROR


@pytest.mark.parametrize("value", ["abc", "-1"])
def test_cli_max_errors_nao_inteiro_ou_negativo_e_erro_de_uso(
    value: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        _run_cli(["parse", "--max-errors", value], VALID_PROGRAM, tmp_path, capsys)
    assert exit_info.value.code == EXIT_USAGE_ERROR


def test_cli_erro_lexico_depois_de_erro_sintatico_mostra_os_dois(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ["parse", "--max-errors", str(MANY_ERRORS)]
    code, out, err = _run_cli(args, LEXICAL_AFTER_SYNTAX, tmp_path, capsys)
    lines = err.splitlines()
    assert code == EXIT_PROGRAM_ERROR
    assert out == ""
    assert len(lines) == ERROR_LINE_COUNT_TWO
    assert lines[0].startswith("erro E2001 (linha ")
    assert lines[1].startswith("erro E1001 (linha ")


def test_cli_arquivo_ilegivel_e_erro_de_uso_sem_stack_trace(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    program = tmp_path / "programa.clite"
    program.write_bytes(INVALID_UTF8)
    code = main(["parse", str(program)])
    err = capsys.readouterr().err
    assert code == EXIT_USAGE_ERROR
    assert "não foi possível ler" in err
    assert STACK_TRACE not in err


# ------------------------------------------------------------- recuperação


def _collect(source: str, max_errors: int) -> list[ParserError]:
    parser = Parser(source, max_errors=max_errors)
    with pytest.raises(ParserError) as first:
        parser.parse_program()
    assert first.value is parser.errors[0]
    return parser.errors


def test_recuperacao_padrao_para_no_primeiro_erro() -> None:
    parser = Parser(TWO_MISSING_SEMICOLONS)
    with pytest.raises(ParserError) as first:
        parser.parse_program()
    assert first.value.line == FIRST_ERROR_LINE
    assert len(parser.errors) == ERROR_LINE_COUNT_ONE


def test_recuperacao_relata_dois_erros_em_ordem() -> None:
    errors = _collect(TWO_MISSING_SEMICOLONS, ERROR_LINE_COUNT_TWO)
    assert [error.line for error in errors] == [FIRST_ERROR_LINE, SECOND_ERROR_LINE]


def test_recuperacao_respeita_o_limite() -> None:
    errors = _collect(THREE_MISSING_SEMICOLONS, ERROR_LINE_COUNT_TWO)
    assert len(errors) == ERROR_LINE_COUNT_TWO


def test_recuperacao_orfao_termina_sem_laco() -> None:
    errors = _collect(ORPHAN_ELSE, MANY_ERRORS)
    positions = [(error.line, error.column) for error in errors]
    assert len(positions) == len(set(positions))
    assert len(errors) < MANY_ERRORS


def test_recuperacao_erro_no_eof_nao_duplica() -> None:
    errors = _collect(OPEN_ASSIGNMENT, MANY_ERRORS)
    assert len(errors) == ERROR_LINE_COUNT_ONE


def test_recuperacao_erro_lexico_aborta_e_propaga() -> None:
    parser = Parser(LEXICAL_AFTER_SYNTAX, max_errors=MANY_ERRORS)
    with pytest.raises(LexicalError):
        parser.parse_program()
    assert len(parser.errors) == ERROR_LINE_COUNT_ONE
