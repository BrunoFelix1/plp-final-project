# Implementation Plan: Arrays: declaração, acesso e limites (ticket 018)

**Branch**: `feat/018-arrays-declaracao-acesso-e-limites` · **Date**: 2026-12-01 · **Spec**: [spec.md](spec.md)

## Summary

O parser e o checker já reconhecem `ArrayDecl`/`ArrayRef` (tickets 011 e 013); falta
executar. O `State` passa a guardar um `ArrayValue` imutável, o `Evaluator` lê e grava
posições com alargamento e valida `0 ≤ i < tamanho` (`E4003`). Nenhuma produção nova:
`int v[10];` já é aceito; `int v[n];` e `int v[];` já falham.

**Conceito.** Um array é `base + i × tamanho_do_tipo` (Compiladores §6.4). Sem
ponteiros, o interpretador materializa as posições e faz a checagem de faixa antes
de cada acesso (Tucker e Noonan §11.2, A.10–A.12).

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ (`match`/`assert_never`) |
| Dependências de runtime | nenhuma |
| Testes | pytest; programas via `Parser(...).parse_program()` |
| Qualidade | ruff, mypy --strict, `make magic` |
| Módulos afetados | `src/clite/values.py`, `src/clite/interpreter/evaluator.py` |
| Docs | `docs/05` recebe D-21 (tamanho 0); `docs/01`/`06` já descrevem `E4003` |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | endereçamento `base + i × tamanho` e faixa como regra de execução |
| II. Gramática | nenhuma mudança: arrays já estão em `docs/01` §3/§6 e D-11 |
| III. Fatia pequena | só execução de arrays; fora: multidimensionais, objetos, `length` |
| IV. Teste primeiro | `tests/unit/interpreter/test_arrays.py` falha antes |
| V. Python padrão | `dataclass(frozen=True)` e `tuple`, sem dependência nova |
| VI. Escopo | v1; nada de OO ou `print`/CLI (017) |

Violações: nenhuma.

## Project Structure

```text
src/clite/values.py                       # ArrayValue + State.initial/elementos
src/clite/interpreter/evaluator.py        # leitura/escrita + E4003
tests/unit/interpreter/test_arrays.py     # novo: declaração, acesso, limites
tests/unit/interpreter/test_expression_eval.py  # ajusta expectativa E9000
tests/unit/interpreter/test_statement_eval.py   # ajusta expectativa E9000
tests/unit/parser/test_program.py         # tamanho variável/ausente (regressão)
```

**Structure Decision**: `values.py` porque array é valor do estado; `evaluator.py`
porque faixa e `undef` são semântica de execução. O parser não muda.

## Phase 0: Research

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| Onde representar posições | `ArrayValue(element_type, elements: tuple[Value, ...])` no `State` | R1 |
| Gravar altera ou substitui | substitui o `ArrayValue` com `dataclasses.replace` (`frozen`) | R1 |
| Onde validar a faixa | `Evaluator`, antes de ler/gravar, `E4003` no `ArrayRef` | R2, D-12 |
| Tipo do índice | checker já dá `E3008`; executor confia e só trata `IntValue` | R3, D-17 |
| Alargamento na escrita | reusa `_widen` com o tipo do elemento | R4, D-19 |
| `int v[0];` | array vazio; todo acesso `E4003` | D-21 |
| Testes 015/016 que esperam `E9000` | passam a esperar leitura/escrita reais | R5 |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| [data-model.md](data-model.md) | `ArrayValue`, invariantes e operações de `State` |
| [contracts/array-runtime-api.md](contracts/array-runtime-api.md) | leitura, escrita e erros |
| Testes | 4 critérios do ticket + 6 itens técnicos + `undef`/alargamento |
| [quickstart.md](quickstart.md) | comandos de verificação |

## Riscos

| Risco | Mitigação |
| --- | --- |
| Alias entre snapshots | `ArrayValue` `frozen` com `tuple`; escrita substitui o valor |
| `v[10] = 1` alterar estado antes do erro | faixa validada antes de avaliar a fonte |
| Regressão dos testes 015/016 | atualizar as três expectativas de `E9000` no mesmo PR |

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| nenhuma | — | — |
