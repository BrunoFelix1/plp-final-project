# Convergência — feat: 033 - cli-parse-e-check-legiveis

**Ticket:** #33 — implementação concluída sem suporte OO ou mudança de gramática.

## Resultado

- `clite parse` mostra a AST v1 com indentação, campos e posições.
- `clite check` executa somente lexer/parser/checker e lista diagnósticos.
- `--json` produz AST ou documentos estruturados de sucesso/erro.
- Erros léxicos, sintáticos e semânticos retornam 1 sem traceback.
- `docs/01` documenta os nomes e o contrato da representação.

## Evidência

| Comando | Resultado |
| --- | --- |
| `uv run pytest tests/unit/test_cli_parse_check.py -q` | 6 passed |
| `uv run pytest -m conformance -q` | 10 passed |
| `make check` | 482 passed; lint e mypy sem erros |

**Arquivos principais:** `src/clite/ast/printer.py`, `src/clite/cli.py`, testes
da CLI e `docs/01-linguagem-clite.md`.
