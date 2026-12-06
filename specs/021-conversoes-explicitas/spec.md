# Feature Specification: Conversões explícitas int/float/char

**Feature Branch**: `feat/021-conversoes-explicitas-int-float-char`
**Created**: 2026-12-01 · **Status**: Draft
**Input**: `feat: 021 - conversoes-explicitas-int-float-char` (#21)

<!-- REGRA DO PROJETO: meta de 70 linhas; não repita docs/01, docs/06 nem o ticket. -->

## Conceito

**Conversão explícita: semântica que não esconde erro.** `int()`, `float()` e
`char()` mudam a representação do valor e podem falhar; CLite rejeita coerção
implícita para que cada mudança de tipo fique visível no programa (Tucker §6.2,
Apêndice A.4/A.9; Compiladores §6.4). O truncamento de `int(float)` e o limite
de `char(int)` são decisões documentadas e testadas. O #13 já entrega a checagem
(`E3006`/`E3007`) e o #15 o caminho feliz na execução; aqui fecha-se a **faixa
de `char`** (`E4004`) e a **cobertura consolidada** do ticket.

## User Scenarios & Testing

### User Story 1 - `char(n)` fora da faixa ASCII falha na execução (P1)

Como usuário da linguagem, quero que `char(300)` e `char(-1)` falhem com erro
claro, para não receber um caractere sem sentido silenciosamente.

**Why this priority**: hoje `char(n)` fora do ASCII devolve caractere inválido
sem sinal — é o único buraco do "Pronto quando" (#21).

**Independent Test**: `uv run pytest tests/unit/interpreter/test_casts.py -q`

**Acceptance Scenarios**:

1. **Given** `char(300)` ou `char(-1)`, **Then** erro `E4004` na posição da conversão.
2. **Given** `char(0)` e `char(127)`, **Then** caracteres ASCII válidos.
3. **Given** `char(128)`, **Then** `E4004` (primeiro valor fora da faixa).

### User Story 2 - Caminho feliz coberto e consolidado (P2)

Como revisor, quero os casos felizes (`int(3.9)`→3, `int('A')`→65, `float(2)`→2.0,
`char(65)`→'A') num único arquivo de testes de execução, para verificar o ticket
com um comando.

**Why this priority**: os casos já existem, mas espalhados; `char(65)` não está
na parametrização atual.

**Independent Test**: `uv run pytest tests/unit/interpreter/test_casts.py -q`

**Acceptance Scenarios**:

1. **Given** os quatro casos felizes acima, **Then** cada um produz o valor esperado.
2. **Given** `int(-3.9)`, **Then** `-3` (truncamento em direção a zero).

### User Story 3 - Rejeição de tipos permanece na fase certa (P3)

Como leitor da semântica, quero que `int(true)` e `bool(1)` continuem erro de
tipo, para a mudança de execução não regredir o #13.

**Why this priority**: protege o comportamento já entregue (D-07, D-18).

**Independent Test**: `uv run pytest tests/unit/semantic/test_expression_types.py -q`

**Acceptance Scenarios**:

1. **Given** `int(true)`, **Then** `E3006` na posição da conversão (já coberto).
2. **Given** `bool(1)`, **Then** `E3007` na posição da conversão (já coberto).

### Edge Cases

- `char(0)` e `char(127)` são válidos: faixa é ASCII completo `[0, 127]` (D-23).
- Conversão implícita continua fora da linguagem; `bool()` gera `E3007` (D-07).
- `E4004` é erro de execução: só ocorre se o checker aceitou o tipo do operando.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O avaliador MUST rejeitar `char(n)` com `n` fora de `[0, 127]`
  com erro `E4004` na posição da conversão (linha e coluna).
- **FR-002**: O avaliador MUST aceitar `char(0)` e `char(127)` como ASCII válido.
- **FR-003**: Os casos felizes da US2 MUST ficar cobertos em
  `tests/unit/interpreter/test_casts.py`, sem duplicar testes de parser/semântica.
- **FR-004**: `int(true)` e `bool(1)` MUST continuar rejeitados na fase
  semântica (`E3006`/`E3007`), sem mudança de código do checker.
- **FR-005**: A faixa `[0, 127]` e o código `E4004` MUST ficar registrados em
  `docs/01` §7.6/§8, `docs/05` (nova decisão D-23) e `docs/06` §4, no mesmo PR.

### Key Entities

- **Conversão**: nó `Convert(tipo, expressão)`; o tipo do operando é validado na
  fase semântica, a faixa do resultado, na execução.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `char(300)`/`char(-1)` → `E4004`; `char(0)`/`char(127)` → válidos.
- **SC-002**: `uv run pytest tests/unit/interpreter/test_casts.py -q` cobre os
  quatro itens do "Pronto quando" da #21.
- **SC-003**: `int(true)`/`bool(1)` seguem produzindo `E3006`/`E3007`.
- **SC-004**: `make check` verde com os testes migrados e novos, sem regressão.

## Assumptions

- #13 e #15 já entregam parsing, checagem e caminho feliz — verificado na `main`
  (`a499156`): `int(3.9)`, `int(-3.9)`, `int('A')`, `float(2)` e `char(66)`
  testados em `test_expression_eval.py`; `E4004` não existe em src/tests.
- Faixa decidida: ASCII completo `[0, 127]`, permitindo controles como `char(10)`.
  Literais continuam imprimíveis e sem escapes (`docs/01` §4.3); a conversão
  pode produzir controles sem ampliar a sintaxe dos literais (D-23).
- Testes de conversão de **avaliação** migram de `test_expression_eval.py` para
  `test_casts.py` (refactor revisável); os de parser/semântica ficam onde estão.
- Nenhuma mudança de gramática: `docs/01` só ganha a faixa e o código do erro.
