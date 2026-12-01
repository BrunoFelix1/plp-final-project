# Feature Specification: Executor de comandos e laços (ticket 016)

**Feature Branch**: `feat/016-executor-de-comandos-e-lacos` (a partir da `main` com o 015)
**Created**: 2026-12-01 · **Status**: Draft
**Input**: ticket #16 (`feat: 016 - executor-de-comandos-e-lacos`)

## Conceito

Comandos como **funções de estado** (Tucker e Noonan §8.2.2, §7.5 e Apêndice A.4;
Compiladores §6.6): o significado de um comando `c` é o novo estado `σ'` que ele
produz a partir de `σ`. Atribuição troca um valor; sequência compõe; condicional
escolhe um ramo; o laço é a regra recursiva
`M(while b s, σ) = M(while b s, M(s, σ))` enquanto `b` for verdadeiro, e `σ` quando
ficar falso. O **estado final** é a evidência observável da execução.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Atribuição e sequência (Priority: P1)

Quem roda um programa já checado obtém o estado final depois de cada atribuição.

**Why this priority**: sem atribuição o estado nunca muda; é a base dos demais comandos.

**Independent Test**: `uv run pytest tests/unit/interpreter/test_statement_eval.py -q`

**Acceptance Scenarios**:

1. **Given** `int x;`, **When** `x = 1; x = x + 2;`, **Then** `x` termina com 3.
2. **Given** `float f;`, **When** `f = 1;`, **Then** `f` termina com o real 1.0 (alargamento, D-19).
3. **Given** `int i;`, **When** `i = 'A';`, **Then** `i` termina com 65.
4. **Given** um programa sem comandos, `{ }` ou `;`, **Then** o estado final é o inicial (tudo `undef`).
5. **Given** um programa já checado, **When** executado, **Then** o executor não consulta o checker (o módulo do executor não depende da fase semântica).

### User Story 2 - Condicional e laço (Priority: P1)

`if` executa só o ramo correto; `while` repete o corpo até a condição ficar falsa.

**Why this priority**: critério explícito do ticket; é o controle de fluxo de CLite.

**Independent Test**: mesmo comando da US1.

**Acceptance Scenarios**:

1. **Given** `x = 5;`, **When** `if (x > 3) y = 1; else y = 2;`, **Then** `y` = 1; com `x = 1`, `y` = 2.
2. **Given** `if` sem `else` e condição falsa, **Then** o estado não muda.
3. **Given** `i = 1; s = 0;`, **When** `while (i <= 10) { s = s + i; i = i + 1; }`, **Then** `s` = 55 e `i` = 11.
4. **Given** condição falsa já na entrada, **When** `while`, **Then** o corpo não executa.

### User Story 3 - Erros durante a execução (Priority: P2)

Os erros do avaliador (015) interrompem o programa no primeiro (D-12).

**Independent Test**: mesmo comando da US1, cenários de erro.

**Acceptance Scenarios**:

1. **Given** `int x;` sem atribuição, **When** `while (x > 0) ;`, **Then** `E4001` na posição de `x`.
2. **Given** um laço cujo corpo faz `1 / 0`, **Then** `E4002` na posição do operador; comandos seguintes não executam.
3. **Given** `x = 7;`, **When** `x = 1 / 0;`, **Then** `E4002` e `x` continua 7 (a fonte é avaliada antes de gravar).

### Edge Cases

- Laço com muitas voltas não pode estourar a pilha do interpretador.
- `while (true) ;` não termina: o limite de tempo fica no harness de conformidade (`docs/06` §5).
- Atribuição a array (`v[0] = 1`): arrays são o ticket 018; aqui geram erro claro de "não suportado".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema MUST executar um programa a partir do estado inicial (`undef` em cada variável) e devolver o estado final.
- **FR-002**: O sistema MUST executar atribuição gravando o valor da fonte na variável alvo.
- **FR-003**: O sistema MUST converter o valor na atribuição alargada (`float ← int`, `int ← char`) para o tipo declarado.
- **FR-004**: O sistema MUST executar bloco e sequência em ordem; bloco vazio e `skip` não alteram o estado.
- **FR-005**: O sistema MUST executar só o ramo de `if` indicado pela condição (`else` opcional).
- **FR-006**: O sistema MUST repetir o corpo de `while` enquanto a condição for verdadeira.
- **FR-007**: O sistema MUST propagar o primeiro erro de execução (`E4001`, `E4002`) com linha e coluna.

### Key Entities

- **Comando**: `skip`, bloco, atribuição, `if`, `while` (AST do ticket 011).
- **Estado final**: o mapa nome → valor depois do último comando (`State` do 015).

## Success Criteria *(mandatory)*

- **SC-001**: os 4 itens de "Pronto quando" do ticket #16 passam no teste do ticket.
- **SC-002**: os 5 itens da verificação técnica (atribuição, if/else, while, bloco, skip) têm teste.
- **SC-003**: `make check` e `make magic` verdes.

## Fora de escopo

- Arrays (018); `print` e `--dump-state` (017); objetos (v2); `errors.py` (019).

## Assumptions

- O programa já passou pelo `ProgramChecker` (#14, na `main`): variável não declarada e
  tipos errados já foram barrados; o executor não repete a checagem (critério do ticket).
- Expressões são avaliadas pelo `Evaluator` do 015 (PR #58, já na `main`).
- Referências: `docs/01` §8, `docs/03` §4.4, `docs/05` D-06/D-12/D-19/D-20, `docs/06` §§4–5.
