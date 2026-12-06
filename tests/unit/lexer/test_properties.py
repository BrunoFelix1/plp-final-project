"""Testes de propriedade do lexer com Hypothesis (tickets 023 e 039).

As propriedades cobrem separadores, comentários, maior casamento, robustez para
ASCII imprimível e preservação dos operadores compostos.
"""

import itertools
import string

from hypothesis import given
from hypothesis import strategies as st

from clite.errors import LexicalError
from clite.lexer.lexer import INITIAL_COLUMN, INITIAL_LINE, tokenize
from clite.lexer.operators import OPERATORS
from clite.lexer.tags import Tag
from conftest import (
    LEXEMES,
    MAX_LEXEMES_PER_SOURCE,
    MAX_RANDOM_SOURCE_LENGTH,
    MAX_SEPARATOR_CHOICES,
    PRINTABLE_RANGE,
    SEPARATORS,
    SINGLE_SPACE,
)

WHITESPACE = st.sampled_from(["", " ", "\t", "\n"])
IDENTIFIER_SUFFIX = st.text(
    alphabet=string.ascii_letters + string.digits,
    min_size=1,
)
COMMENT_TEXT = st.text(alphabet=string.ascii_letters)

SAFE_PREFIXES = ["", "x", "1", "int ", "'a' ", "3.14 ", "("]
SAFE_SUFFIXES = ["", "y", "1", " y", " z", ";", ")"]
COMPOSITE_OPERATORS = {
    lexeme: tag for lexeme, tag in OPERATORS.items() if len(lexeme) > 1
}


def _shape(source: str) -> list[tuple[Tag, str]]:
    return [(token.tag, token.lexeme) for token in tokenize(source)]


def tags_of(source: str) -> list[Tag]:
    """Devolve a sequência de tags do fonte, sem o EOF."""
    return [tag for tag, _ in _shape(source)]


def join_with_separators(lexemes: list[str], separator_choices: list[str]) -> str:
    """Junta lexemes intercalando separadores sorteados entre cada par."""
    gaps = itertools.cycle(separator_choices)
    parts: list[str] = []
    for index, lexeme in enumerate(lexemes):
        if index > 0:
            parts.append(next(gaps))
        parts.append(lexeme)
    return "".join(parts)


@given(left=WHITESPACE, middle=WHITESPACE, right=WHITESPACE)
def test_espacos_nao_alteram_sequencia_de_tokens(
    left: str, middle: str, right: str
) -> None:
    spaced = f"a{left}<={middle}b{right}&&{left}c"
    assert _shape(spaced) == _shape("a<=b&&c")


@given(suffix=IDENTIFIER_SUFFIX)
def test_maior_casamento_nunca_separa_prefixo_reservado(suffix: str) -> None:
    lexeme = f"while{suffix}"
    assert _shape(lexeme) == [(Tag.IDENT, lexeme)]


@given(comment=COMMENT_TEXT)
def test_comentario_nao_altera_tokens_fora_dele(comment: str) -> None:
    assert _shape(f"a // {comment}\nb") == _shape("a b")


@given(
    lexemes=st.lists(LEXEMES, max_size=MAX_LEXEMES_PER_SOURCE),
    separator_choices=st.lists(
        SEPARATORS, min_size=1, max_size=MAX_SEPARATOR_CHOICES
    ),
)
def test_espaco_nao_muda_tags_quando_separadores_variam(
    lexemes: list[str], separator_choices: list[str]
) -> None:
    """A mesma lista de lexemes com espaçamentos diferentes tem as mesmas tags."""
    baseline = tags_of(SINGLE_SPACE.join(lexemes))
    variant = join_with_separators(lexemes, separator_choices)
    assert tags_of(variant) == baseline


@given(st.text(alphabet=PRINTABLE_RANGE, max_size=MAX_RANDOM_SOURCE_LENGTH))
def test_robustez_quando_ascii_imprimivel_aleatorio(source: str) -> None:
    """Qualquer ASCII imprimível só gera tokens ou LexicalError E1xxx."""
    try:
        tokenize(source)
    except LexicalError as error:
        assert error.code.startswith("E1")
        assert error.line >= INITIAL_LINE
        assert error.column >= INITIAL_COLUMN


@given(
    lexeme=st.sampled_from(sorted(COMPOSITE_OPERATORS)),
    prefix=st.sampled_from(SAFE_PREFIXES),
    suffix=st.sampled_from(SAFE_SUFFIXES),
)
def test_munch_quando_operador_composto_em_contexto(
    lexeme: str, prefix: str, suffix: str
) -> None:
    """O operador composto aparece inteiro, nunca dividido em dois."""
    tokens = tokenize(f"{prefix}{lexeme}{suffix}")
    found = [(token.lexeme, token.tag) for token in tokens]
    assert (lexeme, COMPOSITE_OPERATORS[lexeme]) in found
