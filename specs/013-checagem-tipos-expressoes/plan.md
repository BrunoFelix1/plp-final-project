# Implementation Plan: Checagem de tipos de expressões (ticket 013)

**Branch**: `feat/013-checagem-de-tipos-de-expressoes` · **Date**: 2026-11-30 ·
**Spec**: [spec.md](./spec.md)

## Summary

Criar o `TypeChecker` de expressões em `src/clite/semantic/checker.py`: percorre
a AST da #9, resolve nomes na `SymbolTable` (#12) e devolve o tipo estático de
cada expressão, acumulando diagnósticos `E3004`/`E3006`/`E3007`/`E3008`/`E3009`
(D-12). Lexer, parser e gramática ficam intocados; comandos são o #14.

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ (`match`/`case` para despacho exaustivo nos nós) |
| Dependências de runtime | nenhuma |
| Testes | pytest; sem `hypothesis` (as regras são tabelas finitas) |
| Qualidade | ruff, `mypy --strict` em `src/` |
| Módulos afetados | `src/clite/semantic/checker.py` (novo); reusa `symbols.SemanticError`/`SymbolTable` |
| Documentos | `docs/05` (D-16, D-17), `docs/06` §3, `docs/03` §4.3; `docs/01` intocado |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | uma tabela por operador (A.5–A.6) legível e comentada com a regra do livro |
| II. Fidelidade | gramática não muda; `docs/06`/`docs/03`/`docs/05` mudam no mesmo PR |
| III. Fatia pequena | um módulo e um arquivo de teste; nada de comandos |
| IV. Teste primeiro | `tests/unit/semantic/test_expression_types.py` escrito antes do checker |
| V. Python padrão | só biblioteca padrão; `match`/`case` em vez de tabela de visitantes |
| VI. Escopo | atribuição/condições (#14), execução e OO fora |

Violações: nenhuma.

Pós-design (Fase 1): nenhuma violação nova — os artefatos não exigem dependência
externa, mudança de gramática nem módulo fora de `semantic/`.

## Project Structure

```text
src/clite/semantic/checker.py             # TypeChecker (novo)
tests/unit/semantic/test_expression_types.py
docs/05-decisoes.md                       # D-16, D-17
docs/06-casos-dificeis.md                 # §3: E3006 em cast, E3009
docs/03-arquitetura-frontend.md           # §4.3: anotação por mapa
```

**Structure Decision**: o checker fica isolado em `semantic/` (fluxo
`ast → semantic`), importa apenas `clite.ast` e `clite.symbols` (sem voltar para
parser/lexer) e reusa `SemanticError` em vez de duplicar a hierarquia de erros.

## Phase 0: Research

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| Onde guardar `static_type` sem mutar a AST? | mapa `annotations: dict[Expression, CliteType]` no checker | D-02, D-16 |
| Chave estrutural não colide? | tipo é função da estrutura + tabela; nós iguais têm o mesmo tipo | D-02 |
| Acumular erros ou parar no primeiro? | acumular (D-12); subexpressão inválida devolve `None` | D-12 |
| Código para cast de tipo não aceito? | `E3006` (mesmo de unário) | spec Q1 |
| Código para array sem índice / índice em escalar? | `E3009` (novo) | D-17 |
| Qual posição no erro? | a do nó; o parser grava o token do operador em `Binary`/`Unary` | `parser.py` |
| `%` e tipos | só `int` dos dois lados, resultado `int` | docs/01 §10, D-08 |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| Contratos | `contracts/checker-api.md`: `TypeChecker(symbols)`, `check_expression`, `annotations`, `errors` |
| Modelo | `data-model.md`: tipo estático, anotação, diagnóstico e tabela de regras por operador |
| Erros | `E3004` operando de binário, `E3006` unário/cast, `E3007` `bool()`, `E3008` índice, `E3009` uso de array |
| Testes | `quickstart.md`: cenários felizes, misturas, casts e acumulação |

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| nenhuma | — | — |
