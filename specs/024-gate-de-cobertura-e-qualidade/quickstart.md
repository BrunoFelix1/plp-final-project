# Validação rápida

Na raiz do repositório:

```bash
uv sync --frozen
make check
uv run pytest --cov --cov-report=term-missing
make magic
```

Resultado esperado: lint, tipos, testes e números mágicos passam; a cobertura
total é no mínimo 85%. Para revisar o CI, confirme no workflow as etapas de
`make check` e cobertura sob `pull_request` para `main`.
