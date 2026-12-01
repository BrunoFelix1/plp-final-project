# Tasks: Checagem de tipos de expressões (ticket 013)

**Input**: [spec.md](./spec.md) · [plan.md](./plan.md) · [data-model.md](./data-model.md) · [contracts/checker-api.md](./contracts/checker-api.md)
**Pré-requisito**: `make check` verde antes de começar (T001).

## Phase 1: Setup

- [X] T001 [P] [Setup] Confirmar base verde e registrar saída para o PR — `make check` (Windows: `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src`, `uv run pytest`) — 256 testes verdes hoje
- [X] T002 [P] [Setup] Criar `src/clite/semantic/checker.py` com docstring do conceito (A.5–A.6), `CliteType` e as constantes de operadores e códigos (`E3004`, `E3006`, `E3007`, `E3008`, `E3009`), sem regra ainda — `src/clite/semantic/checker.py` — `uv run mypy src`

## Phase 2: Foundational

- [X] T003 [Core] Declarar a tabela `CONVERSIONS: dict[CliteType, frozenset[CliteType]]` (`int←{float,char}`, `float←{int}`, `char←{int}`, `bool←{}`) e `TypeChecker(symbols)` com `annotations`/`errors` como cópias defensivas (contrato C4) — `src/clite/semantic/checker.py` — `uv run mypy src`
- [X] T004 [Core] Implementar `check_expression` com despacho `match`/`case` exaustivo, `_annotate`, `_record_error` e a regra de cascata (`None` não repete erro no pai; contrato C1–C3) — `src/clite/semantic/checker.py` — `uv run pytest tests/unit/semantic -q`

## Phase 3: User Story 1 — folhas, variáveis e arrays (P1)

- [X] T005 [US1] RED: testes de literais (`int`/`float`/`bool`/`char`), `VarRef` com `VarDecl`/`ArrayDecl`, `ArrayRef` com índice `int`, `E3008` em `v[1.0]`, `E3009` em `v` e `x[0]`, e propagação de `E3001` — `tests/unit/semantic/test_expression_types.py` — `uv run pytest tests/unit/semantic/test_expression_types.py -q`
- [X] T006 [US1] GREEN: implementar `_check_literal`, `_check_var_ref` e `_check_array_ref` consultando `SymbolTable.lookup` (D-06) e gravando a anotação — `src/clite/semantic/checker.py` — mesmo comando do T005
- [X] T007 [US1] REFACTOR: extrair `_resolve_declaration` e documentar por que o array sem índice é erro, mantendo os testes verdes — `src/clite/semantic/checker.py` — mesmo comando do T005

## Phase 4: User Story 2 — operadores (P1)

- [X] T008 [US2] RED: um caso feliz e um de erro por operador (`+ - * /` homogêneos, `1 + 2.0`, `true + 1`, `%` em float, relacionais incl. `bool`/`char`, `&&`/`||`, `!`, `-` unário), conferindo `E3004`/`E3006` e a posição do token do operador — `tests/unit/semantic/test_expression_types.py` — `uv run pytest tests/unit/semantic/test_expression_types.py -q`
- [X] T009 [US2] GREEN: implementar `_check_binary` e `_check_unary` com os conjuntos de operadores e as mensagens em português (`operador '%' só aceita int`, `operador '!' exige bool`) — `src/clite/semantic/checker.py` — mesmo comando do T008
- [X] T010 [US2] RED: testes de acumulação (`(1 + 2.0) * (true + 1)` → dois `E3004`) e de cascata (`(1 + 2.0) * 3` → um só) — `tests/unit/semantic/test_expression_types.py` — mesmo comando
- [X] T011 [US2] GREEN: garantir que subexpressão inválida devolve `None` e não gera anotação, sem repetir diagnóstico (D-12) — `src/clite/semantic/checker.py` — mesmo comando

## Phase 5: User Story 3 — conversões explícitas (P1)

- [X] T012 [US3] RED: casts válidos (`int(3.5)`, `int('a')`, `float(2)`, `char(65)`), `bool(1)` → `E3007`, cast de tipo não aceito (`int(true)`, `char(1.5)`, `int(1)`, `float(2.0)`) → `E3006` — `tests/unit/semantic/test_expression_types.py` — mesmo comando
- [X] T013 [US3] GREEN: implementar `_check_convert` sobre `CONVERSIONS`, com `E3007` para `bool` antes da tabela (D-07) — `src/clite/semantic/checker.py` — mesmo comando
- [X] T014 [US3] REFACTOR: padronizar as mensagens de cast (`conversão int(...) não aceita operando do tipo bool`) e revisar `annotations`/`errors` — `src/clite/semantic/checker.py` — mesmo comando

## Phase 6: Polish

- [X] T015 [P] [Docs] `docs/06` §3: acrescentar a linha de cast com `E3006` e as linhas de `E3009` (array sem índice, índice em escalar) — `docs/06-casos-dificeis.md` — revisão do diff
- [X] T016 [P] [Docs] `docs/05`: registrar D-16 (anotação por mapa, sem mutar a AST) e D-17 (`E3009`), com alternativa descartada — `docs/05-decisoes.md` — revisão do diff
- [X] T017 [P] [Docs] `docs/03` §4.3: trocar "AST anotada" pela descrição do mapa `expressão → static_type` — `docs/03-arquitetura-frontend.md` — revisão do diff
- [X] T018 [QA] Rodar `make check`, os cinco "Pronto quando" do ticket e os cenários do `quickstart.md`; anexar saída ao PR — `make check` — todos verdes
- [ ] T019 [QA] Abrir o PR com `Closes #13`, comando de teste executado e card para *In Review* — `gh pr create` — PR revisável

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T002–T004 | T001 | T005 |
| T006 | T005 | T007, T009 |
| T009 | T008 | T010, T013 |
| T011 | T010 | T012 |
| T013 | T012 | T014 |
| T015–T017 | T014 | T018 |
| T018 | T014 | T019 |

## Parallel Example

```text
# Arquivos disjuntos, podem rodar juntas depois de T014:
T015  docs/06-casos-dificeis.md
T016  docs/05-decisoes.md
T017  docs/03-arquitetura-frontend.md
```

## Implementation Strategy

MVP = US1 verde (folhas e nomes). Depois US2 (operadores) e US3 (casts), cada
uma com RED → GREEN → REFACTOR e `pytest` focado verde. As três histórias são
P1: o ticket só fecha com as três, `docs/` atualizados e `make check` verde.
