# Feature Specification: Curto-circuito e operadores não associativos

**Feature Branch**: `feat/022-curto-circuito-e-operadores-nao-associativos`
**Created**: 2026-12-01 · **Status**: Draft
**Input**: `feat: 022 - curto-circuito-e-operadores-nao-associativos` (#22)

<!-- REGRA DO PROJETO: meta de 70 linhas; não repita docs/01, docs/06 nem o ticket. -->

## Conceito

**Avaliação preguiçosa e gramática sem ambiguidade.** `a && b` vale
`if a then b else false`; `a || b` vale `if a then true else b`. O direito só é
avaliado quando o esquerdo não decide (Tucker §7.2.3; Compiladores §6.6).
Encadeados (`a < b < c`) são erro sintático — decisão herdada de Ada
(docs/01 §5). O #15 já implementou o curto-circuito e o #10 já rejeita os
encadeados; aqui só se fecha a **cobertura**.

## User Scenarios & Testing

### User Story 1 - Provar que o direito não é avaliado (P1)

Como revisor, quero testes que provem o curto-circuito, para garantir que o
comportamento não regrida.

**Why this priority**: sem isso, `false && (1 / 0 == 0)` poderia voltar a abortar.

**Independent Test**: `uv run pytest tests/unit/interpreter/test_expression_eval.py -q`

**Acceptance Scenarios**:

1. **Given** `false && (1 / 0 == 0)`, **Then** `false`, sem `E4002` (já coberto).
2. **Given** `true || (1 / 0 == 0)`, **Then** `true`, sem `E4002` (já coberto).
3. **Given** `x` indefinido e `false && x > 0`, **Then** `false`, sem `E4001` —
   prova de que o direito não foi lido (já coberto).
4. **Given** `false || (1 / 0 == 0)`, **Then** `E4002` — o direito **é** avaliado
   quando o esquerdo não decide (caso novo).
5. **Given** `true && b` e `false || b`, **Then** `b` decide o resultado (coberto).

### User Story 2 - Rejeitar comparadores encadeados (P2)

Como quem lê o programa, quero que `a < b < c` falhe cedo, para não herdar o
significado silencioso de C.

**Why this priority**: a semântica já está decidida; falta cobrir todas as formas.

**Independent Test**: `uv run pytest tests/unit/parser/test_expression.py -q`

**Acceptance Scenarios**:

1. **Given** `a < b < c` ou `a == b == c`, **Then** `E2001` (já coberto).
2. **Given** `a <= b >= c`, **Then** `E2001` — caso novo.
3. **Given** `a < b` isolado, **Then** a expressão é aceita.

### Edge Cases

- Não há efeito colateral em expressão CLite (`=` é comando); a prova de “não
  avaliado” é a ausência de `E4001`/`E4002` (cenários 3 e 4).
- `false && (true || (1 / 0 == 0))` não avalia nada à direita do primeiro `&&`.
- Operandos não `bool` continuam erro da fase semântica (#13), não deste ticket.

## Requirements

### Functional Requirements

- **FR-001**: `&&` MUST avaliar o esquerdo e, se `false`, devolver `false` sem
  avaliar o direito.
- **FR-002**: `||` MUST avaliar o esquerdo e, se `true`, devolver `true` sem
  avaliar o direito.
- **FR-003**: Quando o esquerdo não decide, o direito MUST ser avaliado e o seu
  valor booleano é o resultado.
- **FR-004**: O direito não avaliado MUST NOT produzir `E4001` nem `E4002`.
- **FR-005**: Relacionais e igualdade MUST rejeitar encadeamento com `E2001`,
  incluindo `a <= b >= c`; comparadores isolados continuam válidos.
- **FR-006**: Fora do curto-circuito, a avaliação continua da esquerda para a
  direita (docs/01 §8).
- **FR-007**: Os testes MUST cobrir os cenários novos (`a <= b >= c` e
  `false || (1 / 0 == 0)`) sem duplicar os já existentes.
- **FR-008**: Nenhuma regra de gramática nova; `docs/01` §5 e §8 não mudam.
- **FR-009**: Se um teste novo revelar divergência, a correção entra neste
  ticket; não se reescreve o avaliador sem necessidade.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Os cinco cenários de `&&`/`||` produzem o valor ou o erro esperado.
- **SC-002**: O caso com `undef` prova que o direito não é lido.
- **SC-003**: Os três encadeamentos geram `E2001`; `a < b` passa.
- **SC-004**: `pytest`, `ruff check`, `mypy src` e `magic_numbers` verdes.

## Assumptions

- O #15 já entrega `_logical` com curto-circuito; o #10 já rejeita encadeados.
  Nenhuma mudança de código é esperada.
- A suíte usa `test_expression_eval.py` e `test_expression.py`; os nomes do
  ticket (`test_short_circuit.py`, `test_non_assoc.py`) não serão criados só
  para duplicar cobertura.
- `false && undef` não aborta, porque o direito não é avaliado.
- Otimização de expressões está fora de escopo.
