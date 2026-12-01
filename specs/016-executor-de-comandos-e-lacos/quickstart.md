# Quickstart: verificar o ticket 016

```bash
uv run pytest tests/unit/interpreter/test_statement_eval.py -q   # teste do ticket
make check                                                      # ruff + mypy + pytest
make magic                                                      # números mágicos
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
from clite.interpreter.evaluator import Evaluator; \
p = Parser('int main() { int i; int s; i = 1; s = 0; while (i <= 10) { s = s + i; i = i + 1; } }').parse_program(); \
print(Evaluator().run(p).snapshot())"
# {'i': IntValue(value=11), 's': IntValue(value=55)}
```

| Critério do ticket | Programa | Esperado |
| --- | --- | --- |
| atribuição | `x = 1; x = x + 2;` | `x = 3` |
| if / while | ramo correto; soma 1..10 | `y = 1`; `s = 55` |
| bloco vazio | `{ }` | estado inicial (`undef`) |
| sem rechecagem | programa já checado | executor não chama o checker |
