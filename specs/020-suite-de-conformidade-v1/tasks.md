# Tarefas: Suíte de conformidade v1 (#20)

Objetivo: entregar a comparação observável e a contenção de programas conforme spec e plano.
Conceito: TDD prova que o harness rejeita defeitos antes de confiar nos programas verdes.
Entrada: [spec.md](spec.md), [plan.md](plan.md); todas as tarefas pertencem à #20.

## Phase 1: Setup
- [X] T001 Registrar base verde e ticket existente — repositório — ruff, mypy, pytest e magic.

## Phase 2: Foundational
- [X] T002 Escrever casos temporários do harness e fronteira mínima de fixtures — tests/unit/test_conformance_harness.py, tests/conftest.py — pytest do arquivo unitário.

## Phase 3: User Story 1 (P1)
- [X] T003 [US1] RED: demonstrar que comparação ausente aceita divergência, .out ausente e diretório vazio — tests/unit/test_conformance_harness.py — pytest -k 'divergente or ausente or vazio'.
- [X] T004 [US1] GREEN: descoberta e comparação exatas pela CLI isolada — tests/conftest.py — pytest do harness sem timeout.
- [X] T005 [US1] Cobrir CRLF, espaços, linhas vazias, CR isolado, código e stderr, diagnósticos reais — tests/unit/test_conformance_harness.py — pytest do harness sem timeout.
- [X] T006 [P] [US1] Criar 10 pares cobrindo declarações, aritmética, if/else, while, blocos, arrays, casts, print e curto-circuito — tests/conformance/*.clite, *.out — pytest -m conformance.
- [X] T007 [US1] Parametrizar a suíte com mínimo de 10 casos e marcador existente — tests/conftest.py, tests/conformance/test_programs.py — pytest -m conformance.

## Phase 4: User Story 2 (P1)
- [X] T008 [US2] RED: exigir timeout e continuidade com laço real temporário; primeiro executar com fronteira que não o detecta — tests/unit/test_conformance_harness.py — teste de timeout.
- [X] T009 [US2] GREEN: conter o filho com timeout de 5 segundos e diagnóstico identificável — tests/conftest.py — pytest do harness completo.

## Phase 5: Polish
- [X] T010 Documentar como executar e adicionar pares sem duplicação — examples/nucleo/README.md — executar exemplo documentado.
- [X] T011 Convergir FR-001–FR-008, US1/US2 e SC-001–SC-003 contra código e tarefas — specs/020-suite-de-conformidade-v1/tasks.md — revisão de evidências.
- [X] T012 Validar gate completo e preparar abertura do PR autorizado — repositório — ruff, format, mypy, pytest, magic e corpo do PR.

## Dependências e paralelismo
T001 → T002 → T003 → T004 → T005; T006 pode ser escrito após T003 em arquivo separado.
T004 + T006 → T007; T008 → T009; T005/T007/T009 → T010 → T011 → T012.
MVP: US1; depois contenção US2. Execução pelo mesmo agente, sem delegação.

## Fora de escopo, riscos e referências
Sem OO, gramática nova ou cobertura #24. Riscos: checkout incorreto, comparação permissiva e filho preso; mitigados no plano.
Referências: docs/01 §§3–8; docs/03 §7; docs/06 §§4–5; Compiladores, Apêndice A §A.9.
