# Feature Specification: Suíte de conformidade v1

**Feature Branch**: `chore/020-suite-de-conformidade-v1`
**Created**: 2026-12-05 · **Status**: Draft
**Input**: `chore: 020 - suite-de-conformidade-v1` ([#20](https://github.com/BrunoFelix1/plp-final-project/issues/20))

**Objetivo:** comprovar a execução da v1 com programas completos, saídas esperadas e limite de duração.
**Conceito:** conformidade é uma especificação executável: cada programa passa por
léxico, sintaxe, tipos e execução; o teste compara o resultado produzido com o
esperado. Isso verifica a integração das fases antes de começar a extensão OO.

## User Scenarios & Testing

### User Story 1 — Comparar comportamento completo (P1)
Quem desenvolve CLite executa a suíte e identifica regressões pelo programa e pela saída divergente.
**Prioridade:** protege o comportamento integrado que será a base da v2.
**Independent Test:** `uv run pytest -m conformance -q`.
**Acceptance Scenarios:**
1. Dado um programa válido e seu `.out`, quando executado, passa apenas com saída correspondente, código 0 e stderr vazio.
2. Dada uma saída esperada adulterada, quando executado o mesmo programa, o teste falha e mostra a diferença.

### User Story 2 — Conter programas que não terminam (P1)
Quem roda os testes recebe uma falha identificável em vez de ficar preso num laço infinito.
**Prioridade:** um programa defeituoso não pode bloquear a validação do projeto.
**Independent Test:** teste do harness com `while (true) ;` em entrada temporária.
**Acceptance Scenarios:**
1. Dado um laço infinito, quando atinge 5 segundos, sua execução é encerrada e o teste falha por timeout.
2. Dado esse timeout, quando outro programa é executado em seguida, ele termina e sua saída é verificada normalmente.

### Edge Cases
- `.out` ausente ou conjunto sem programas: falha explícita, sem sucesso vazio.
- Saída com várias linhas, linha vazia ou espaços: comparação preserva o conteúdo; só CRLF/LF são normalizados.
- Erro de programa, stderr inesperado ou código de saída diferente de 0: falha, mesmo com stdout coincidente.

## Requirements

### Functional Requirements
- **FR-001:** executar cada `.clite` de `tests/conformance/` e comparar com o `.out` de mesmo nome-base.
- **FR-002:** usar a execução real de CLite, passando pelas quatro fases, com estado independente por programa.
- **FR-003:** aceitar um caso somente com stdout esperado, stderr vazio e código de saída 0, normalizando apenas CRLF/LF.
- **FR-004:** impor limite de 5 segundos por programa, encerrar a execução excedente e identificar o caso que falhou.
- **FR-005:** incluir pelo menos 10 programas válidos cobrindo declarações, `if`/`else`, `while`, arrays, `print` e casts.
- **FR-006:** verificar o próprio harness com saída divergente, `.out` ausente, erro de execução e laço infinito temporários.
- **FR-007:** selecionar os casos com o marcador `conformance` e incluí-los também na execução comum dos testes.
- **FR-008:** manter resultados repetíveis e diagnósticos com nome do programa e motivo da falha; não aprovar uma suíte vazia.

### Key Entities
- **Caso de conformidade:** programa `.clite` e saída `.out` que descreve seu comportamento observável.
- **Resultado:** saída produzida, diagnóstico e término, inclusive falha por timeout.

## Success Criteria
- **SC-001:** pelo menos 10 pares de programa/saída passam em `uv run pytest -m conformance -q`, cobrindo FR-005.
- **SC-002:** os quatro defeitos de FR-006 são detectados; o laço é encerrado ao atingir o limite e não impede casos posteriores.
- **SC-003:** `make check` e `make magic` passam; no Windows, usar os equivalentes de `AGENTS.md` §3/§5.6.

## Assumptions
- Base: `main` em `bdfd6e7`; #17, #18, #19, #21 e #22 concluídas; marcador já declarado, suíte ainda inexistente.
- `print` é a extensão de observabilidade aceita em D-04 e entregue em #17; casts seguem D-23.
- Os casos temporários que provocam falha verificam o harness e não tornam a suíte normal permanentemente vermelha.

## Fora de escopo
- OO, mudanças da linguagem e cobertura exaustiva de todos os erros de `docs/06`.
- Gate de cobertura (#24) e correções funcionais descobertas pela suíte: relatar em ticket próprio.

## Riscos e mitigação
- Estado vazando entre casos: exigir execução independente (FR-002).
- Falha escondida por comparação permissiva: normalizar apenas finais de linha (FR-003).
- Laço bloquear a suíte: limite com encerramento efetivo e verificação de progresso posterior (FR-004/SC-002).

## Referências
`docs/01` §§3–8; `docs/02` §1 (OO fora do escopo); `docs/03` §7; `docs/05` D-04/D-23; `docs/06` §§4–5.
*Compiladores*, Apêndice A, §A.9; Tucker e Noonan, Apêndice A, §§A.2–A.4.
