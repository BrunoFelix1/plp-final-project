# Quickstart (ticket 019)

```bash
uv run pytest tests/unit/test_errors.py -q     # verificação do ticket
uv run pytest -q                                # nada regride
uv run ruff check . && uv run ruff format --check . && uv run mypy src
```

Manual (dois erros, um `;` esquecido em cada comando):

```bash
printf 'int main() {\n  x = 1\n  y = 2\n}\n' > /tmp/dois.clite
uv run python -m clite parse /tmp/dois.clite                 # 1 erro, exit 1
uv run python -m clite parse /tmp/dois.clite --max-errors 2  # 2 erros, exit 1
```

Esperado: linhas `erro E2001 (linha L, coluna C): ...`, sem `Traceback`.
