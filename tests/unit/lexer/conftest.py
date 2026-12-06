"""Estratégias e perfil compartilhados dos testes de propriedade (ticket 023).

O perfil do Hypothesis fixa o número de exemplos e desliga o deadline para não
flakear em CI lento (research R1-R2). As estratégias derivam lexemes das
tabelas oficiais do lexer (`OPERATORS`, `KEYWORDS`) em vez de duplicá-las
(research R3): a fonte da verdade continua sendo o código testado.
"""

import string

from hypothesis import settings
from hypothesis import strategies as st

from clite.lexer.keywords import KEYWORDS
from clite.lexer.operators import OPERATORS

PROPERTY_EXAMPLES = 50
MAX_LEXEMES_PER_SOURCE = 12
MAX_IDENTIFIER_LENGTH = 8
MAX_SAMPLED_NUMBER = 999
MAX_RANDOM_SOURCE_LENGTH = 200
MAX_SEPARATOR_CHOICES = 4
ASCII_PRINTABLE_MIN = 32
ASCII_PRINTABLE_MAX = 126
SINGLE_SPACE = " "
CHARACTER_QUOTE = "'"

PRINTABLE_RANGE = st.characters(
    min_codepoint=ASCII_PRINTABLE_MIN, max_codepoint=ASCII_PRINTABLE_MAX
)
WHITESPACE_OPTIONS = [" ", "\t", "\n"]

_identifiers = st.text(
    alphabet=string.ascii_letters + string.digits,
    min_size=1,
    max_size=MAX_IDENTIFIER_LENGTH,
).filter(lambda text: text[0].isalpha())
_integers = st.integers(min_value=0, max_value=MAX_SAMPLED_NUMBER).map(str)
_floats = st.tuples(_integers, _integers).map(lambda pair: f"{pair[0]}.{pair[1]}")
_char_literals = PRINTABLE_RANGE.filter(lambda char: char != CHARACTER_QUOTE).map(
    lambda char: f"{CHARACTER_QUOTE}{char}{CHARACTER_QUOTE}"
)

LEXEMES = st.one_of(
    _identifiers,
    st.sampled_from(sorted(KEYWORDS)),
    _integers,
    _floats,
    _char_literals,
    st.sampled_from(sorted(OPERATORS)),
)
SEPARATORS = st.sampled_from(WHITESPACE_OPTIONS)

# Configuração vale para todos os testes deste diretório; deve ficar antes da coleta.
settings.register_profile("clite-lexer", max_examples=PROPERTY_EXAMPLES, deadline=None)
settings.load_profile("clite-lexer")
