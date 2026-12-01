# Tasks: Arrays: declaração, acesso e limites (ticket 018)

**Input**: [spec.md](spec.md) · [plan.md](plan.md) · [data-model.md](data-model.md) · [contracts/array-runtime-api.md](contracts/array-runtime-api.md)
**Pré-requisito**: branch `feat/018-...` sobre a `main` (com 016) e `make check` verde (T001).
**TDD**: RED → GREEN → REFACTOR (constituição T2). Commits só com a ordem do usuário (§5.7).

## Phase 1: Setup

- [X] T001 [Setup] Confirmar branch, working tree limpo e base verde; guardar o total de testes — repositório — `git status`, `uv run pytest -q`
- [X] T002 [P] [Docs] Registrar D-21 (tamanho 0 = array vazio, todo acesso `E4003`) — `docs/05-decisoes.md` — `uv run pytest -q`

## Phase 2: Foundational — valor de array no estado

- [X] T003 [Core] RED: `ArrayValue` frozen com `element_type`/`elements`/`size`, `type_of` e `State.initial` alocando `Undef(t)`; snapshot imutável — `tests/unit/interpreter/test_arrays.py` — `uv run pytest tests/unit/interpreter/test_arrays.py -q`
- [X] T004 [Core] GREEN: implementar `ArrayValue`, incluir `ArrayDecl` em `State.initial` e `type_of` — `src/clite/values.py` — mesmo comando do T003

## Phase 3: User Story 1 (P1) — declarar, ler e escrever

**Independent Test**: `uv run pytest tests/unit/interpreter/test_arrays.py -q`

- [X] T005 [US1] RED: `int v[10];` com dez `undef`, declaração mista `int a, b[3];`, arrays `char`/`float`/`bool`, `v[0] = 1; x = v[0];`, `float f[2]; f[0] = 1;` → `FloatValue(1.0)` — `tests/unit/interpreter/test_arrays.py` — `uv run pytest tests/unit/interpreter/test_arrays.py -q`
- [X] T006 [US1] RED: `int v[n];` e `int v[];` → `ParserError` `E2001` — `tests/unit/parser/test_program.py` — `uv run pytest tests/unit/parser/test_program.py -q`
- [X] T007 [US1] GREEN: implementar leitura/escrita de `ArrayRef` no `Evaluator` (índice antes da fonte, `_widen` pelo tipo do elemento), removendo o `E9000` de arrays — `src/clite/interpreter/evaluator.py` — `uv run pytest tests/unit/interpreter/test_arrays.py -q`
- [X] T008 [US1] Ajustar as expectativas legadas de `E9000` para leitura/escrita reais — `tests/unit/interpreter/test_expression_eval.py`, `tests/unit/interpreter/test_statement_eval.py` — `uv run pytest tests/unit/interpreter -q`

## Phase 4: User Story 2 (P2) — tipo do índice

**Independent Test**: `uv run pytest tests/unit/interpreter/test_arrays.py -q -k indice`

- [X] T009 [US2] RED: `v[1.0]` → `E3008` na posição do índice; `v[i + 1]` aceito; `v` sem índice e `x[0]` continuam `E3009` — `tests/unit/interpreter/test_arrays.py` — `uv run pytest tests/unit/interpreter/test_arrays.py -q -k indice`
- [X] T010 [US2] Confirmar que o checker do #13 já cobre os casos; só ajustar se o teste end-to-end revelar divergência — `src/clite/semantic/checker.py` — `uv run pytest tests/unit/semantic -q`

## Phase 5: User Story 3 (P2) — limites e `undef`

**Independent Test**: `uv run pytest tests/unit/interpreter/test_arrays.py -q -k limite`

- [X] T011 [US3] RED: `v[10]`, `v[-1]` e `int v[0]; v[0]` → `E4003`; `v[9]` válido; erro na fonte não altera `v`; ler posição `undef` → `E4001`; índice `undef` → `E4001` antes da faixa — `tests/unit/interpreter/test_arrays.py` — `uv run pytest tests/unit/interpreter/test_arrays.py -q -k limite`
- [X] T012 [US3] GREEN: validar `0 ≤ i < size` antes de ler/gravar (`E4003` no `ArrayRef`), tratar posição `undef` (`E4001`) e garantir estado inalterado em erro — `src/clite/interpreter/evaluator.py` — mesmo comando do T011
- [X] T013 [US3] Rodar toda a suíte de interpretador e corrigir regressões — `tests/unit/interpreter` — `uv run pytest tests/unit/interpreter -q`

## Phase 6: Polish

- [X] T014 [P] REFACTOR: métodos ≤20 linhas, constantes nomeadas, docstring do contrato `base + i × tamanho` — `src/clite/interpreter/evaluator.py`, `src/clite/values.py` — `uv run pytest tests/unit/interpreter -q`
- [X] T015 [P] [Docs] Adicionar `int v[0]` e a posição de `E4001`/`E4003` aos casos difíceis; ajustar `docs/01` §8 se necessário — `docs/06-casos-dificeis.md`, `docs/01-linguagem-clite.md` — `uv run pytest -q`
- [X] T016 [QA] Gates completos: lint, formato, tipos, testes e números mágicos — `pyproject.toml` — `make check`; no Windows os quatro `uv run ...` + `uv run python -m tools.magic_numbers src tests tools scripts`
- [X] T017 [QA] Verificação manual dos 4 itens do ticket e dos 6 itens técnicos; parar e pedir revisão + `make check` (sem commit) — ticket #18 — `gh issue view 18`

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T003 | T001 | T004, T005 |
| T004 | T003 | T007 |
| T005, T006 | T004 | T007, T008 |
| T007 | T005, T006 | T008, T011 |
| T009 | T007 | T010 |
| T011 | T007 | T012 |
| T012 | T011 | T013 |
| T013 | T008, T012 | T014–T017 |

## Parallel Example

```text
# Arquivos disjuntos: D-21 não depende do RED de ArrayValue.
T002  docs/05-decisoes.md
T003  tests/unit/interpreter/test_arrays.py

# Depois do GREEN: refactor e docs podem andar juntos.
T014  src/clite/interpreter/evaluator.py
T015  docs/06-casos-dificeis.md
```

## Implementation Strategy

MVP = Phase 2 + US1 (declarar, ler e escrever). Depois US2 (tipo do índice) e US3
(limites/`undef`). Cada fase termina com o teste alvo verde. Ao final, parar e
pedir verificação da feature + `make check`; commits e PR só com a ordem explícita,
com `Closes #18`.
