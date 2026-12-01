# Feature Specification: Avaliador de expressões e estado (ticket 015)

**Feature Branch**: `feat/015-avaliador-de-expressoes-e-estado`
**Created**: 2026-12-01 · **Status**: Draft
**Input**: ticket #15 (`feat: 015 - avaliador-de-expressoes-e-estado`)

## Conceito

Semântica operacional de expressões (Tucker e Noonan §8.2.3 e Apêndice A;
Compiladores §6.4): o significado de uma expressão é o **valor** que ela produz a
partir de um **estado** (mapa nome → valor). Usar `undef` deixa o programa sem
significado; `&&`/`||` têm curto-circuito (Tucker §7.2.3): o operando direito só é
avaliado se o esquerdo não decidir o resultado.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Aritmética e comparação (Priority: P1)

Quem roda um programa já checado obtém o valor de cada expressão, com divisão
inteira truncada em direção a zero e relacionais produzindo `bool`.

**Why this priority**: sem valores não há execução; é a base do ticket 016.

**Independent Test**: `uv run pytest tests/unit/interpreter/test_expression_eval.py -q`

**Acceptance Scenarios**:

1. **Given** estado vazio, **When** `2 * (3 + 4)` é avaliada, **Then** o valor é o inteiro 14.
2. **Given** estado vazio, **When** `7 / 2` e `-7 / 2`, **Then** 3 e -3; `-7 % 2` é -1 (D-08).
3. **Given** `x` = 5, **When** `x < 10`, **Then** `true`; `false < true` é `true`; `'a' < 'b'` é `true`; `1 == 1` é `true`, `2 != 2` é `false`.
4. **Given** `int(3.9)`, `int('A')`, `float(2)`, `char(66)`, **Then** 3, 65, 2.0 e `'B'`.

### User Story 2 - Lógica com curto-circuito (Priority: P1)

`a && b` é `if a then b else false`; `a || b` é `if a then true else b`.

**Why this priority**: é critério explícito do ticket e muda o resultado observável.

**Independent Test**: mesmo comando da US1.

**Acceptance Scenarios**:

1. **Given** estado vazio, **When** `false && (1 / 0 == 0)`, **Then** `false`, sem erro.
2. **Given** estado vazio, **When** `true || (1 / 0 == 0)`, **Then** `true`, sem erro.
3. **Given** estado vazio, **When** `true && (1 / 0 == 0)`, **Then** `E4002` (o direito foi avaliado).
4. **Given** `int x;` sem atribuição, **When** `false && x > 0`, **Then** `false`, sem `E4001`; `!true` é `false`.

### User Story 3 - Erros de execução (Priority: P1)

A execução para no primeiro erro (D-12), com código, linha e coluna.

**Independent Test**: mesmo comando da US1, cenários de erro.

**Acceptance Scenarios**:

1. **Given** `int x;` sem atribuição, **When** `x + 1` é avaliada, **Then** `E4001` na posição de `x`.
2. **Given** estado vazio, **When** `1 / 0`, `1 % 0` ou `1.0 / 0.0`, **Then** `E4002` na posição do operador.

### Edge Cases

- `float / 0.0` também é `E4002` (decisão do usuário: regra única, sem inf/nan).
- `float` segue IEEE 754 nas demais operações (`docs/01` §8); `int` não tem limite (Python).
- Erro numa subexpressão interrompe a avaliação; nada é avaliado depois dele.
- `char(n)` fora de `0..127` (ASCII): fica para o ticket 021 (conversões); aqui só valores válidos.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema MUST representar valores `int`, `float`, `bool`, `char` e `undef` tipado.
- **FR-002**: O sistema MUST criar o estado inicial com `undef` do tipo de cada variável declarada.
- **FR-003**: O sistema MUST permitir ler e gravar o valor de uma variável no estado (contrato do 016).
- **FR-004**: O sistema MUST avaliar literais, variáveis, `+ - * / %`, relacionais, `&& || !`, `-` unário e conversões, conforme `docs/01` §8 e D-08.
- **FR-005**: O sistema MUST truncar `int / int` em direção a zero e dar a `%` o sinal do dividendo.
- **FR-006**: O sistema MUST avaliar o operando direito de `&&`/`||` só quando necessário.
- **FR-007**: O sistema MUST rejeitar leitura de `undef` com `E4001` e divisão/resto por zero com `E4002`, com linha e coluna.

### Key Entities

- **Valor**: dado tipado em tempo de execução, ou `undef` de um tipo.
- **Estado**: associação nome → valor de todas as variáveis de `main` (escopo único, D-06).

## Success Criteria *(mandatory)*

- **SC-001**: os 4 itens de "Pronto quando" do ticket #15 passam no teste do ticket.
- **SC-002**: cada erro (`E4001`, `E4002`) é verificado com código, linha e coluna.
- **SC-003**: `make check` e `make magic` verdes.

## Fora de escopo

- Comandos e estado final (016); arrays e `E4003` (018); objetos (v2); centralizar `errors.py` (019).

## Riscos

| Risco | Mitigação |
| --- | --- |
| Erro de conversão fora de faixa sem regra até o 021 | testes do 015 usam só valores válidos; nota no PR |
| API do estado divergir do que o 016 precisa | combinar com o Pedro no PR; API mínima (ler/gravar) |
| `//` do Python arredonda para baixo (`-7 // 2 = -4`) | teste explícito de `-7 / 2 = -3` |

## Assumptions

- A expressão já passou pelo checker (#13, já na `main`): o avaliador não refaz checagem de tipos.
- Arrays (`ArrayRef`) ficam para o 018 e geram erro claro de "não suportado".
- Referências: `docs/01` §8, `docs/05` D-02/D-06/D-08/D-12, `docs/06` §§3–4.
