# Data Model: executor de comandos

Reusa `IntValue`, `FloatValue`, `BoolValue`, `CharValue`, `Undef` e `State` do 015.
Acréscimo único em `src/clite/values.py`:

| Função | Entrada → saída | Regra |
| --- | --- | --- |
| `type_of(value)` | `Value` → `CliteType` | `Undef(t)` → `t`; `IntValue` → `int`; `FloatValue` → `float`; `BoolValue` → `bool`; `CharValue` → `char` |

## Alargamento na atribuição (em `evaluator.py`)

| Tipo do alvo | Valor da fonte | Gravado |
| --- | --- | --- |
| `float` | `IntValue(n)` | `FloatValue(float(n))` |
| `int` | `CharValue(c)` | `IntValue(ord(c))` |
| qualquer | valor do mesmo tipo | o próprio valor |

Os pares vêm de `ASSIGNABLE_TYPES` (`semantic/checker.py`, D-19). Qualquer outro par já
foi barrado pelo checker com `E3003`.

## Invariante

Depois de cada atribuição, `type_of(state.get(nome))` é o tipo declarado de `nome`.
