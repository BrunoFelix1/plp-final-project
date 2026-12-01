# Data Model: Conversões explícitas int/float/char

**Spec**: [spec.md](spec.md) · **Data**: 2026-12-01

## Entidade: `Convert(tipo, expressão)`

Nó da AST já existente; sem campos novos. A validade de **tipo** é semântica,
a validade de **faixa** é de execução.

## Matriz de conversões (execução)

| Conversão | Operando (tipo já checado) | Resultado | Falha |
| --- | --- | --- | --- |
| `int(f)` | `float` | `IntValue` truncado em direção a zero | — |
| `int(c)` | `char` | `IntValue(ord(c))` | — |
| `float(i)` | `int` | `FloatValue(i)` | — |
| `char(i)` | `int` em `[0, 127]` | `CharValue(chr(i))` | `E4004` fora da faixa |

## Erros da fatia

| Código | Fase | Condição | Posição | Estado |
| --- | --- | --- | --- | --- |
| `E3006` | semântica | operando de tipo não aceito | nó `Convert` | existente (D-18) |
| `E3007` | semântica | `bool(...)` | nó `Convert` | existente (D-07) |
| `E4004` | execução | `char(n)` com `n` fora de `[0, 127]` | nó `Convert` | **novo** |

## Constantes novas (regra de números mágicos, §5.6)

| Constante | Valor | Uso |
| --- | --- | --- |
| `ERROR_CODE_CHAR_RANGE` | `"E4004"` | `evaluator.py` |
| `CHAR_ASCII_MIN` | `0` | limite inferior da faixa |
| `CHAR_ASCII_MAX` | `127` | limite superior da faixa |

## Invariantes

- `E4004` só ocorre se o checker passou: o operando de `char(...)` já é `int`.
- Avaliar conversão não altera o estado (contrato do avaliador, US do 015).
- `int` trunca em direção a zero (`int(-3.9)` → `-3`), já coberto.
