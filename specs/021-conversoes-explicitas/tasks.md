# Tasks: Conversões explícitas int/float/char

**Input**: [spec.md](./spec.md), [plan.md](./plan.md) · **Ticket**: #21
**Pré-requisito**: `uv run pytest -q` verde na branch antes de começar.

<!--
  REGRA DO PROJETO: meta de 70 linhas; uma linha por task.
  Formato: [ID] [P?] [Story?] Descrição — arquivo — teste.
  [P] = pode rodar em paralelo (arquivos disjuntos).
-->

## Phase 1: Setup

- [X] T001 [Setup] Confirmar branch `feat/021-...` e base verde — `pyproject.toml` — `uv run pytest -q`

## Phase 2: Foundational

Nenhuma: parsing e checagem já prontos (#13/#15, research R4). Sem pré-requisito bloqueante.

## Phase 3: User Story 1 — char(n) fora da faixa gera E4004 (P1)

- [X] T002 [US1] RED: criar `tests/unit/interpreter/test_casts.py` com helpers do arquivo de origem e testes `test_char_quando_fora_da_faixa_gera_e4004` (`char(300)`, `char(-1)`, `char(128)`: código `E4004`, linha/coluna do nó `Convert`) e `test_char_quando_na_borda_aceita` (`char(0)`, `char(127)`) — `tests/unit/interpreter/test_casts.py` — `uv run pytest tests/unit/interpreter/test_casts.py -q` (deve falhar)
- [X] T003 [US1] GREEN: adicionar `ERROR_CODE_CHAR_RANGE = "E4004"`, `CHAR_ASCII_MIN = 0`, `CHAR_ASCII_MAX = 127` e a guarda no caso `("char", IntValue)` de `_convert` (matriz do data-model; erro na posição do nó); remover o comentário `# fora de ASCII: ticket 021` — `src/clite/interpreter/evaluator.py` — `uv run pytest tests/unit/interpreter/test_casts.py -q` (verde)

## Phase 4: User Story 2 — caminho feliz consolidado (P2)

- [X] T004 [US2] Migrar `CONVERSION_CASES` + `test_conversion_when_accepted_by_checker` para `test_casts.py`, acrescentando `("char(65)", CharValue("A"))`; remover o bloco do arquivo de origem sem deixar referências órfãs — `tests/unit/interpreter/test_casts.py` + `tests/unit/interpreter/test_expression_eval.py` — `uv run pytest tests/unit/interpreter/test_casts.py tests/unit/interpreter/test_expression_eval.py -q`
- [X] T005 [US2] Confirmar os dois arquivos verdes e nenhum import/constante órfão — `tests/unit/interpreter/` — comando da T004

## Phase 5: User Story 3 — rejeição de tipos permanece (P3)

- [X] T006 [US3] Rodar os testes semânticos e confirmar `E3006`/`E3007` verdes **sem mudar código** (FR-004) — `tests/unit/semantic/test_expression_types.py` — `uv run pytest tests/unit/semantic/test_expression_types.py -q`

## Phase 6: Polish

- [X] T007 [P] [Docs] `docs/01` §7.6 regra 6: `char(x)` aceita `int` **em `[0, 127]` (ASCII, D-22)**; §8: linha "`char(n)` fora de `[0, 127]` é erro `E4004`" — `docs/01-linguagem-clite.md`
- [X] T008 [P] [Docs] Criar **D-22** no índice e corpo (aceita: `[0, 127]`; rejeitada: imprimível 32–126, inconsistente com escapes) — `docs/05-decisoes.md`
- [X] T009 [P] [Docs] Registrar `E4004` (execução, posição do `Convert`) na tabela de códigos §3 — `docs/06-casos-dificeis.md`
- [X] T010 [P] [QA] Marcar os 16 itens de `checklists/conversoes.md` com evidência real, item a item (AGENTS §5.5) — `specs/021-conversoes-explicitas/checklists/conversoes.md`
- [X] T011 [QA] Gate completo e diff mínimo — `Makefile` — `uv run ruff check .`; `uv run mypy src`; `uv run pytest`; `uv run python -m tools.magic_numbers src tests tools scripts`; `git diff --stat main...HEAD`

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T002 | T001 | T003 |
| T003 | T002 | T004, T007–T009 |
| T004 | T003 | T005 |
| T005 | T004 | T011 |
| T006 | T001 | T011 |
| T007–T010 | T003 | T011 |
| T011 | T003–T010 | PR |

## Parallel Example

```text
# Arquivos disjuntos, podem rodar juntas (após T003):
T007  docs/01-linguagem-clite.md
T008  docs/05-decisoes.md
T009  docs/06-casos-dificeis.md
T006  tests/unit/semantic/test_expression_types.py
```

## Implementation Strategy

MVP = User Story 1 (T001–T003): o único buraco de comportamento (`E4004`) fica
fechado. US2 é refactor revisável da cobertura; US3 é verificação sem código.
Docs em paralelo após o GREEN. O gate (T011) fecha o PR — commits só após o
prompt do usuário (AGENTS §5.7).
