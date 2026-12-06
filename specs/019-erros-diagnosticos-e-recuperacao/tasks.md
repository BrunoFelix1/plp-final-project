# Tasks: Erros diagnósticos e recuperação (ticket 019)

**Input**: [spec.md](spec.md) · [plan.md](plan.md) · [data-model.md](data-model.md) · [contracts/cli-and-errors.md](contracts/cli-and-errors.md)
**Pré-requisito**: branch `feat/019-...` sobre a `main` e base verde (T001). **TDD** (T2): RED → GREEN → REFACTOR.
**Commits**: só com a ordem “Faça commits semânticos na abertura de PR.” (AGENTS.md §5.7).

## Phase 1: Setup

- [X] T001 [Setup] Registrar a base: `uv run pytest -q` e `uv run ruff check .` verdes antes de editar — repositório — `uv run pytest -q`
- [X] T002 [P] [Docs] Registrar D-22 (recuperação em modo pânico, padrão `max_errors=1` preserva D-12) e linha no índice — `docs/05-decisoes.md` — `uv run pytest -q`

## Phase 2: Foundational — raiz `CliteError`

- [X] T003 [Core] RED: `str()` no formato `erro E<NNNN> (linha L, coluna C): texto`; 4 subclasses herdam de `CliteError` com `code/line/column/message` — `tests/unit/test_errors.py` — `uv run pytest tests/unit/test_errors.py -q`
- [X] T004 [Core] GREEN: `CliteError` + `LexicalError` (E1001), `ParserError` (E2001, recebe linha/coluna), `SemanticError`, `RuntimeCliteError` — `src/clite/errors.py` — mesmo comando do T003
- [X] T005 [Core] Migrar lexer, symbols, evaluator e parser para as classes de `errors.py` (sites de `ParserError(token, …)` → posição); imports antigos seguem válidos — `src/clite/lexer/lexer.py`, `src/clite/symbols.py`, `src/clite/interpreter/evaluator.py`, `src/clite/parser/parser.py` — `uv run pytest -q`

## Phase 3: User Story 1 (P1) — mensagem uniforme

**Independent Test**: `uv run pytest tests/unit/test_errors.py -q -k formato`

- [X] T006 [US1] RED→GREEN: erro real de cada fase (`@`, `x = 1` sem `;`, `y = 1;` não declarada, `x / 0`) cai na faixa `E1`/`E2`/`E3`/`E4` e no formato único — `tests/unit/test_errors.py` — `uv run pytest tests/unit/test_errors.py -q -k formato`

## Phase 4: User Story 2 (P1) — CLI sem stack trace

**Independent Test**: `uv run pytest tests/unit/test_errors.py -q -k cli`

- [X] T007 [US2] RED: `tokens` com `@` → exit 1, 1 linha em stderr, sem `Traceback`; `parse` com `;` ausente → exit 1; `parse` válido → `E9000`, exit 2; `CliteError` escapando de uma fase → exit 1 — `tests/unit/test_errors.py` — `uv run pytest tests/unit/test_errors.py -q -k cli`
- [X] T008 [US2] GREEN: `report_error`, leitura de fonte reutilizada, `executar_comando` trata `CliteError`; `parse/check/run` analisam a sintaxe antes do `E9000` — `src/clite/cli.py` — mesmo comando do T007
- [X] T009 [US2] Rodar `tests/unit/test_cli.py` e `test_cli_tokens.py` (goldens do léxico não mudam) — `tests/unit` — `uv run pytest tests/unit/test_cli.py tests/unit/test_cli_tokens.py -q`

## Phase 5: User Story 3 (P2) — recuperação limitada

**Independent Test**: `uv run pytest tests/unit/test_errors.py -q -k recuperacao`

- [X] T010 [US3] RED: `max_errors=2` com `;` ausente em 2 comandos → 2 erros em ordem; padrão → 1 erro; `max_errors=1` com 3 erros → 1; `else else else` termina; erro no EOF sem duplicata; erro léxico aborta e propaga; `--max-errors 0` → exit 2 — `tests/unit/test_errors.py` — `uv run pytest tests/unit/test_errors.py -q -k recuperacao`
- [X] T011 [US3] GREEN: `Parser(source, max_errors=1)`, `errors`, sincronização (`;`, `}`/EOF, início de comando; declaração só em `;`) com progresso ≥1 token e dedupe por posição; `parse_program` levanta `errors[0]` — `src/clite/parser/parser.py` — mesmo comando do T010
- [X] T012 [US3] GREEN: `--max-errors N` (inteiro ≥ 1, padrão 1) em `parse`, `check`, `run`; imprime todos os erros coletados — `src/clite/cli.py` — mesmo comando do T010
- [X] T013 [US3] Rodar toda a suíte do parser e do interpretador (nenhuma regressão com o padrão 1) — `tests/unit` — `uv run pytest tests/unit -q`

## Phase 6: Polish

- [X] T014 [P] [Docs] `docs/03` §5–§6 (`--max-errors` implementado) e `docs/06` §2 (casos de recuperação); `docs/01` fica intocado — `docs/03-arquitetura-frontend.md`, `docs/06-casos-dificeis.md` — `uv run pytest -q`
- [X] T015 [P] [QA] `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src`, `uv run pytest` e `make magic` (números mágicos) — repositório — `uv run pytest -q`

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T004 | T003 | T005, T006, T008 |
| T005 | T004 | T006–T013 |
| T008 | T007, T005 | T012 |
| T011 | T010, T005 | T012 |
| T012 | T008, T011 | T013, T015 |

## Parallel / MVP

- T002 e T014 tocam só `docs/`; T015 roda ao final. Os demais seguem a ordem acima (`errors.py`, `parser.py`, `cli.py` são compartilhados).
- **MVP**: Phases 1–4 (US1 + US2). US3 (recuperação) é incremental e não quebra o padrão 1.

## Phase 7: Convergence

- [X] T016 Testar o ramo léxico de `run_syntax` (erros sintáticos já coletados + o léxico, exit 1) e a falha de leitura em `parse` (exit 2, sem `Traceback`) — `tests/unit/test_errors.py` — per FR-003 / Edge Cases (partial)
- [X] T017 Testar `--max-errors abc` e `--max-errors -1` → exit 2 (`positive_int`, hoje sem cobertura) — `tests/unit/test_errors.py` — per FR-006 (partial)
- [X] T018 Remover o `E9000` duplicado e o fallback inalcançável: `run_syntax` devolve `EXIT_OK` e `despachar_comando` imprime o `E9000` uma única vez — `src/clite/cli.py` — per plan: Contratos CLI (unrequested)
