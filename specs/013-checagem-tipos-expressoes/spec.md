# Feature Specification: Checagem de tipos de expressões (ticket 013)

**Feature Branch**: `feat/013-checagem-de-tipos-de-expressoes`
**Created**: 2026-11-30 · **Status**: Draft
**Input**: ticket #13 (`feat: 013 - checagem-de-tipos-de-expressoes`)

## Conceito

Verificação estática de tipos de expressões (regras A.5–A.6; Tucker e Noonan
§6.1 e §6.3; Compiladores §6.5): cada operador impõe tipos aos operandos e fixa
o tipo do resultado, e conversões explícitas convertem. É a fase que rejeita
programas mal tipados antes de executar.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Tipo de literais, variáveis e arrays (Priority: P1)

Toda folha da expressão tem tipo: literais pelo próprio valor; nomes pela
declaração registrada na tabela de símbolos (#12); elemento de array pelo tipo
do array, exigindo índice inteiro.

**Why this priority**: sem tipo nas folhas não há como julgar operadores.

**Independent Test**: `uv run pytest tests/unit/semantic/test_expression_types.py -q`

**Acceptance Scenarios**:

1. **Given** os literais `1`, `1.5`, `true`, `'a'`, **When** checados, **Then** os tipos são `int`, `float`, `bool`, `char`.
2. **Given** `int x;` e `float v[3];`, **When** `x` e `v[0]` são checados, **Then** os tipos são `int` e `float`.
3. **Given** `v[1.0]`, **When** o índice é checado (linha 2, coluna 3), **Then** `E3008` com linha 2 e coluna 3.

### User Story 2 - Operadores impõem tipos (Priority: P1)

Cada operador aceita um conjunto de tipos e fixa o tipo do resultado:
aritméticos exigem `int`/`float` dos dois lados e do **mesmo** tipo; `%` só
inteiros; relacionais exigem o mesmo tipo e produzem `bool`; `&&`/`||` exigem
`bool`; `!` exige `bool`; `-` exige `int` ou `float`.

**Why this priority**: é o núcleo do ticket e a regra que mais rejeita programas.

**Independent Test**: mesmo comando da US1, cenários de operador.

**Acceptance Scenarios**:

1. **Given** `1 + 2` e `1.0 * 2.0`, **When** checados, **Then** `int` e `float`.
2. **Given** `1 + 2.0` (linha 3, coluna 6), `true + 1` e `2.0 % 1.0`, **When** checados, **Then** `E3004` na posição do operador.
3. **Given** `1 < 2` e `'a' <= 'b'`, **When** checados, **Then** `bool`; `1 < 2.0` gera `E3004`.
4. **Given** `true && false`, **When** checado, **Then** `bool`; `1 && true` gera `E3004`.
5. **Given** `!true` e `-2.0`, **When** checados, **Then** `bool` e `float`; `!1` e `-true` geram `E3006`.

### User Story 3 - Conversões explícitas (Priority: P1)

`int(x)` aceita `float`/`char`; `float(x)` e `char(x)` aceitam `int`;
`bool(x)` não existe na semântica e é rejeitada (D-07).

**Why this priority**: sem cast válido o programador não converte `int`→`float`.

**Independent Test**: mesmo comando da US1, cenários de conversão.

**Acceptance Scenarios**:

1. **Given** `int(3.5)`, `float(2)` e `char(65)`, **When** checados, **Then** `int`, `float` e `char`.
2. **Given** `bool(1)` (linha 5, coluna 1), **When** checado, **Then** `E3007` com linha 5 e coluna 1.
3. **Given** `int(true)` e `char(1.5)`, **When** checadas, **Then** `E3006` na posição da conversão.

### Edge Cases

- Expressão aninhada: o erro aponta o nó infrator (operador ou conversão); a subexpressão inválida não produz tipo e o pai não repete o erro; erros independentes são acumulados (D-12).
- `int(int(1))` e `int(true)`: conversão de tipo não aceito → `E3006`.
- `int v[5]; v` (array sem índice) e `int x; x[0]` (índice em escalar) → `E3009`.
- Divisão por zero não é erro de tipo (`E4002` é execução); nome não declarado continua `E3001` (#12).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema MUST atribuir tipo a literais `int`, `float`, `bool` e `char`.
- **FR-002**: O sistema MUST obter o tipo de `VarRef`/`ArrayRef` da declaração na tabela de símbolos (#12), rejeitando array usado sem índice e índice aplicado a variável simples com `E3009`.
- **FR-003**: O sistema MUST exigir índice `int` em `ArrayRef`, senão `E3008`.
- **FR-004**: O sistema MUST exigir, nos aritméticos `+ - * /`, operandos `int`/`float` do mesmo tipo, e produzir esse tipo; `%` MUST exigir `int` e produzir `int`.
- **FR-005**: O sistema MUST exigir, nos relacionais `< <= > >= == !=`, operandos do mesmo tipo, e produzir `bool`.
- **FR-006**: O sistema MUST exigir `bool` em `&&`/`||` e produzir `bool`.
- **FR-007**: O sistema MUST exigir `bool` em `!` (resultado `bool`) e `int`/`float` em `-` (resultado igual ao operando).
- **FR-008**: O sistema MUST rejeitar violação de operador binário com `E3004` e de unário com `E3006`.
- **FR-009**: O sistema MUST aceitar `int(float|char)`, `float(int)` e `char(int)`; rejeitar `bool(...)` com `E3007`; rejeitar conversão de tipo não aceito com `E3006`.
- **FR-010**: Toda expressão MUST ficar consultável com seu `static_type`, inclusive subexpressões, sem mutar os nós da AST (D-02).
- **FR-011**: Todo erro MUST seguir `erro E<NNNN> (linha L, coluna C): texto`, em português, na posição do nó infrator (docs/03 §5).
- **FR-012**: O sistema MUST acumular os erros de tipo independentes de uma expressão (D-12), expondo-os em lista, sem executar nada.

### Key Entities

- **Expressão**: nó da AST da #9 (`Literal`, `VarRef`, `ArrayRef`, `Binary`, `Unary`, `Convert`); **tipo estático**: `int`, `float`, `char` ou `bool` (`CliteType`).
- **Diagnóstico de tipo**: código `E3xxx`, linha, coluna e mensagem em português.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `uv run pytest tests/unit/semantic/test_expression_types.py -q` verde, com um caso por operador, mistura de tipos e cada conversão válida/inválida do ticket.
- **SC-002**: `make check` verde (lint, tipos estritos e suíte completa).
- **SC-003**: Cada cenário de erro evidencia código, linha e coluna, e nenhum programa mal tipado chega ao interpretador.
- **SC-004**: Os cinco "Pronto quando" do ticket #13 têm teste correspondente.

## Assumptions

- Tipos permanecem os literais de `CliteType` (#9); esta fatia não cria tipos novos nem altera a gramática (`docs/01` intocado).
- "Anotada com `static_type`" respeita D-02: o tipo é exposto pelo visitante (mapa expressão → tipo ou valor de retorno), sem campo mutável na AST; o plano escolhe a forma.
- Atribuição, condições de `if`/`while` e checagem de comandos são do #14; aqui só expressões.
- `E3001`/`E3002` já existem (#12); esta fatia acrescenta `E3004`, `E3006`, `E3007`, `E3008` e `E3009`.
- Decisão Q1 (2026-11-30): `E3006` cobre operador unário **e** conversão com operando de tipo não aceito; o caso entra na tabela de `docs/06` §3 no mesmo PR.
- `E3009` cobre uso incorreto de array (`v` sem índice, `x[0]` em variável simples), lacuna de `docs/06` §3; o plano registra a decisão em `docs/05`.
- Escopo único (D-06): a resolução de nomes vem da tabela plana da #12.
