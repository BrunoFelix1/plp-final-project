# Feature Specification: Erros diagnósticos e recuperação (ticket 019)

**Feature Branch**: `feat/019-erros-diagnosticos-e-recuperacao` (a partir da `main` com o 018)
**Created**: 2026-12-02 · **Status**: Draft
**Input**: ticket #19 (`feat: 019 - erros-diagnosticos-e-recuperacao`)

## Conceito

**Diagnóstico estruturado**: erro é um dado (`código`, `linha`, `coluna`, `mensagem`), não
texto solto; o texto é só a *renderização* desse dado. Hoje quatro classes repetem o mesmo
`__init__` (`LexicalError`, `ParserError`, `SemanticError`, `RuntimeCliteError`); o ticket
as une sob uma raiz `CliteError` (docs/03 §5; Compiladores §4.1).

**Recuperação de erros** (Compiladores §4.4, *modo pânico*): ao achar um erro, o parser
descarta tokens até um *ponto de sincronização* (`;`, `}` ou início de comando) e segue,
para relatar mais de um erro por execução. Sem esse limite de consumo, o parser poderia
repetir o mesmo token para sempre; por isso toda recuperação **avança ao menos um token**.

| Fase | Faixa | Classe | Para no 1º erro? |
| --- | --- | --- | --- |
| Léxica | `E1xxx` | `LexicalError` | sim (docs/03 §5) |
| Sintática | `E2xxx` | `ParserError` | até `--max-errors` (padrão 1) |
| Tipos | `E3xxx` | `SemanticError` | coleta todos (já existe no #13) |
| Execução | `E4xxx` | `RuntimeCliteError` | sim (D-12) |

Formato único: `erro E<NNNN> (linha L, coluna C): texto`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Mensagem uniforme em qualquer fase (Priority: P1)

Quem erra o programa vê sempre a mesma forma de mensagem, com a faixa do código
indicando a fase.

**Independent Test**: `uv run pytest tests/unit/test_errors.py -q`

**Acceptance Scenarios**:

1. **Given** um erro de cada fase, **When** convertido em texto, **Then** segue `erro E<NNNN> (linha L, coluna C): texto`.
2. **Given** `LexicalError`, `ParserError`, `SemanticError` e `RuntimeCliteError`, **Then** todas são `CliteError`, com `code`, `line`, `column`, `message`.
3. **Given** cada subclasse, **Then** o código fica na faixa da sua fase (`E1`, `E2`, `E3`, `E4`).

### User Story 2 - A CLI nunca mostra stack trace (Priority: P1)

Programa inválido sai com código `1` e uma linha de erro em `stderr`; nada em `stdout`.

**Independent Test**: mesmo comando; casos via `main([...])` com `capsys`.

**Acceptance Scenarios**:

1. **Given** `clite tokens` com `@`, **Then** saída `1`, `stderr` = uma linha `erro E1001 (...)`, sem `Traceback`.
2. **Given** arquivo inexistente, **Then** saída `2` (uso), sem `Traceback`.
3. **Given** qualquer `CliteError` levantado pelas fases, **Then** a CLI o imprime pelo formato único e devolve `1`.

### User Story 3 - Parser relata mais de um erro, sem laço (Priority: P2)

Com `--max-errors N`, o parser se recupera e acumula até `N` erros sintáticos.

**Acceptance Scenarios**:

1. **Given** `x = 1` sem `;` em duas linhas e `max_errors=2`, **Then** os dois erros são relatados em ordem de linha.
2. **Given** o padrão (`max_errors=1`), **Then** o comportamento atual é mantido: para no primeiro erro.
3. **Given** entrada com erro até o fim do arquivo (ex.: `else else else` até o EOF), **Then** o parser termina (progresso ≥ 1 token por recuperação).
4. **Given** mais erros que `N`, **Then** só os `N` primeiros aparecem.

### Edge Cases

- `--max-errors 0` ou negativo: rejeitado como erro de uso (saída `2`).
- Erro léxico durante a recuperação sintática encerra tudo (o lexer não se recupera).
- Erros repetidos na mesma posição não são relatados duas vezes.

## Requirements *(mandatory)*

- **FR-001**: O sistema MUST ter `CliteError` com `code`, `line`, `column`, `message` e `str()` no formato único.
- **FR-002**: Léxico, parser, checker e avaliador MUST usar subclasses de `CliteError`, sem mudar seus códigos atuais.
- **FR-003**: A CLI MUST tratar `CliteError` imprimindo-o em `stderr` e saindo com `1`, sem stack trace.
- **FR-004**: O parser MUST aceitar um limite de erros (padrão 1) e se recuperar por sincronização até atingi-lo.
- **FR-005**: Toda recuperação MUST consumir ao menos um token (sem laço infinito).
- **FR-006**: A CLI MUST expor `--max-errors N` (inteiro ≥ 1; padrão 1) em `parse`, `check` e `run` (`tokens` não usa o parser).

## Success Criteria *(mandatory)*

- **SC-001**: os 4 itens de "Pronto quando" do ticket #19 passam em `tests/unit/test_errors.py`.
- **SC-002**: os 4 itens da verificação técnica (formato, código por fase, recuperação, exit code) têm teste.
- **SC-003**: suítes existentes continuam verdes; `make check` e `make magic` verdes.

## Fora de escopo

- Mensagens em vários idiomas; sugestão automática de correção.
- Recuperação léxica e recuperação no checker/avaliador.

## Assumptions

- `parse`, `check` e `run` seguem `E9000` até #33/#17; este ticket entrega o formato, o
  tratamento comum e a flag `--max-errors`, exercitando a recuperação pela API do parser.
- As classes atuais mantêm seus nomes e códigos; só passam a herdar de `CliteError`.
- Referências: `docs/01` §10, `docs/03` §5–§6, `docs/05` D-12, `docs/06` §2.
