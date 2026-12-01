# Quickstart: checagem de tipos de expressões (013)

## Pré-requisitos

```bash
uv sync
```

## Validar a fatia

```bash
uv run pytest tests/unit/semantic/test_expression_types.py -q   # foco do ticket
uv run pytest -q                                                # suíte inteira
uv run mypy src && uv run ruff check .                          # qualidade
```

## Cenários (o que cada teste prova)

| Cenário | Entrada (AST) | Esperado |
| --- | --- | --- |
| Aritmética homogênea | `1 + 2`, `1.0 * 2.0` | `int`, `float` |
| Mistura de tipos | `1 + 2.0` | `E3004` na posição do operador |
| `bool` em aritmética | `true + 1` | `E3004` |
| `%` em float | `2.0 % 1.0` | `E3004` |
| Relacional | `1 < 2`, `'a' <= 'b'` | `bool` |
| Relacional misto | `1 < 2.0` | `E3004` |
| Lógico | `true && false` | `bool` |
| Lógico com int | `1 && true` | `E3004` |
| Unários válidos | `!true`, `-2.0` | `bool`, `float` |
| Unários inválidos | `!1`, `-true` | `E3006` |
| Casts válidos | `int(3.5)`, `float(2)`, `char(65)` | `int`, `float`, `char` |
| Cast inválido | `int(true)` | `E3006` |
| `bool()` | `bool(1)` | `E3007` |
| Índice | `v[1.0]` | `E3008` |
| Array sem índice | `v` (array) | `E3009` |
| Índice em escalar | `x[0]` | `E3009` |
| Nome ausente | `y + 1` | `E3001` (#12) |
| Acumulação | `(1 + 2.0) * (true + 1)` | dois `E3004` |
| Cascata | `(1 + 2.0) * 3` | um `E3004` só |

## Resultado esperado

- Todos os cenários verdes em `test_expression_types.py`.
- Cada erro traz código, linha e coluna: `erro E3004 (linha 3, coluna 6): ...`.
- `make check` verde (no Windows, os quatro comandos `uv run`).

## Referências

- Regras: [data-model.md](./data-model.md) · contrato: [contracts/checker-api.md](./contracts/checker-api.md).
- Livro: Tucker e Noonan §6.1, §6.3 e Apêndice A.3; Compiladores §6.5.
