# ================================================= #
# TESTES - Parser de expressoes CLite
# Ticket 010
# ================================================= #

import pytest

from clite.ast.nodes import ArrayRef, Binary, Convert, IntLiteral, Unary, VarRef
from clite.parser.parser import Parser, ParserError

# ================================================= #
# Constantes utilizadas nos testes
# ================================================= #

VALOR_INTEIRO_ESPERADO = 2
# ================================================= #
# Precedencia dos operadores
# ================================================= #


def test_multiplicacao_antes_da_soma() -> None:
    expression = Parser("2 + 3 * 4").parse()

    assert isinstance(expression, Binary)
    assert expression.op == "+"

    assert isinstance(expression.left, IntLiteral)
    assert expression.left.value == VALOR_INTEIRO_ESPERADO

    assert isinstance(expression.right, Binary)
    assert expression.right.op == "*"


def test_parenteses_alteram_precedencia() -> None:
    expression = Parser("(2 + 3) * 4").parse()

    assert isinstance(expression, Binary)
    assert expression.op == "*"

    assert isinstance(expression.left, Binary)
    assert expression.left.op == "+"


# ================================================= #
# Associatividade a esquerda
# ================================================= #


def test_subtracao_associativa_esquerda() -> None:
    expression = Parser("10 - 3 - 2").parse()

    assert isinstance(expression, Binary)
    assert expression.op == "-"

    assert isinstance(expression.left, Binary)
    assert expression.left.op == "-"


# ================================================= #
# Comparacoes nao associativas
# ================================================= #


@pytest.mark.parametrize(
    "source",
    [
        "a < b < c",
        "a == b == c",
        "a <= b >= c",
    ],
)
def test_comparacoes_encadeadas_geram_erro(source: str) -> None:
    with pytest.raises(ParserError) as error:
        Parser(source).parse()

    assert error.value.code == "E2001"


# ================================================= #
# Operadores unarios
# ================================================= #


@pytest.mark.parametrize(
    ("source", "operator"),
    [
        ("-x", "-"),
        ("!ok", "!"),
    ],
)
def test_operadores_unarios(source: str, operator: str) -> None:
    expression = Parser(source).parse()

    assert isinstance(expression, Unary)
    assert expression.op == operator


# ================================================= #
# Conversao explicita
# ================================================= #


def test_conversao_tipo() -> None:
    expression = Parser("int(3.5)").parse()

    assert isinstance(expression, Convert)
    assert expression.target_type == "int"


# ================================================= #
# Referencia a arrays
# ================================================= #


def test_referencia_array() -> None:
    expression = Parser("v[i]").parse()

    assert isinstance(expression, ArrayRef)
    assert expression.name == "v"

    assert isinstance(expression.index, VarRef)
    assert expression.index.name == "i"
