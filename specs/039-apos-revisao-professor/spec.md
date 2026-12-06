# Feature Specification: Após revisão do professor

**Feature Branch**: `feat/039-apos-revisao-professor`
**Created**: 2026-12-01 · **Status**: Draft
**Input**: Revisar a gramática, o lexer e os testes conforme a reunião, incluindo construtores.

## User Scenarios & Testing

### User Story 1 - Gramática OO coerente (Priority: P1)

Como integrante do grupo, quero uma especificação OO que seja uma extensão da
v1, para implementar classes sem duplicar tipos, atribuições ou comandos já
definidos.

**Independent Test**: revisar `docs/01`, `docs/02`, `docs/05` e `docs/06` contra
programas OO válidos e inválidos.

**Acceptance Scenarios**

1. **Given** uma classe com construtor, **When** o programa cria um objeto,
   **Then** a especificação define a inicialização e o efeito observável.
2. **Given** uma construção OO já existente na v1, **When** a v2 é lida,
   **Then** ela é referenciada como delta, sem produção contraditória.
3. **Given** um construtor incompatível, **When** o checker o analisa,
   **Then** há regra e diagnóstico com posição definida.

### User Story 2 - Testes que provam comportamento (Priority: P1)

Como desenvolvedor, quero testes que observem a saída produzida, o estado, os
tokens, a AST ou os diagnósticos, para evitar testes que passam apenas porque a
função retornou sem exceção.

**Independent Test**: `uv run pytest tests/unit -q` e programas de conformidade.

**Acceptance Scenarios**

1. **Given** uma entrada válida, **When** o código é executado,
   **Then** o teste compara o resultado produzido com a especificação.
2. **Given** uma entrada inválida, **When** o código é executado,
   **Then** o teste verifica código, linha, coluna e mensagem relevante.
3. **Given** um lexema composto, **When** o lexer o percorre,
   **Then** o teste verifica a sequência e as posições dos tokens.

### Edge Cases

- identificador que começa como palavra reservada (`whilea`);
- operador composto e operador separado (`<=` versus `< =`);
- construtor ausente, duplicado, com aridade errada ou retorno indevido;
- teste que passaria mesmo com o corpo da implementação vazio.

## Requirements

### Functional Requirements

- **FR-001**: A gramática deve registrar a extensão OO como delta da v1.
- **FR-002**: A especificação deve definir construtores explícitos com o nome da
  classe e parâmetros, no máximo um por classe, chamados por `new C(args)`;
  não há overload/override e a superclasse é inicializada implicitamente.
- **FR-003**: O lexer deve preservar maior casamento, lookahead e consulta de
  palavras reservadas por dicionário.
- **FR-004**: Cada teste novo deve observar um efeito produzido pelo código,
  nunca apenas a ausência de exceção ou um código de sucesso.
- **FR-005**: Casos positivos e negativos devem aparecer na documentação e nos
  testes, com posição para erros quando aplicável.

### Key Entities

- **Construtor**: operação que inicializa um objeto recém-criado.
- **Caso observável**: token, AST, estado, saída ou diagnóstico verificável.

## Success Criteria

- **SC-001**: Não há contradição entre `docs/01`, `docs/02`, `docs/05` e `docs/06`.
- **SC-002**: A suíte cobre os cenários do lexer e da gramática com asserts de
  comportamento, incluindo erros.
- **SC-003**: `make check` passa e a suíte de conformidade prova programas reais.

## Assumptions

- A v1 permanece prioridade e a execução continua sendo direta sobre a AST.
- Não entram funções de topo, sobrecarga, `null` ou geração de código.
- O contrato escolhido para esta revisão é o construtor explícito mínimo: nome da
  classe, parâmetros opcionais, uma definição por classe, sem `super(...)` e sem
  override; `new C(args)` inicializa a superclasse implicitamente.

## References

- Tucker e Noonan, cap. 2, §§2.3–2.6; Apêndice A, §§A.2–A.4.
- *Compiladores*, cap. 2, §§2.3–2.8.
- `docs/01-linguagem-clite.md`, `docs/02-extensao-oo.md` e `docs/06-casos-dificeis.md`.
