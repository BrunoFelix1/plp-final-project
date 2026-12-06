# Tasks: Propriedades do lexer com Hypothesis

**Input**: `specs/023-propriedades-do-lexer-com-hypothesis/spec.md`, `plan.md`
**Pré-requisito**: `make check` verde antes de começar (confirmado na `main`).

<!--
  REGRA DO PROJETO: meta de 70 linhas. Uma linha por task.
  Formato: [ID] [P?] [Story?] Descrição — arquivo — teste. [P] = arquivos disjuntos.
-->

## Phase 1: Setup

- [x] T001 [P] [Setup] adicionar `.hypothesis/` ao `.gitignore` (FR-004) — `.gitignore` — `git status --short` não lista `.hypothesis/` após rodar os testes

## Phase 2: Foundational

- [x] T002 [Core] criar perfil Hypothesis + estratégias em `tests/unit/lexer/conftest.py`: `PROPERTY_EXAMPLES = 50` (constante nomeada), `settings.register_profile`/`load_profile` com `deadline=None` (FR-003); estratégias de lexemes derivadas de `OPERATORS`/`KEYWORDS` + geradores de ident/int/float/char e de separadores de `WHITESPACE` (FR-002, research R1–R3); se import do conftest falhar, aplicar plano B do research R6 (CHK020) — `tests/unit/lexer/conftest.py` — `uv run pytest tests/unit/lexer -q` (coleta verde)

## Phase 3: User Story 1 — Invariância a espaço (P1)

- [x] T003 [US1] implementar `test_espaco_nao_muda_tags_quando_separadores_variam` em `tests/unit/lexer/test_properties.py`: `@given` lista de lexemes (inclui vazia/unitária, CHK015) × separadores de `" "`, `"\t"`, `"\n"`; afirmar tags idênticas entre todas as variantes da mesma lista (US1) — `tests/unit/lexer/test_properties.py` — `uv run pytest tests/unit/lexer/test_properties.py -q -k espaco`

## Phase 4: User Story 2 — Robustez a entrada arbitrária (P1)

- [x] T004 [US2] implementar `test_robustez_quando_ascii_imprimivel_aleatorio` em `tests/unit/lexer/test_properties.py`: `@given` texto de códigos 32–126; `tokenize` retorna tokens ou levanta `LexicalError` com código iniciando em `E1`; nenhuma outra exceção escapa (US2) — `tests/unit/lexer/test_properties.py` — `uv run pytest tests/unit/lexer/test_properties.py -q -k robustez`

## Phase 5: User Story 3 — Maior casamento nos compostos (P2)

- [x] T005 [US3] implementar `test_munch_quando_operador_composto_em_contexto` em `tests/unit/lexer/test_properties.py`: `@given` composto (`<=` `>=` `==` `!=` `&&` `||`) × prefixo/sufixo de whitelist segura (sem `.` adjacente; US3); afirmar lexeme composto inteiro com tag composta na saída — `tests/unit/lexer/test_properties.py` — `uv run pytest tests/unit/lexer/test_properties.py -q -k munch`

## Phase 6: Polish

- [x] T006 [QA] validar quickstart e orçamento de tempo: `uv run pytest tests/unit/lexer/test_properties.py -q --durations=0` soma < 5 s (SC-001); suíte `tests/unit/lexer` e `make check` (4 comandos no Windows) verdes (SC-002) — quickstart.md passos 1–4
- [x] T007 [Docs] resolver gaps do checklist com evidência e atualizar marcas por §5.5: CHK015 (coberto por T003), CHK017 (decisão: aceitar não-determinismo; reproduzir contraexemplo com `--hypothesis-seed=N`), CHK020 (plano B aplicado ou descartado) — `specs/023-propriedades-do-lexer-com-hypothesis/checklists/testing.md`

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T001 | — (paralelo com T002) | T006 |
| T002 | — | T003, T004, T005 |
| T003 | T002 | T004, T005 (mesmo arquivo), T006 |
| T004 | T002, T003 | T005 (mesmo arquivo), T006 |
| T005 | T002, T004 | T006 |
| T006 | T001, T003–T005 | T007 |
| T007 | T003–T006 | — |

## Parallel Example

```text
# Podem rodar juntas (arquivos disjuntos):
T001  .gitignore
T002  tests/unit/lexer/conftest.py

# T003–T005 escrevem o MESMO arquivo: sequenciais, sem [P].
```

## Implementation Strategy

MVP = US1 verde (T001 + T002 + T003). Depois US2 e US3, incremental, uma
propriedade por vez. Contraexemplo que falhar = bug real do lexer → parar e
abrir ticket `fix:` (não enfraquecer a propriedade). Cada phase termina com
`uv run pytest tests/unit/lexer -q` verde; final com `make check`.
