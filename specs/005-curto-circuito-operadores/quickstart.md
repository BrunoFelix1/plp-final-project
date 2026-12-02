# Quickstart: validar curto-circuito e não associativos

Guia de verificação. O comportamento esperado está em
[`data-model.md`](./data-model.md); o plano, em [`plan.md`](./plan.md).

## Pré-requisitos

```bash
uv sync
```

## 1. Teste do parser

```bash
uv run pytest tests/unit/parser/test_expression.py -q
```

Esperado: todos passando, incluindo `a <= b >= c` gerando `E2001`.

## 2. Teste do avaliador

```bash
uv run pytest tests/unit/interpreter/test_expression_eval.py -q
```

Esperado: todos passando, incluindo `false || (1 / 0 == 0)` gerando `E4002`.

## 3. Suíte completa

```bash
uv run pytest
```

Esperado: **347 passed** (345 atuais + 2 casos novos). O número pode variar se
outro PR entrar antes; o que importa é não haver falha.

## 4. Gate completo (mesmo do PR)

```bash
uv run ruff check .
uv run mypy src
uv run pytest
uv run python -m tools.magic_numbers src tests tools scripts
```

Esperado: lint e tipos sem achados, suíte verde, nenhum número mágico.

## Critério de pronto

- [ ] `a <= b >= c` produz `E2001`.
- [ ] `false || (1 / 0 == 0)` produz `E4002` na coluna 13.
- [ ] Os casos de curto-circuito que já existiam continuam verdes.
- [ ] Nenhum arquivo de `src/` foi alterado sem necessidade comprovada.
- [ ] O gate completo passa.
