# Tasks: Curto-circuito e operadores não associativos

**Input**: [spec.md](./spec.md), [plan.md](./plan.md) · **Ticket**: #22
**Pré-requisito**: `uv run pytest -q` verde na branch antes de começar.

<!--
  REGRA DO PROJETO: meta de 70 linhas; uma linha por task.
  Formato: [ID] [P?] [Story?] Descrição — arquivo — teste.
  [P] = pode rodar em paralelo (arquivos disjuntos).
-->

## Phase 1: Setup

- [X] T001 [Setup] Confirmar branch `feat/022-...` e base verde — `pyproject.toml` — `uv run pytest -q`

## Phase 2: Foundational

- [X] T002 [Core] Criar `FALSE_OR_DIVISION_OPERATOR_COLUMN = 13` junto às demais constantes de coluna — `tests/unit/interpreter/test_expression_eval.py` — `uv run pytest tests/unit/interpreter/test_expression_eval.py -q`

## Phase 3: User Story 1 — provar curto-circuito (P1)

- [X] T003 [P] [US1] Adicionar `("false || (1 / 0 == 0)", FALSE_OR_DIVISION_OPERATOR_COLUMN)` ao parametrize de `test_division_by_zero_raises_e4002_at_operator` — `tests/unit/interpreter/test_expression_eval.py` — `uv run pytest tests/unit/interpreter/test_expression_eval.py -q`
- [X] T004 [US1] Executar o teste; se falhar, corrigir o mínimo em `_logical` — `src/clite/interpreter/evaluator.py` — `uv run pytest tests/unit/interpreter/test_expression_eval.py -q`

## Phase 4: User Story 2 — provar não associativos (P2)

- [X] T005 [P] [US2] Adicionar `a <= b >= c` à lista do parametrize de `test_comparacoes_encadeadas_geram_erro` — `tests/unit/parser/test_expression.py` — `uv run pytest tests/unit/parser/test_expression.py -q`
- [X] T006 [US2] Executar o teste; se falhar, corrigir o mínimo em `parse_relational` — `src/clite/parser/parser.py` — `uv run pytest tests/unit/parser/test_expression.py -q`

## Phase 5: Polish

- [X] T007 [P] [QA] Rodar o gate completo — `Makefile` — `uv run ruff check .`, `uv run mypy src`, `uv run pytest`, `uv run python -m tools.magic_numbers src tests tools scripts`
- [X] T008 [P] [QA] Confirmar que nenhum arquivo de `src/` mudou sem necessidade — `git diff --stat main...HEAD`
- [X] T009 [P] [Docs] Confirmar que `docs/01` §5 e §8 não precisam mudar — `docs/01-linguagem-clite.md`

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T002 | T001 | T003 |
| T003 | T002 | T004 |
| T004 | T003 | T007–T009 |
| T005 | T001 | T006 |
| T006 | T005 | T007–T009 |
| T007–T009 | T004 e T006 | PR |

## Parallel Example

```text
# Arquivos disjuntos, podem rodar juntas:
T003  tests/unit/interpreter/test_expression_eval.py
T005  tests/unit/parser/test_expression.py
```

## Implementation Strategy

MVP = User Story 1 (T001–T004): o curto-circuito do `||` fica provado. US2
(T005–T006) fecha a cobertura dos encadeados. Como o código já existe, o esperado
é tudo verde sem tocar em `src/`; se um caso falhar, a correção mínima entra no
ticket. O gate e a checagem do diff fecham o PR.
