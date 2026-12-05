# Quickstart: Propriedades do lexer

Pré-requisito: `uv sync` (Hypothesis já no grupo dev).

| Passo | Comando | Resultado esperado |
| --- | --- | --- |
| 1. Propriedades | `uv run pytest tests/unit/lexer/test_properties.py -q` | 3 passed em < 5 s |
| 2. Medir tempo | `uv run pytest tests/unit/lexer/test_properties.py -q --durations=0` | durações somando < 5 s |
| 3. Suíte do lexer | `uv run pytest tests/unit/lexer -q` | testes antigos continuam verdes |
| 4. Qualidade completa | `make check` (no Windows: ruff check, ruff format --check, mypy src, pytest) | tudo verde |

O que verificar em cada propriedade:

- **Espaço**: mesma lista de lexemes com separadores diferentes → mesma
  sequência de tags.
- **Robustez**: qualquer ASCII imprimível → tokens ou `LexicalError` `E1xxx`;
  nunca outra exceção Python.
- **Munch**: cada composto (`<=`, `>=`, `==`, `!=`, `&&`, `||`) aparece inteiro
  no token stream, mesmo com contexto.

Se uma propriedade falhar: o Hypothesis imprime o menor contraexemplo.
Investigar antes de ajustar o teste; bug real no lexer → ticket `fix:`.
