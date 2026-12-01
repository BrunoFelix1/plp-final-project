# Research: checagem de tipos de expressões (013)

## R1 — Anotação sem mutar a AST

- **Decisão**: `TypeChecker` mantém `annotations: dict[nodes.Expression, CliteType]`
  e devolve o tipo de cada nó; nada é escrito no nó.
- **Racional**: `docs/03` §4.3 pede "AST anotada com `static_type`"; D-02 proíbe
  comportamento nos nós e os nós são `frozen`. Um mapa cumpre o contrato sem
  quebrar igualdade/hash usados pelos testes do parser.
- **Alternativas**: (a) campo `static_type` nos 9 nós + reconstrução — muda
  `__eq__` e obriga `dataclasses.replace` em cascata; (b) `TypedExpression`
  wrapper — duplica a união `Expression` e polui o avaliador. Descartadas.

## R2 — Acumular erros (D-12)

- **Decisão**: o checker acumula diagnósticos em `errors`; `check_expression`
  devolve `CliteType | None`, com `None` para subexpressão já inválida.
- **Racional**: D-12 e `docs/03` §5 mandam o checker acumular erros de tipo.
  `None` evita erro em cascata: `(1 + 2.0) * true` produz um `E3004`, não três.
- **Alternativas**: exceção no primeiro erro (contraria D-12); tipo "poison"
  próprio (inventa um tipo que não existe em `CliteType`). Descartadas.

## R3 — Códigos de erro

| Caso | Código | Base |
| --- | --- | --- |
| operando/tipos inválidos em binário (`1 + 2.0`, `true + 1`, `2.0 % 1.0`) | `E3004` | docs/06 §3 |
| unário inválido (`!1`, `-true`) e cast de tipo não aceito (`int(true)`) | `E3006` | docs/06 §3 + Q1 da spec |
| `bool(...)` | `E3007` | D-07 |
| índice de array não `int` | `E3008` | docs/06 §3 |
| array sem índice (`v`) ou índice em escalar (`x[0]`) | `E3009` | D-17 (lacuna de docs/06) |

## R4 — Posição do diagnóstico

- **Decisão**: usar `line`/`column` do nó que viola a regra.
- **Racional**: o parser grava a posição do **token do operador** em `Binary` e
  `Unary` (`src/clite/parser/parser.py`), então "posição do operador" sai de
  graça; `Convert` usa a posição do tipo convertido.
- **Alternativas**: posição do operando esquerdo (menos intuitiva). Descartada.

## R5 — Tabela de regras (A.5–A.6)

| Operadores | Exigência | Resultado |
| --- | --- | --- |
| `+ - * /` | `int`/`int` ou `float`/`float` | o próprio tipo |
| `%` | `int`/`int` | `int` |
| `< <= > >= == !=` | mesmo tipo dos dois lados (inclusive `bool`/`char`) | `bool` |
| `&& \|\|` | `bool`/`bool` | `bool` |
| `!` | `bool` | `bool` |
| `-` (unário) | `int` ou `float` | o próprio tipo |
| `int(x)` | `float`/`char` | `int` |
| `float(x)`, `char(x)` | `int` | o alvo |
| `bool(x)` | — | `E3007` |

## R6 — Escopo da fatia

- **Decisão**: só expressões; `check(program)` e comandos ficam no #14.
- **Racional**: o ticket recorta a fatia e o #14 depende deste módulo; o
  `TypeChecker` nasce com a assinatura que o #14 vai consumir.
