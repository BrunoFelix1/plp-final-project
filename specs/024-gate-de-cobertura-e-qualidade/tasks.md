# Tasks: gate de cobertura e qualidade

## Dependências

`T001` → `T002` → `T003` → `T004` → `T005`.

## Setup e RED

- [X] T001 Registrar baseline de `pytest --cov` e a evidência da tentativa de falha deliberada sem manter quebra.

## US1 — Verificação local

- [X] T002 [US1] Configurar `fail_under = 85` em `pyproject.toml` e validar o comando de cobertura.
- [X] T003 [US1] Atualizar `README.md` com os comandos locais equivalentes ao gate.

## US2 — Gate no CI

- [X] T004 [US2] Adicionar etapa explícita de `pytest --cov --cov-report=term-missing` em `.github/workflows/ci.yml`.

## Polish

- [X] T005 Executar `make check`, `make magic` e a cobertura; revisar diff restrito ao ticket.

## Estratégia

Implementar a menor configuração possível, manter `make check` inalterado e
validar o gate adicional no mesmo ambiente usado pelo CI.
