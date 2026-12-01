# Implementation Plan: Avaliador de expressões e estado (ticket 015)

**Branch**: `feat/015-avaliador-de-expressoes-e-estado` · **Date**: 2026-12-01 · **Spec**: [spec.md](spec.md)

## Summary

Valores tipados e estado em `values.py`; um visitante `Evaluator` em
`interpreter/evaluator.py` que devolve o valor de uma expressão já checada,
com curto-circuito e erros `E4001`/`E4002`. Uma decisão nova: **D-20**.

**Conceito.** Semântica operacional: `M(e, σ)` é o valor de `e` no estado `σ`
(Tucker §8.2.3). O avaliador é a regra `M` escrita em Python: um caso por nó da AST.

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ (`match` + `assert_never`, como o `TypeChecker`) |
| Dependências de runtime | nenhuma |
| Testes | pytest; expressões montadas com `Parser(src).parse()` |
| Qualidade | ruff, mypy --strict, `make magic` |
| Módulos afetados | `src/clite/values.py`, `src/clite/interpreter/evaluator.py` |
| Docs | `docs/05` (D-20), `docs/06` §4 (uma linha) |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | semântica operacional, `undef`, curto-circuito |
| II. Gramática | regras de `docs/01` §8 e D-08; desvio do IEEE registrado em D-20 |
| III. Fatia pequena | 2 módulos + 1 teste; sem comandos (016) |
| IV. Teste primeiro | `tests/unit/interpreter/test_expression_eval.py` falha antes |
| V. Python padrão | sem dependência nova; dataclasses `frozen` |
| VI. Escopo | arrays (018), conversão fora de faixa (021), `errors.py` (019) |
| T0 | só linhas novas; `values.py` e `evaluator.py` hoje só têm docstring |

Violações: nenhuma.

## Project Structure

```text
src/clite/values.py                         # valores + State
src/clite/interpreter/evaluator.py          # RuntimeCliteError + Evaluator
tests/unit/interpreter/test_expression_eval.py
docs/05-decisoes.md                         # D-20
docs/06-casos-dificeis.md                   # linha "1.0 / 0.0 → E4002"
```

**Structure Decision**: os arquivos que o ticket lista. `State` fica em `values.py`
porque `docs/03` §1 já liga "estado (values.py)" ao interpretador.

## Phase 0: Research → [research.md](research.md)

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| Truncar `int / int` | `q = abs(a)//abs(b)`, com sinal se os sinais diferem | `docs/01` §8, `docs/06` §4 |
| `%` | `a - b*q` (sinal do dividendo) | D-08 |
| `float / 0.0` | `E4002` (Q do usuário) | D-20 |
| Onde fica o erro | `RuntimeCliteError` local, no formato da `LexicalError` | D-12; 019 unifica |
| `ArrayRef` | erro `E9000` "não suportado até o ticket 018" | escopo |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| [data-model.md](data-model.md) | `IntValue`, `FloatValue`, `BoolValue`, `CharValue`, `Undef`, `State` |
| [contracts/evaluator-api.md](contracts/evaluator-api.md) | `State.initial/get/set/snapshot`, `Evaluator.evaluate` |
| Erros | `E4001` (lê `undef`), `E4002` (divisão/resto por zero) |
| Testes | 4 critérios do ticket + comparação, lógica, `%`, conversões, posição |
| [quickstart.md](quickstart.md) | comandos de verificação |

## Riscos

| Risco | Mitigação |
| --- | --- |
| 016 precisar de outra API de estado | API mínima `get`/`set`; o 016 também é deste autor |
| Métodos > 20 linhas (T1) | tabelas operador → função em vez de `if` encadeado |
| `//` do Python | teste `-7 / 2 = -3` e `-7 % 2 = -1` |

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| nenhuma | — | — |
