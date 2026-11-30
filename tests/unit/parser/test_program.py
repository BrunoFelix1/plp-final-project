# ================================================= #
# TESTES - Parser de programas CLite
# Ticket 011 - Programa, declaracoes e comandos
# ================================================= #

import pytest

from clite.ast.nodes import (
    ArrayDecl,
    ArrayRef,
    Assign,
    Binary,
    Block,
    If,
    IntLiteral,
    Program,
    Skip,
    VarDecl,
    VarRef,
    While,
)
from clite.parser.parser import Parser, ParserError

# ================================================= #
# Programa minimo
# ================================================= #


def test_programa_minimo() -> None:
    program = Parser("int main() {}").parse_program()

    assert isinstance(program, Program)
    assert program.declarations == []
    assert program.commands == []


# ================================================= #
# Declaracoes de variaveis e arrays
# ================================================= #


def test_declaracoes_mistas() -> None:
    source = "int main() { int a, b[3]; float x; }"
    program = Parser(source).parse_program()

    assert [type(item) for item in program.declarations] == [
        VarDecl,
        ArrayDecl,
        VarDecl,
    ]

    first, second, third = program.declarations

    assert first.name == "a"
    assert second.name == "b"
    assert third.name == "x"
    assert second.type == "int"
    assert third.type == "float"


# ================================================= #
# Atribuicoes simples e com arrays
# ================================================= #


def test_atribuicoes() -> None:
    source = """
    int main() {
        int a, b[3];
        a = 10;
        b[0] = a + 1;
    }
    """

    program = Parser(source).parse_program()
    first, second = program.commands

    assert isinstance(first, Assign)
    assert isinstance(first.target, VarRef)
    assert first.target.name == "a"
    assert isinstance(first.source, IntLiteral)

    assert isinstance(second, Assign)
    assert isinstance(second.target, ArrayRef)
    assert second.target.name == "b"
    assert isinstance(second.source, Binary)
    assert second.source.op == "+"


# ================================================= #
# If / else pendente
# O else pertence ao if mais interno
# ================================================= #


def test_else_pertence_ao_if_interno() -> None:
    source = """
    int main() {
        if (a)
            if (b)
                x = 1;
            else
                x = 2;
    }
    """

    program = Parser(source).parse_program()
    outer_if = program.commands[0]

    assert isinstance(outer_if, If)
    assert outer_if.else_branch is None

    inner_if = outer_if.then

    assert isinstance(inner_if, If)
    assert isinstance(inner_if.then, Assign)
    assert isinstance(inner_if.else_branch, Assign)


# ================================================= #
# Blocos nao exigem ponto e virgula
# ================================================= #


def test_bloco_sem_ponto_e_virgula() -> None:
    source = """
    int main() {
        if (a) {
            x = 1;
        }
        x = 2;
    }
    """

    program = Parser(source).parse_program()
    first, second = program.commands

    assert isinstance(first, If)
    assert isinstance(first.then, Block)
    assert isinstance(second, Assign)


# ================================================= #
# Comando vazio
# ================================================= #


def test_comando_vazio() -> None:
    program = Parser("int main() { ; }").parse_program()

    assert isinstance(program.commands[0], Skip)


# ================================================= #
# While com bloco
# ================================================= #


def test_while_com_bloco() -> None:
    source = """
    int main() {
        while (a < 10) {
            a = a + 1;
        }
    }
    """

    program = Parser(source).parse_program()
    command = program.commands[0]

    assert isinstance(command, While)
    assert isinstance(command.test, Binary)
    assert command.test.op == "<"
    assert isinstance(command.body, Block)
    assert isinstance(command.body.commands[0], Assign)


# ================================================= #
# Erros de ponto e virgula
# ================================================= #


@pytest.mark.parametrize(
    "source",
    [
        "int main() { int a }",
        "int main() { int a; a = 10 }",
        "int main() { int a; a = 10 }",
    ],
)
def test_falta_ponto_e_virgula(source: str) -> None:
    with pytest.raises(ParserError) as error:
        Parser(source).parse_program()

    assert error.value.code == "E2001"


# ================================================= #
# Outros erros sintaticos
# ================================================= #


@pytest.mark.parametrize(
    "source",
    [
        "int main( { }",
        "int main() {",
        "int main() { int v[x]; }",
    ],
)
def test_programas_invalidos(source: str) -> None:
    with pytest.raises(ParserError) as error:
        Parser(source).parse_program()

    assert error.value.code == "E2001"
