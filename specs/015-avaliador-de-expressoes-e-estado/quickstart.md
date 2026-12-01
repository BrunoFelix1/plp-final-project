# Quickstart: verificar o ticket 015

```bash
uv run pytest tests/unit/interpreter/test_expression_eval.py -q   # teste do ticket
make check                                                       # ruff + mypy + pytest
make magic                                                       # números mágicos
```

No Windows sem `make`:

```bash
uv run ruff check .
uv run mypy src
uv run pytest -q
uv run python -m tools.magic_numbers src tests tools scripts
```

## Conferência manual

```bash
uv run python -c "from clite.parser.parser import Parser; \
from clite.interpreter.evaluator import Evaluator; from clite.values import State; \
print(Evaluator().evaluate(Parser('-7 / 2').parse(), State.initial([])))"
# IntValue(value=-3, ...)
```

| Critério do ticket | Expressão | Esperado |
| --- | --- | --- |
| aritmética | `2 * (3 + 4)`, `7 / 2`, `-7 / 2` | 14, 3, -3 |
| curto-circuito | `false && (1 / 0 == 0)` / `true \|\| (1 / 0 == 0)` | `false` / `true` |
| undef | `x + 1` com `x` não atribuído | `E4001` |
| divisão por zero | `1 / 0` | `E4002` |
