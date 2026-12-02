# Data Model: Curto-circuito e operadores não associativos

Não há entidade nova. O documento fixa o comportamento observável que os testes
devem provar.

## Tabela-verdade de `&&` e `||`

| Esquerdo | Direito | `a && b` | `a \|\| b` | Direito é avaliado? |
| --- | --- | --- | --- | --- |
| `false` | qualquer | `false` | `true` | não |
| `true` | `b` | `b` | `true` | sim |

Consequência: se o direito contém `1 / 0` ou variável `undef`, o erro só aparece
quando o esquerdo não decide.

## Contratos de erro

| Situação | Erro | Fase |
| --- | --- | --- |
| Comparador encadeado (`a <= b >= c`) | `E2001` com linha e coluna | parser |
| Direito avaliado com `undef` | `E4001` na variável | execução |
| Direito avaliado com divisor zero | `E4002` no operador | execução |
| Direito não avaliado | nenhum erro | — |

## Matriz de testes

| Caso | Arquivo | Esperado | Estado |
| --- | --- | --- | --- |
| `a < b < c` | `test_expression.py` | `E2001` | já existe |
| `a == b == c` | `test_expression.py` | `E2001` | já existe |
| `a <= b >= c` | `test_expression.py` | `E2001` | **novo** |
| `false && (1 / 0 == 0)` | `test_expression_eval.py` | `false` | já existe |
| `true \|\| (1 / 0 == 0)` | `test_expression_eval.py` | `true` | já existe |
| `false && x > 0` com `x` undef | `test_expression_eval.py` | `false` | já existe |
| `true && (1 / 0 == 0)` | `test_expression_eval.py` | `E4002` | já existe |
| `false \|\| (1 / 0 == 0)` | `test_expression_eval.py` | `E4002` | **novo** |

## Invariantes

- O resultado de `&&`/`||` é sempre `BoolValue`.
- `E2001` acontece na análise, antes de qualquer avaliação.
- O avaliador não altera o estado ao avaliar `&&`/`||`; não há efeito colateral
  em expressão nesta linguagem.
