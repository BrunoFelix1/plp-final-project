"""Casos observáveis do catálogo léxico de ``docs/06``."""

import pytest

from clite.lexer.lexer import Lexer, LexicalError
from clite.lexer.tags import Tag

SECOND_LINE = 2
IDENTIFIER_COLUMN = 1
OPERATOR_COLUMN = 2
SECOND_OPERATOR_COLUMN = 4


def _tokens(source: str) -> list[tuple[Tag, str, int, int]]:
    lexer = Lexer(source)
    result: list[tuple[Tag, str, int, int]] = []
    while True:
        token = lexer.scan()
        if token.tag is Tag.EOF:
            return result
        result.append((token.tag, token.lexeme, token.line, token.column))


def test_maior_casamento_preserva_identificador_com_prefixo_reservado() -> None:
    assert _tokens("whilea") == [(Tag.IDENT, "whilea", 1, IDENTIFIER_COLUMN)]


def test_operador_composto_tem_lexema_e_posicao_exatos() -> None:
    assert _tokens("a<=b") == [
        (Tag.IDENT, "a", 1, IDENTIFIER_COLUMN),
        (Tag.LESS_EQUAL, "<=", 1, OPERATOR_COLUMN),
        (Tag.IDENT, "b", 1, SECOND_OPERATOR_COLUMN),
    ]


def test_comentario_remove_somente_o_trecho_ate_a_nova_linha() -> None:
    assert _tokens("a // ignorado\nb") == [
        (Tag.IDENT, "a", 1, IDENTIFIER_COLUMN),
        (Tag.IDENT, "b", SECOND_LINE, IDENTIFIER_COLUMN),
    ]


@pytest.mark.parametrize("source", ["5.", ".5", "1.2.3", "''", "'ab'"])
def test_lexemas_malformados_produzem_diagnostico(source: str) -> None:
    with pytest.raises(LexicalError) as error:
        _tokens(source)

    assert error.value.code == "E1001"
    assert error.value.line == 1
    assert error.value.column >= IDENTIFIER_COLUMN
    assert str(error.value).startswith("erro E1001 (linha 1, coluna ")
