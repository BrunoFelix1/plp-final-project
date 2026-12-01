# Tasks: Checagem de tipos de comandos e programa (ticket 014)

**Input**: [spec.md](./spec.md) · [plan.md](./plan.md)
**Pré-requisito**: `make check` verde na base #13 (PR #52).

## Phase 1: Setup

- [X] T001 [Setup] Confirmar base verde e registrar saída — `make check` — 282 testes verdes
- [X] T002 [Setup] Criar spec/plan/tasks concisos — `specs/014-...` — revisão

## Phase 2: RED

- [X] T003 [US1] Testes de atribuição: `float←int` válido, `int←float` E3003,
      `int←char` válido, `char←int` E3003 — `tests/unit/semantic/test_statement_types.py`
- [X] T004 [US2] Testes de condição: `if (1)` E3005, `while (1.5)` E3005,
      `if (ok)` válido — mesmo arquivo
- [X] T005 [Core] Testes de bloco, programa válido, duplicidade E3002 e nome
      não declarado E3001 — mesmo arquivo

## Phase 3: GREEN

- [X] T006 [Core] Declarar `E3003`/`E3005` e a tabela `ASSIGNABLE_TYPES` —
      `src/clite/semantic/checker.py`
- [X] T007 [Core] Implementar `ProgramChecker`, registro de declarações e
      despacho de comandos — mesmo arquivo
- [X] T008 [Core] Implementar `_check_assign`, `_check_condition`, `If` e `While`
      com drenagem dos erros do `TypeChecker` — mesmo arquivo

## Phase 4: REFACTOR

- [X] T009 [Refactor] Extrair `_expression_type` e `_resolve` quando reduzir
      duplicação, mantendo SOLID e testes verdes — mesmo arquivo
- [X] T010 [Docs] Corrigir `docs/06` §3: `float←int` válido; E3003 com `bool` —
      `docs/06-casos-dificeis.md`

## Phase 5: QA

- [X] T011 [QA] `uv run pytest tests/unit/semantic/test_statement_types.py -q`
- [X] T012 [QA] `make check` e `make magic`
- [X] T013 [QA] Revisar “Pronto quando” do ticket #14
- [X] T014 [QA] Abrir PR empilhado em #52 e mover o card para In Review

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T003–T005 | T001 | T006 |
| T006 | T003 | T007 |
| T007 | T006 | T008 |
| T008 | T007 | T009–T013 |
| T009–T010 | T008 | T012 |
| T013 | T012 | T014 |
