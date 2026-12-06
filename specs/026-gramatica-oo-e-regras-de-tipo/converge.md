# Convergência — ticket #26

**Resultado:** convergido documentalmente · 2026-12-06

## Alterações

- `docs/02-extensao-oo.md`: EBNF completado com `Argumentos`, declaradores de
  campo, alvo de atribuição restrito e regras explícitas para `void`, retorno
  covariante e métodos não `void`.
- `docs/01-linguagem-clite.md` §12 já estava presente na base do #25 e foi
  preservado; ele mantém a promoção por ticket e não introduz produção na v1.
- `docs/05-decisoes.md` foi preservado: nenhuma decisão D-24 foi inventada.

## Verificações

| Comando | Resultado |
| --- | --- |
| `uv run pytest -m conformance -q` | 10 passed |
| `make check` | ruff, mypy e 476 passed |
| `make magic` | nenhum número mágico |
| `git diff --check` | sem erro |

Revisão humana de linguagem permanece aberta para o PR, conforme checklist.
