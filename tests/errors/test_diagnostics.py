"""Diagnósticos observáveis por fase, com posição e mensagem."""

import pytest

from clite.interpreter.evaluator import Evaluator, RuntimeCliteError
from clite.lexer.lexer import Lexer, LexicalError
from clite.parser.parser import Parser, ParserError
from clite.semantic.checker import ProgramChecker

FIRST_LINE = 1
ERROR_COLUMN = 3
UNDECLARED_LINE = 2
UNDECLARED_COLUMN = 3
MISSING_SEMICOLON_LINE = 4
MISSING_SEMICOLON_COLUMN = 1


def test_erro_lexico_informa_codigo_posicao_e_mensagem() -> None:
    lexer = Lexer("a & b")
    lexer.scan()

    with pytest.raises(LexicalError) as error:
        lexer.scan()

    assert (error.value.code, error.value.line, error.value.column) == (
        "E1002",
        FIRST_LINE,
        ERROR_COLUMN,
    )
    assert "isolado" in str(error.value)


def test_erro_sintatico_informa_codigo_posicao_e_token() -> None:
    source = "int main() {\n    int x;\n    x = 1\n}"

    with pytest.raises(ParserError) as error:
        Parser(source).parse_program()

    assert (error.value.code, error.value.line, error.value.column) == (
        "E2001",
        MISSING_SEMICOLON_LINE,
        MISSING_SEMICOLON_COLUMN,
    )
    assert "RBRACE" in str(error.value)


def test_erro_semantico_informa_codigo_posicao_e_mensagem() -> None:
    source = "int main() {\n  ausente = 1;\n}"
    errors = ProgramChecker().check_program(Parser(source).parse_program())

    assert len(errors) == 1
    assert (errors[0].code, errors[0].line, errors[0].column) == (
        "E3001",
        UNDECLARED_LINE,
        UNDECLARED_COLUMN,
    )
    assert "não declarada" in str(errors[0])


def test_erro_de_execucao_informa_codigo_posicao_e_mensagem() -> None:
    source = "int main() { int x; x = 1 / 0; }"
    program = Parser(source).parse_program()

    with pytest.raises(RuntimeCliteError) as error:
        Evaluator().run(program)

    assert error.value.code == "E4002"
    assert error.value.line == FIRST_LINE
    assert error.value.column == source.index("/") + 1
    assert "divisão por zero" in str(error.value)
