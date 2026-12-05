"""Erros diagnósticos do interpretador, com código e posição no fonte.

Faixas reservadas: E1xxx léxico, E2xxx sintático, E3xxx semântico/tipos,
E4xxx execução (docs/03 §5). Erro é dado estruturado (código, linha, coluna,
mensagem); o texto ``erro E<NNNN> (linha L, coluna C): texto`` é só a sua
renderização, igual em todas as fases (Compiladores §4.1).
"""

# Códigos padrão das fases que têm um único código de uso geral.
LEXICAL_ERROR_CODE = "E1001"
SYNTAX_ERROR_CODE = "E2001"


class CliteError(Exception):
    """Raiz dos erros de programa: tudo que a CLI mostra sem stack trace."""

    def __init__(self, line: int, column: int, message: str, code: str) -> None:
        self.code = code
        self.line = line
        self.column = column
        self.message = message
        super().__init__(f"erro {code} (linha {line}, coluna {column}): {message}")


class LexicalError(CliteError):
    """Erro léxico (E1xxx); o lexer para no primeiro (D-12)."""

    def __init__(
        self, line: int, column: int, message: str, code: str = LEXICAL_ERROR_CODE
    ) -> None:
        super().__init__(line, column, message, code)


class ParserError(CliteError):
    """Erro sintático (E2xxx); o parser acumula até ``max_errors`` (D-22)."""

    def __init__(self, line: int, column: int, message: str, code: str = SYNTAX_ERROR_CODE) -> None:
        super().__init__(line, column, message, code)


class SemanticError(CliteError):
    """Erro semântico/de tipos (E3xxx); o checker acumula todos (D-12)."""


class RuntimeCliteError(CliteError):
    """Erro de execução (E4xxx); a execução para no primeiro (D-12)."""
