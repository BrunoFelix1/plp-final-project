# Feature Specification: Checagem de tipos de comandos e programa (ticket 014)

**Feature Branch**: `feat/014-checagem-de-tipos-de-comandos-e-programa`
**Created**: 2026-11-30 · **Status**: Draft
**Input**: ticket #14 (`feat: 014 - checagem-de-tipos-de-comandos-e-programa`)

## Conceito

Regras A.3–A.4 do Apêndice A.3 (Tucker e Noonan §6.1/§6.3): uma atribuição só é
válida se o tipo de origem for atribuível ao destino; condição de `if`/`while`
precisa ser `bool`; bloco e programa são válidos quando todos os comandos são.
A atribuição é assimétrica: `float ← int` e `int ← char` valem; o contrário não.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Atribuição compatível (Priority: P1)

O checker aceita atribuição quando o tipo de origem é atribuível ao destino:
`float ← int`, `int ← char`, e o mesmo tipo. Caso contrário, gera `E3003`.

**Why this priority**: é a regra que mais rejeita programas mal tipados.

**Independent Test**: `uv run pytest tests/unit/semantic/test_statement_types.py -q`

**Acceptance Scenarios**:

1. **Given** `float valor; valor = 1;`, **When** checado, **Then** sem erro.
2. **Given** `int valor; valor = 2.5;`, **When** checado, **Then** `E3003`.
3. **Given** `char letra; int codigo; codigo = letra;`, **When** checado, **Then** sem erro.
4. **Given** `char letra; letra = 65;`, **When** checado, **Then** `E3003`.

### User Story 2 - Condições booleanas (Priority: P1)

`if` e `while` exigem teste do tipo `bool`; outro tipo gera `E3005`, e os ramos
são checados mesmo quando o teste falha.

**Independent Test**: mesmo comando da US1, cenários de condição e bloco.

**Acceptance Scenarios**:

1. **Given** `if (1) { ; }`, **When** checado, **Then** `E3005`.
2. **Given** `while (1.5) { ; }`, **When** checado, **Then** `E3005`.
3. **Given** `bool ok; ok = true; if (ok) { ; }`, **When** checado, **Then** sem erro.

### Edge Cases

- Bloco agrega os erros dos comandos internos, sem parar no primeiro.
- Atribuição com origem/tipo inválido não gera `E3003` repetido: o erro de
  expressão (`E3001`/`E3004`/...) já explica a falha.
- Declaração duplicada gera `E3002` e a primeira declaração permanece na tabela.
- Alvo de array usa o tipo do elemento; índice inválido continua `E3008`/`E3009`.

## Requirements *(mandatory)*

- **FR-001**: Registrar as declarações do programa na tabela, acumulando `E3002`.
- **FR-002**: Aceitar `float ← int|float`, `int ← int|char`, `bool ← bool` e
  `char ← char`; rejeitar o resto com `E3003`.
- **FR-003**: Exigir `bool` no teste de `if` e `while`; senão `E3005`.
- **FR-004**: Checar recursivamente bloco, `if` (ambos os ramos) e `while`.
- **FR-005**: Reutilizar `TypeChecker` (#13) para expressões, drenando os erros
  para a lista do programa e preservando as anotações.
- **FR-006**: Não executar, não alterar a AST e não mudar a gramática.

## Success Criteria *(mandatory)*

- **SC-001**: `uv run pytest tests/unit/semantic/test_statement_types.py -q` verde.
- **SC-002**: `make check` verde.
- **SC-003**: Cada “Pronto quando” do ticket #14 tem teste correspondente.
- **SC-004**: `docs/06 §3` não contradiz A.4.2(c).

## Assumptions

- Base empilhada sobre #13 (PR #52), que fornece `TypeChecker`.
- `float x; x = 1;` é válido por A.4.2(c); a linha antiga de `docs/06` será
  corrigida no mesmo PR.
- Erros seguem `E3xxx` e a posição do comando/nó infrator.
