# Tasks: Avaliador de expressões e estado (ticket 015)

**Input**: [spec.md](./spec.md) · [plan.md](./plan.md) · [data-model.md](./data-model.md) · [contracts/evaluator-api.md](./contracts/evaluator-api.md)
**Pré-requisito**: `make check` verde antes de começar (T001). TDD: RED → GREEN → REFACTOR (T2).

## Phase 1: Setup

- [X] T001 [Setup] Confirmar branch `feat/015-...` sobre a `main` e base verde; guardar o nº de testes para o PR — `uv run ruff check .`, `uv run mypy src`, `uv run pytest -q`
- [X] T002 [P] [Setup] Criar `tests/unit/interpreter/` com `__init__.py` se o padrão das outras pastas de teste exigir — `tests/unit/interpreter/` — `uv run pytest --co -q` · sem `__init__.py` (as outras pastas de teste não têm)

## Phase 2: Foundational — valores e estado

- [X] T003 [Core] RED: testes de `State.initial` (`VarDecl` → `Undef(tipo)`), `get`/`set`, `snapshot` como cópia e imutabilidade dos valores — `tests/unit/interpreter/test_expression_eval.py` — `uv run pytest tests/unit/interpreter -q`
- [X] T004 [Core] GREEN: `IntValue`, `FloatValue`, `BoolValue`, `CharValue`, `Undef`, uniões `DefinedValue`/`Value` e `State` — `src/clite/values.py` — mesmo comando do T003
- [X] T005 [Core] `RuntimeCliteError` (código, linha, coluna, mensagem `erro E4xxx (linha L, coluna C): ...`) e `Evaluator.evaluate` com `match`/`assert_never`; literais e `ArrayRef` → `E9000` — `src/clite/interpreter/evaluator.py` — `uv run mypy src`

## Phase 3: User Story 1 — aritmética, comparação, conversões (P1)

- [X] T006 [US1] RED: `2 * (3 + 4)` = 14; `7 / 2` = 3; `-7 / 2` = -3; `-7 % 2` = -1; `1.5 * 2.0`; `-x`; relacionais (`<`, `==`, `!=`, `false < true`, `'a' < 'b'`); conversões `int(3.9)`, `int('A')`, `float(2)`, `char(66)` — `tests/unit/interpreter/test_expression_eval.py` — `uv run pytest tests/unit/interpreter/test_expression_eval.py -q`
- [X] T007 [US1] GREEN: `VarRef`, `Binary` aritmético/relacional com tabela operador → função, divisão truncada e resto (R1/R2), `Unary` `-` e `Convert` — `src/clite/interpreter/evaluator.py` — mesmo comando do T006
- [X] T008 [US1] REFACTOR: métodos ≤ 20 linhas, constantes nomeadas (`make magic`), docstring com o conceito `M(e, σ)` — `src/clite/interpreter/evaluator.py` — mesmo comando + `uv run python -m tools.magic_numbers src tests tools scripts`

## Phase 4: User Story 2 — lógica e curto-circuito (P1)

- [X] T009 [US2] RED: `false && (1 / 0 == 0)` → false; `true || (1 / 0 == 0)` → true; `true && (1 / 0 == 0)` → E4002; `false && x > 0` com `x` undef → false; `!true` → false — `tests/unit/interpreter/test_expression_eval.py` — mesmo comando do T006
- [X] T010 [US2] GREEN: `&&`/`||` avaliando o direito só quando necessário e `Unary` `!` — `src/clite/interpreter/evaluator.py` — mesmo comando

## Phase 5: User Story 3 — erros de execução (P1)

- [X] T011 [US3] RED: `x + 1` com `x` undef → E4001 na linha/coluna de `x`; `1 / 0`, `1 % 0`, `1.0 / 0.0` → E4002 na linha/coluna do operador; `str(error)` no formato D-12 — `tests/unit/interpreter/test_expression_eval.py` — mesmo comando
- [X] T012 [US3] GREEN: E4001 ao ler `Undef`; E4002 antes de dividir (int e float, D-20) — `src/clite/interpreter/evaluator.py` — mesmo comando

## Phase 6: Polish

- [X] T013 [P] [Docs] Registrar **D-20** (divisão por zero em `float` → E4002) após a D-19 — `docs/05-decisoes.md` — leitura · D-19 já existia (014); virou **D-20**
- [X] T014 [P] [Docs] Linha `1.0 / 0.0` → `E4002` na tabela §4 — `docs/06-casos-dificeis.md` — leitura (T0: só linha nova)
- [X] T015 [QA] Gates finais e quickstart — `uv run ruff check .`, `uv run ruff format --check src tests`, `uv run mypy src`, `uv run pytest -q`, `make magic` — todos verdes

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T003–T005 | T001–T002 | T006–T012 |
| T007 | T006 | T008, T010, T012 |
| T010 | T009 | T015 |
| T012 | T011 | T015 |
| T013, T014 | T012 | T015 |

## Parallel Example

```text
# Arquivos disjuntos, podem andar juntas:
T013  docs/05-decisoes.md
T014  docs/06-casos-dificeis.md
```

## Implementation Strategy

MVP = Phase 2 + US1 (valores, estado e aritmética). Depois US2 (curto-circuito) e US3 (erros).
Cada fase termina com o teste do ticket verde; ao final, PR com `Closes #15`.

## Phase 7: Convergence

- [X] T016 Registrar no contrato o `E9000` de expressão não checada (`_unchecked`) e cobri-lo com teste de AST montada à mão (ex.: `Binary("+", IntLiteral, BoolLiteral)`) per Constitution T2 (partial)
