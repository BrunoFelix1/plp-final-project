# Feature Specification: Propriedades do lexer com Hypothesis

**Feature Branch**: `chore/023-propriedades-do-lexer-com-hypothesis`
**Created**: 2026-12-05 · **Status**: Draft
**Input**: ticket #23 — `chore: 023 - propriedades-do-lexer-com-hypothesis` (size/S, milestone M3)

## Objetivo

Verificar por propriedades (Hypothesis) as invariantes do lexer do CLite, além
dos exemplos fixos já existentes em `tests/unit/lexer/`.

## Conceito (projeto acadêmico)

**Teste baseado em propriedades**: em vez de casar entradas e saídas escolhidas
à mão, declara-se uma invariante que vale para uma família de entradas; o
Hypothesis gera centenas de candidatos e encolhe o menor contraexemplo quando a
invariante falha. Importa porque as duas invariantes centrais do
reconhecimento de tokens — espaçamento não muda a sequência de tags e maior
casamento (maximal munch) — são exatamente as que exemplos manuais cobrem por
acaso (Compiladores §3.4 e §3.6; Tucker e Noonan §3.2.3).

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Invariância a espaço (P1)

Dada uma sequência de lexemes válidos, intercalar espaços/tabs/newlines entre
eles não muda a sequência de tags do lexer.

**Why this priority**: sustenta a gramática concreta; quebra aqui quebra o
parser inteiro.

**Independent Test**: `uv run pytest tests/unit/lexer/test_properties.py -q -k espaco`

**Acceptance Scenarios**:
1. **Given** lista de lexemes válidos (identificadores, reservadas, int, float,
   char, operadores), **When** o fonte usa qualquer mistura de espaçamento
   entre eles, **Then** a sequência de tags é idêntica em todas as variantes.

### User Story 2 — Robustez a entrada arbitrária (P1)

Para qualquer string de ASCII imprimível, o lexer responde só com tokens ou
`LexicalError` `E1xxx`; nenhuma exceção Python escapa.

**Why this priority**: garante o contrato de erro estruturado (docs/03 §5)
para qualquer entrada, não só as catalogadas em docs/06.

**Independent Test**: `uv run pytest tests/unit/lexer/test_properties.py -q -k robustez`

**Acceptance Scenarios**:
1. **Given** string aleatória de ASCII imprimível (códigos 32–126), **When**
   `tokenize`, **Then** lista de tokens ou `LexicalError` com código `E1` e
   posição válida.

### User Story 3 — Maior casamento nos compostos (P2)

Nos seis compostos (`<=`, `>=`, `==`, `!=`, `&&`, `||`), o scanner consome os
dois caracteres como um único token, mesmo com contexto em volta.

**Why this priority**: maximal munch é a regra de decisão do autômato (§3.6).

**Independent Test**: `uv run pytest tests/unit/lexer/test_properties.py -q -k munch`

**Acceptance Scenarios**:
1. **Given** operador composto com prefixo/sufixo seguros gerados, **When**
   tokeniza, **Then** há um token com o lexeme composto inteiro e tag
   composta; nunca dois tokens de um caractere.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `tests/unit/lexer/test_properties.py` MUST implementar as três
  propriedades acima com `@given`.
- **FR-002**: `tests/unit/lexer/conftest.py` MUST compartilhar estratégias e
  constantes nomeadas (§5.6 — verificador cobre `tests/`).
- **FR-003**: O perfil Hypothesis MUST fixar `max_examples` e usar
  `deadline=None` (estabilidade e orçamento de 5 s).
- **FR-004**: `.gitignore` MUST cobrir `.hypothesis/`.

### Key Entities

- **Estratégia de lexemes**: amostra dos lexemes válidos derivada de
  `OPERATORS`, `KEYWORDS` e geradores de literais (nada hard-coded em dobro).
- **Propriedade**: função `@given` que afirma a invariante para toda entrada.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `uv run pytest tests/unit/lexer/test_properties.py -q` verde em
  menos de 5 s (medir com `--durations=0`).
- **SC-002**: `make check` verde com os testes novos.

## Assumptions

- `hypothesis>=6.120` já é dev-dependency (pyproject.toml); nada novo instalar.
- Ticket #8 (CLI/golden) fechado; base de lexing estável.
- `filterwarnings = ["error"]` não conflita com o plugin do Hypothesis.

## Fora de escopo

- Provar o parser com Hypothesis (explícito no ticket).
- Alterar o lexer em `src/clite/lexer/` — este ticket só testa.

## Riscos

- Flakiness de deadline em CI lento → mitigado com `deadline=None`.
- Contraexemplo revelar bug real do lexer → parar e abrir ticket `fix:`;
  não enfraquecer a propriedade para passar.
- Números mágicos nos testes → constantes nomeadas (§5.6).

## Referências

- Ticket #23; docs/06-casos-dificeis.md; docs/03-arquitetura-frontend.md §5.
- Compiladores §3.4 e §3.6; Tucker e Noonan §3.2.3.
- .specify/memory/constitution.md (T2 TDD; ferramentas: Hypothesis).
