# Implementation Plan: Após revisão do professor

**Branch**: `feat/039-apos-revisao-professor` · **Date**: 2026-12-01
**Spec**: [spec.md](spec.md)

<!--
  REGRA DO PROJETO: meta de 70 linhas; se passar de 100, seja mais conciso. Sem repetir a spec.
  Tabelas primeiro e uma breve explicação do conceito.
  Toda decisão nova vira D-NN em docs/05-decisoes.md.
-->

## Summary

Alinhar o desenho OO à revisão do professor e reforçar testes que observem
tokens, AST, estado, saída e diagnósticos. Esta fatia documenta o contrato de
construtores e melhora a prova da v1; a implementação OO permanece nos tickets
`#27–#32`, sem criar um PR monolítico.

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ |
| Dependências de runtime | nenhuma |
| Testes | pytest (+ hypothesis quando fizer sentido) |
| Qualidade | ruff, mypy --strict em `src/` |
| Módulos afetados | `src/clite/lexer/` e testes das fases v1 |
| Documentação | `docs/01`, `docs/02`, `docs/04`, `docs/05`, `docs/06` |
| Estado atual | v1 lexer/parser/semantic/evaluator; OO ainda não implementada |
| Validação | `make check`, testes unitários, erros e conformidade |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | evolução de gramática, construtores e oráculos de teste |
| II. Fidelidade à gramática | D-22 e `docs/02`; `docs/01` só acompanha parser OO |
| III. Fatia pequena | revisão + testes observáveis; runtime OO fica em #27–#32 |
| IV. Teste primeiro | asserts de tokens, AST, estado, saída e diagnósticos |
| V. Python padrão | nenhuma dependência de runtime nova |
| VI. Escopo | sem funções de topo, overload, `null` ou `super(...)` explícito |

Violações: nenhuma após registrar D-22 e emendar o princípio VI para permitir o
modelo mínimo de construtores; a emenda ocorre antes de qualquer código OO.

## Project Structure

```text
docs/{01,02,04,05,06}-*.md
tests/unit/lexer/, tests/unit/parser/, tests/unit/semantic/, tests/unit/interpreter/
tests/errors/, tests/conformance/
specs/039-apos-revisao-professor/{research,data-model,contracts,quickstart}.md
```

**Structure Decision**: manter fases separadas; testes de erro e conformidade
serão harnesses independentes. O contrato OO é documentado agora, mas seus nós,
símbolos e valores entram nas fatias OO existentes.

## Phase 0: Research

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| Construtor e herança | um construtor por classe; `new C(args)`; `super()` implícito sem argumentos | D-22; `docs/02` §§2–5 |
| D-10 e constituição | D-22 supersede D-10; emendar princípio VI antes do código OO | `docs/05`; constituição VI |
| Testes observáveis | comparar resultado real por fase; erros por código/linha/coluna | constituição IV/T2; `docs/06` |
| Lexer | manter maior casamento, lookahead e dicionário; ampliar casos/propriedades | Tucker, §2.3.1; `docs/01` §4 |
| Escopo | esta feature não implementa classes; #27–#32 implementam as fatias | `docs/04` M4; relatório de exploração |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| Contratos | `contracts/grammar.md` e `contracts/observability.md` |
| Erros | E3111–E3116 reservados para construtores OO |
| Testes | tokens/posições, AST, estado/saída e erros; sem asserts de sucesso isolados |

## Post-Design Constitution Check

- [x] O design preserva a execução direta da AST e o fluxo unidirecional.
- [x] O construtor é explicitamente limitado: sem overload, override ou `super(...)`.
- [x] D-22 e a emenda constitucional estão identificadas como pré-requisito do código OO.
- [x] Cada teste planejado tem um oráculo observável; cobertura não é usada como prova única.

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| Emenda do princípio VI | a revisão do professor contradiz D-10 aceita | manter “sem construtores” e ignorar a orientação |
