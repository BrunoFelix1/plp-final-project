# Quickstart: validar arrays (ticket 018)

## Pré-requisitos

- Branch `feat/018-arrays-declaracao-acesso-e-limites` sobre a `main` (com 016).
- Ambiente: `uv sync`.

## Comandos

```bash
uv run pytest tests/unit/interpreter/test_arrays.py -q
uv run pytest tests/unit/interpreter -q
uv run pytest tests/unit/parser/test_program.py -q
uv run pytest -q
uv run ruff check .
uv run mypy src
uv run python -m tools.magic_numbers src tests tools scripts
```

## Cenários esperados

| Cenário | Evidência |
| --- | --- |
| `int v[10];` aloca dez `undef` | `snapshot()["v"].size == 10` e todos `Undef("int")` |
| `v[0] = 1; x = v[0];` | `v[0]` e `x` valem 1 |
| `v[10]` e `v[-1]` | `RuntimeCliteError` `E4003` |
| `v[1.0]` | checker devolve `E3008`, nada executa |
| `int v[n];` e `int v[];` | `ParserError` `E2001` |
| `float f[2]; f[0] = 1;` | posição vira `FloatValue(1.0)` |
| posição `undef` lida | `E4001`; gravar nela funciona |
| `int v[0]; v[0] = 1;` | `E4003` (D-21) |

## Critério de aceite

Os quatro itens de “Pronto quando” do ticket #18 e os seis itens da verificação
técnica aparecem em `tests/unit/interpreter/test_arrays.py`; `make check` e
`make magic` verdes. Commits só com a ordem do usuário (AGENTS.md §5.7).
