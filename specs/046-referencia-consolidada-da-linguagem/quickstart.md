# Verificação
```bash
uv sync --frozen
uv run pytest
uv run clite run examples/oo/polimorfismo.clite
```
Esperado: suíte verde; demonstração imprime 1, 2 e 0.
