# Feature Specification: Arrays: declaração, acesso e limites (ticket 018)

**Feature Branch**: `feat/018-arrays-declaracao-acesso-e-limites` (a partir da `main` com o 016)
**Created**: 2026-12-01 · **Status**: Draft
**Input**: ticket #18 (`feat: 018 - arrays-declaracao-acesso-e-limites`)

## Conceito

**Array de tamanho fixo** é uma associação `nome → (tamanho, posições)` criada na
declaração e imutável no tamanho (Tucker e Noonan §11.2 e Apêndice A.10–A.12;
Compiladores §6.4). O endereço de um elemento é `base + índice × tamanho_do_tipo`;
como CLite não tem ponteiros, o interpretador só precisa validar que o índice cai
em `[0, tamanho)` antes de ler ou gravar.

Há duas verificações em fases diferentes:

| Verificação | Quando | Erro |
| --- | --- | --- |
| índice é `int` | checagem de tipos | `E3008` |
| índice dentro de `[0, tamanho)` | execução | `E4003` |

O tamanho é um **literal inteiro positivo** na declaração (D-11): `int v[10];`
vale, `int v[n];` e `int v[];` são erros sintáticos. Cada posição começa com
`undef` do tipo do array, como toda variável (docs/01 §8).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Declarar e usar um array (Priority: P1)

Quem escreve `int v[10];` pode gravar e ler cada posição com índice inteiro.

**Why this priority**: sem alocação e acesso não existe array; é o núcleo do ticket.

**Independent Test**: `uv run pytest tests/unit/interpreter/test_arrays.py -q`

**Acceptance Scenarios**:

1. **Given** `int v[10];`, **When** o programa inicia, **Then** existem dez posições, todas `undef` de `int`.
2. **Given** `v[0] = 1; x = v[0];`, **Then** `v[0]` e `x` terminam com 1.
3. **Given** `int a, b[3];`, **Then** `a` é variável simples e `b` é array, no mesmo estado.
4. **Given** um array de `char`, `float` ou `bool`, **Then** cada posição guarda valor do tipo declarado.

### User Story 2 - Rejeitar índice de tipo errado (Priority: P2)

O programa com `v[1.0]` é rejeitado antes de executar.

**Independent Test**: mesmo comando da US1, cenário de tipo; complementa
`tests/unit/semantic/test_expression_types.py`.

**Acceptance Scenarios**:

1. **Given** `float f; int v[10];`, **When** `v[f]`, **Then** `E3008` na posição do índice.
2. **Given** um índice que é expressão `int` (`v[i + 1]`), **Then** o tipo é aceito.
3. **Given** `v` sem índice ou `x[0]` para variável simples, **Then** continua `E3009`.

### User Story 3 - Fronteiras do array (Priority: P2)

Acesso fora de `[0, tamanho)` interrompe a execução com `E4003`, sem alterar o estado.

**Independent Test**: mesmo comando da US1, cenários de limite.

**Acceptance Scenarios**:

1. **Given** `int v[10];`, **When** `v[10]`, **Then** `E4003` (limite superior é exclusivo).
2. **Given** `int v[10];`, **When** `v[-1]`, **Then** `E4003` (índice negativo é falha de execução).
3. **Given** `v[9] = 7;` e depois `v[9]`, **Then** o valor é 7 (última posição válida).
4. **Given** `v[0] = 1;` seguido de erro em `v[10]`, **Then** `v[0]` permanece 1 e o programa para no primeiro erro.
5. **Given** um índice `undef`, **Then** `E4001` vem antes da checagem de faixa.

### Edge Cases

- O índice é avaliado antes do valor na atribuição (`v[i] = expr`), respeitando
  ordem da esquerda para a direita (docs/01 §10).
- Ler posição ainda `undef` é `E4001`; gravar nela é permitido.
- Tamanho `0` (`int v[0];`) produz array vazio: qualquer acesso é `E4003`; não há
  regra de tipo nova.
- Arrays multidimensionais e arrays de objetos ficam fora de escopo.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema MUST alocar, na declaração, `tamanho` posições `undef` do tipo declarado.
- **FR-002**: O sistema MUST ler `v[i]` devolvendo o valor da posição, com o tipo do array.
- **FR-003**: O sistema MUST gravar `v[i] = expr` na posição, aplicando as mesmas conversões da atribuição simples.
- **FR-004**: O sistema MUST exigir índice `int` na checagem de tipos (`E3008`).
- **FR-005**: O sistema MUST validar `0 ≤ índice < tamanho` na execução (`E4003`) antes de ler ou gravar.
- **FR-006**: O sistema MUST rejeitar `int v[n];` e `int v[];` na análise sintática.
- **FR-007**: O sistema MUST propagar o primeiro erro de execução com linha e coluna (D-12).

### Key Entities

- **Array**: nome, tipo dos elementos, tamanho fixo e posições (`ArrayDecl` do 011).
- **Acesso**: referência `v[i]` na leitura e no alvo da atribuição (`ArrayRef`).
- **Estado**: mapa nome → valor; agora aceita arrays ao lado de variáveis simples (`State` do 015).

## Success Criteria *(mandatory)*

- **SC-001**: os 4 itens de "Pronto quando" do ticket #18 passam em `tests/unit/interpreter/test_arrays.py`.
- **SC-002**: os 6 itens da verificação técnica (declaração, leitura, escrita, limites, tamanho literal, tipo do índice) têm teste.
- **SC-003**: `make check` e `make magic` verdes.

## Fora de escopo

- Arrays multidimensionais e arrays de objetos (v2).
- `length`, inicialização por lista e arrays como parâmetro.

## Assumptions

- `ProgramChecker` (#14) e `Evaluator` (#16) estão na `main`; a checagem de tipo do
  índice (`E3008`) e o uso incorreto de array (`E3009`) já existem no #13.
- O executor não repete a checagem de tipos; confia no checker.
- Referências: `docs/01` §6–§8, `docs/05` D-11/D-12/D-17, `docs/06` §2–§4.
