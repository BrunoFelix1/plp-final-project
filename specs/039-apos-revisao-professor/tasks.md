# Tasks: Após revisão do professor

**Input**: `specs/039-apos-revisao-professor/spec.md`, `plan.md`
**Pré-requisito**: `make check` verde antes de começar.

<!-- Uma linha por task; [P] indica arquivos disjuntos e execução paralela. -->

## Phase 1: Setup

- [X] T001 [P] [Setup] Registrar a matriz FR/SC → documento, teste e ticket em `specs/039-apos-revisao-professor/quickstart.md` — revisão dos links e `git diff --check`

## Phase 2: Foundational

- [X] T002 [Core] Registrar D-22 em `docs/05-decisoes.md` e emendar o princípio VI em `.specify/memory/constitution.md` para permitir o construtor explícito mínimo — revisão documental
- [X] T003 [P] [Core] Atualizar a ordem e as dependências da revisão em `docs/04-plano-de-aprendizado.md` e `docs/01-linguagem-clite.md` §12 — conferir referências aos tickets #27–#32 e #62

## Phase 3: User Story 1 (P1) — Gramática OO coerente

**Teste independente**: revisão de `docs/01`, `docs/02`, `docs/05` e `docs/06` contra os contratos da feature.

- [X] T004 [US1] Atualizar o escopo, a EBNF delta, o exemplo e a semântica de construtores em `docs/02-extensao-oo.md` — revisão contra `contracts/grammar.md`
- [X] T005 [P] [US1] Adicionar regras OO de construtor, `new C(args)`, `super()` implícito e erros E3111–E3116 em `docs/06-casos-dificeis.md` — revisão de cobertura dos casos positivos e negativos
- [X] T006 [P] [US1] Alinhar README e documentação de arquitetura com o escopo de construtores em `README.md` e `docs/03-arquitetura-frontend.md` — busca por referências contraditórias
- [X] T007 [US1] Atualizar `docs/01-linguagem-clite.md` somente nas partes implementadas pela v1 e registrar o contrato OO como desenho futuro — auditoria `docs/01` × `docs/02`

## Phase 4: User Story 2 (P1) — Testes que provam comportamento

**Teste independente**: cada caso observa tokens, AST, diagnóstico, valor, estado ou saída, conforme `contracts/observability.md`.

- [X] T008 [P] [US2] Criar casos de lexer com sequência exata e posições em `tests/unit/lexer/test_cases_dificeis.py` — `uv run pytest tests/unit/lexer/test_cases_dificeis.py -q`
- [X] T009 [P] [US2] Criar propriedades de maior casamento, espaços, comentários e operadores em `tests/unit/lexer/test_properties.py` — `uv run pytest tests/unit/lexer/test_properties.py -q`
- [X] T010 [P] [US2] Fortalecer asserts de AST e diagnósticos em `tests/unit/parser/test_program.py`, `tests/unit/parser/test_expression.py` e `tests/unit/semantic/` — `uv run pytest tests/unit/parser tests/unit/semantic -q`
- [X] T011 [P] [US2] Fortalecer asserts de valores, estado, arrays, curto-circuito e erros em `tests/unit/interpreter/` — `uv run pytest tests/unit/interpreter -q`
- [X] T012 [US2] Criar casos de erro com código, linha, coluna e mensagem em `tests/errors/` para os casos documentados — `uv run pytest tests/errors -q`
- [X] T013 [US2] Criar conformidades v1 com saída/estado observável e timeout em `tests/conformance/` — `uv run pytest tests/conformance -m conformance -q`
- [X] T014 [US2] Auditar os testes novos contra mutações de sucesso vazio em `tests/quality/test_observable_assertions.py` — `uv run pytest tests/quality/test_observable_assertions.py -q`

## Phase 5: Polish

- [X] T015 [P] [Docs] Atualizar a matriz de casos e nomes dos testes em `docs/06-casos-dificeis.md` — cada grupo aponta para uma verificação observável
- [X] T016 [P] [QA] Validar todos os artefatos SDD e referências em `specs/039-apos-revisao-professor/` — `git diff --check`
- [X] T017 [QA] Rodar a suíte completa e atualizar o ticket #62 com resultado real — `make check`

## Dependencies

| Task | Depende de | Bloqueia |
| --- | --- | --- |
| T002 | T001 | T004–T007 |
| T003 | T001 | T004–T007 |
| T004 | T002, T003 | T005, T007 |
| T008–T014 | T001 | T015, T017 |
| T015 | T005, T008–T014 | T017 |
| T017 | T015, T016 | PR |

## Parallel Example

```text
# Depois de T001–T003:
T005  docs/06-casos-dificeis.md
T006  README.md e docs/03-arquitetura-frontend.md
T008  tests/unit/lexer/test_cases_dificeis.py
T009  tests/unit/lexer/test_properties.py
T011  tests/unit/interpreter/
```

## Implementation Strategy

MVP = User Story 1: governança e documentação OO coerentes, sem implementar a
OO inteira neste ticket. Depois, User Story 2 fortalece a prova da v1 e cria as
suítes de erro/conformidade. Cada fase termina com seus testes; o PR só abre
após `make check` verde e revisão manual dos oráculos observáveis.

## Phase 6: Convergence

- [ ] T018 Adicionar testes sintáticos para atribuição encadeada, declaração sem tipo, `void main()` e código após `}` em `tests/unit/parser/test_program.py`, verificando código, linha, coluna e mensagem, per SC-002 (missing)
- [ ] T019 Ampliar `tests/quality/test_observable_assertions.py` para auditar todas as suítes novas e rejeitar oráculos baseados somente em sucesso, ausência de exceção ou tamanho de coleção, per FR-004 (partial)
- [ ] T020 Tornar a matriz de `docs/06-casos-dificeis.md` caso-a-caso, com nome/caminho do teste para cada entrada, ou ajustar explicitamente a regra que exige um teste por linha, per SC-002/T015 (partial)
- [ ] T021 Definir timeout portátil para `tests/conformance/` ou registrar formalmente a limitação de `SIGALRM` por plataforma em `quickstart.md`, per plan §Phase 1/T013 (partial)
