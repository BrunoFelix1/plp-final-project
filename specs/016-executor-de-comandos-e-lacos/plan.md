# Implementation Plan: Executor de comandos e laços (ticket 016)

**Branch**: `feat/016-executor-de-comandos-e-lacos` (a partir da `main`, com o 015) · **Date**: 2026-12-01 · **Spec**: [spec.md](spec.md)

## Summary

O `Evaluator` do 015 ganha `run(program) -> State` e `execute(command, state)`: um caso
por comando, gravando com `State.set`. A atribuição alarga `int → float` e `char → int`
(D-19) antes de gravar. Nenhuma decisão nova.

**Conceito.** `M(c, σ) = σ'` (Tucker §8.2.2): o executor é a regra `M` dos comandos.
O `while` do livro é recursivo; aqui é um laço Python com o mesmo significado (R1).

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ (`match` + `assert_never`, como o `ProgramChecker`) |
| Dependências de runtime | nenhuma |
| Testes | pytest; programas montados com `Parser(src).parse_program()` |
| Qualidade | ruff, mypy --strict, `make magic` |
| Módulos afetados | `src/clite/interpreter/evaluator.py`; `src/clite/values.py` (+`type_of`) |
| Docs | nenhuma mudança prevista (R2 já é a D-19) |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | comandos como funções de estado; laço como regra recursiva |
| II. Gramática | regras de `docs/01` §8 e A.4; alargamento da D-19 |
| III. Fatia pequena | 1 método público novo + 1 helper; sem arrays nem `print` |
| IV. Teste primeiro | `tests/unit/interpreter/test_statement_eval.py` falha antes |
| V. Python padrão | sem dependência nova |
| VI. Escopo | arrays (018), `print`/`--dump-state` (017), `errors.py` (019) |
| T0 | só linhas novas em `evaluator.py` e `values.py` (ambos do 015) |
| T1 | `execute` com um `case` por comando; cada ramo delega (≤ 20 linhas) |

Violações: nenhuma. Desvio do ticket: `values.py` não está em "Arquivos que toca";
recebe só `type_of` (R3), também útil ao `--dump-state` do 017.

## Project Structure

```text
src/clite/interpreter/evaluator.py           # run, execute, alargamento
src/clite/values.py                          # type_of(valor) -> tipo
tests/unit/interpreter/test_statement_eval.py
```

**Structure Decision**: o ticket manda o executor para `evaluator.py`, e o `docs/03` §2
já nomeia `Evaluator.run(program) -> State`. Expressões e comandos ficam no mesmo visitante.

## Phase 0: Research → [research.md](research.md)

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| `while` recursivo ou iterativo | iterativo (limite de recursão do Python ≈ 1000) | R1 |
| Atribuição `float ← int`, `int ← char` | converter antes de gravar | D-19, R2 |
| De onde vem o tipo declarado | do valor atual: `Undef(t)` ou a classe do valor | R3 |
| Estado copiado ou alterado | alterado via `set`; `run` devolve o mesmo objeto | R4 |
| Alvo `ArrayRef` | `E9000` "ticket 018", como na leitura | R5 |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| [data-model.md](data-model.md) | `type_of` e a tabela de alargamento |
| [contracts/executor-api.md](contracts/executor-api.md) | `run`, `execute`, garantias |
| Testes | 4 critérios do ticket + 5 itens técnicos + alargamento + erros |
| [quickstart.md](quickstart.md) | comandos de verificação |

## Riscos

| Risco | Mitigação |
| --- | --- |
| Valor `int` guardado em variável `float` | alargamento testado (`f = 1` → `1.0`; `f / 2.0` funciona) |
| Laço longo estourar a pilha | `while` iterativo; teste com 10 000 voltas |

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| nenhuma | — | — |
