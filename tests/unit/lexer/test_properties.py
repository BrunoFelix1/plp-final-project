"""Testes de propriedade do lexer com Hypothesis (ticket 023).

Em vez de exemplos isolados, invariantes do reconhecimento de tokens são
verificadas em entradas geradas: espaçamento não muda tags, ASCII imprimível
só produz token ou E1xxx, e o maior casamento mantém os compostos inteiros
(Compiladores §3.4 e §3.6; Tucker e Noonan §3.2.3).
"""

import itertools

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

# Contextos que não fundem com o operador nem provocam erro colateral.
SAFE_PREFIXES = ["", "x", "1", "int ", "'a' ", "3.14 ", "("]
SAFE_SUFFIXES = ["", "y", "1", " y", " z", ";", ")"]

COMPOSITE_OPERATORS = {lexeme: tag for lexeme, tag in OPERATORS.items() if len(lexeme) > 1}


def tags_of(source: str) -> list[Tag]:
    """Devolve a sequência de tags do fonte, sem o EOF."""
    return [token.tag for token in tokenize(source)]


def join_with_separators(lexemes: list[str], separator_choices: list[str]) -> str:
    """Junta os lexemes intercalando separadores sorteados entre cada par."""
    gaps = itertools.cycle(separator_choices)
    parts: list[str] = []
    for index, lexeme in enumerate(lexemes):
        if index > 0:
            parts.append(next(gaps))
        parts.append(lexeme)
    return "".join(parts)


@given(
    lexemes=st.lists(LEXEMES, max_size=MAX_LEXEMES_PER_SOURCE),
    separator_choices=st.lists(SEPARATORS, min_size=1, max_size=MAX_SEPARATOR_CHOICES),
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
def test_munch_quando_operador_composto_em_contexto(lexeme: str, prefix: str, suffix: str) -> None:
    """O operador composto aparece inteiro, nunca dividido em dois de um caractere."""
    tokens = tokenize(f"{prefix}{lexeme}{suffix}")
    found = [(token.lexeme, token.tag) for token in tokens]
    assert (lexeme, COMPOSITE_OPERATORS[lexeme]) in found
