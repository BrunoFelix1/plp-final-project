# Convergência — feat: 028

## Resultado
Implementação pronta, sem checagem de expressões OO ou execução.

## Evidências
- `ClassTable` coleta classes em duas passagens e valida E3101–E3104.
- `ClassInfo`/`MethodInfo` são congelados; mapas e listas públicas são defensivos.
- `ProgramChecker` coleta `Program.classes`; a AST e o fluxo lexer → parser → AST → semantic permanecem separados.
- `docs/01` §6 documenta somente os nós OO presentes em `nodes.py`.

## Verificações
| Comando | Resultado |
| --- | --- |
| `uv run pytest tests/unit/semantic/test_class_table.py -q` | 5 passed |
| `uv run pytest -m conformance -q` | 10 passed |
| `make check` | ruff, mypy e 491 testes passaram |
| `make magic` | nenhum número mágico |
| `git diff --check` | sem problemas |

## Pendências humanas
Revisar a API pública da tabela e confirmar o posicionamento do cartão #28 antes do PR.
