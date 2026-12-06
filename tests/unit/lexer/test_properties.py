"""Propriedades do lexer: separadores não mudam a classificação dos tokens."""

import string

from hypothesis import given
from hypothesis import strategies as st

from clite.lexer.lexer import tokenize
from clite.lexer.tags import Tag

WHITESPACE = st.sampled_from(["", " ", "\t", "\n"])
IDENTIFIER_SUFFIX = st.text(
    alphabet=string.ascii_letters + string.digits,
    min_size=1,
)
COMMENT_TEXT = st.text(alphabet=string.ascii_letters)


def _shape(source: str) -> list[tuple[Tag, str]]:
    return [(token.tag, token.lexeme) for token in tokenize(source)]


@given(left=WHITESPACE, middle=WHITESPACE, right=WHITESPACE)
def test_espacos_nao_alteram_sequencia_de_tokens(left: str, middle: str, right: str) -> None:
    spaced = f"a{left}<={middle}b{right}&&{left}c"
    assert _shape(spaced) == _shape("a<=b&&c")


@given(suffix=IDENTIFIER_SUFFIX)
def test_maior_casamento_nunca_separa_prefixo_reservado(suffix: str) -> None:
    lexeme = f"while{suffix}"
    assert _shape(lexeme) == [(Tag.IDENT, lexeme)]


@given(comment=COMMENT_TEXT)
def test_comentario_nao_altera_tokens_fora_dele(comment: str) -> None:
    assert _shape(f"a // {comment}\nb") == _shape("a b")
