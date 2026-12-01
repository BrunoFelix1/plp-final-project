# Tasks: Executor de comandos e laços (ticket 016)

**Input**: [spec.md](./spec.md) · [plan.md](./plan.md) · [data-model.md](./data-model.md) · [contracts/executor-api.md](./contracts/executor-api.md)
**Pré-requisito**: base verde antes de começar (T001). TDD: RED → GREEN → REFACTOR (T2).
**Commits**: só com a ordem "Faça commits semânticos na abertura de PR." (AGENTS.md §5.7).

## Phase 1: Setup

- [X] T001 [Setup] Confirmar branch `feat/016-...` sobre a `main` (com o 015) e base verde; guardar o nº de testes — `uv run ruff check .`, `uv run mypy src`, `uv run pytest -q`

## Phase 2: Foundational — tipo do valor e esqueleto

- [X] T002 [Core] RED: `type_of` para `Undef(t)` e para cada valor definido — `tests/unit/interpreter/test_statement_eval.py` — `uv run pytest tests/unit/interpreter/test_statement_eval.py -q`
- [X] T003 [Core] GREEN: `type_of(value) -> CliteType` (só linhas novas, T0) — `src/clite/values.py` — mesmo comando do T002
- [X] T004 [Core] Esqueleto de `Evaluator.run` e `execute` com `match`/`assert_never` (casos ainda pendentes) — `src/clite/interpreter/evaluator.py` — `uv run mypy src`

## Phase 3: User Story 1 — atribuição, sequência, bloco, skip (P1)

- [X] T005 [US1] RED: `x = 1; x = x + 2;` → 3; `float f; f = 1;` → `FloatValue(1.0)` e `f / 2.0` funciona; `int i; i = 'A';` → 65; programa vazio, `{ }` e `;` → estado inicial; `evaluator.py` não importa `clite.semantic` — `tests/unit/interpreter/test_statement_eval.py` — mesmo comando do T002
- [X] T006 [US1] GREEN: `run`, `Skip`, `Block`, `Assign` em `VarRef` com alargamento (R2) e `ArrayRef` → `E9000` — `src/clite/interpreter/evaluator.py` — mesmo comando

## Phase 4: User Story 2 — `if` e `while` (P1)

- [X] T007 [US2] RED: `if/else` com `x = 5` → `y = 1` e com `x = 1` → `y = 2`; `if` sem `else` falso não muda nada; soma 1..10 → `s = 55`, `i = 11`; `while` falso na entrada não executa; laço com 10 000 voltas termina — `tests/unit/interpreter/test_statement_eval.py` — mesmo comando
- [X] T008 [US2] GREEN: `If` (com `else_branch` opcional) e `While` iterativo (R1) — `src/clite/interpreter/evaluator.py` — mesmo comando

## Phase 5: User Story 3 — erros durante a execução (P2)

- [X] T009 [US3] RED: `while (x > 0) ;` com `x` undef → E4001 na posição de `x`; `1 / 0` no corpo do laço → E4002 no operador; `x = 7; x = 1 / 0;` → E4002 e `x` continua 7; atribuição a `v[0]` → E9000 — `tests/unit/interpreter/test_statement_eval.py` — mesmo comando
- [X] T010 [US3] GREEN: ajustar o que faltar para os erros subirem sem mudança e sem gravar antes de avaliar — `src/clite/interpreter/evaluator.py` — mesmo comando · sem código novo: os erros já sobem como exceção e `_assign` avalia antes de gravar (T006)

## Phase 6: Polish

- [X] T011 [Core] REFACTOR: métodos ≤ 20 linhas, constantes nomeadas, docstring com `M(c, σ)` e a equivalência do `while` — `src/clite/interpreter/evaluator.py` — testes + `uv run python -m tools.magic_numbers src tests tools scripts`
- [X] T012 [QA] Gates finais e quickstart — `uv run ruff check .`, `uv run ruff format --check src tests`, `uv run mypy src`, `uv run pytest -q`, `make magic` — todos verdes

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T002–T004 | T001 | T005–T010 |
| T006 | T005 | T008, T010 |
| T008 | T007 | T010 |
| T010 | T009 | T011 |
| T011 | T006, T008, T010 | T012 |

## Parallel Example

```text
# Um arquivo de código e um de teste: as fases andam em sequência (RED → GREEN).
T002 e T004 tocam arquivos diferentes e podem andar juntas.
```

## Implementation Strategy

MVP = Phase 2 + US1 (atribuição com alargamento). Depois US2 (controle de fluxo) e US3
(erros). Ao final, parar e pedir verificação + `make check`; commits e PR só com a ordem
do usuário, com `Closes #16`.
