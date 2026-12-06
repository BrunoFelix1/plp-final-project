# Plano: gate de cobertura e qualidade

**Ticket:** #24 · **Objetivo:** impor cobertura mínima e gate único no CI.

## Decisões

| Área | Decisão | Evidência |
| --- | --- | --- |
| Cobertura | `pytest-cov`, linhas + branches, `fail_under = 85` | `pyproject.toml` |
| CI | manter `make check` e acrescentar comando de cobertura | `.github/workflows/ci.yml` |
| Guia local | documentar `uv run pytest --cov --cov-report=term-missing` junto dos checks | `README.md` |

## Implementação

1. Adicionar o limiar ao bloco `tool.coverage.report`; a configuração será aplicada
   pelo plugin quando a suíte for executada com `--cov`.
2. Acrescentar ao job existente uma etapa explícita de cobertura, sem duplicar lint,
   tipos e testes já executados por `make check`.
3. Atualizar a seção de verificação do README para Linux/macOS e Windows.

## TDD e validação

- RED: executar a cobertura com configuração temporariamente exigente e confirmar
  que o processo falha pelo limiar; não manter essa alteração.
- GREEN: executar `uv run pytest --cov --cov-report=term-missing` e confirmar ≥85%.
- Regressão: `make check`, `make magic` e inspeção do YAML/README.

## Constituição

- Atende aprendizado, edição cirúrgica, qualidade mensurável e branch verde.
- Não altera gramática, código do interpretador ou dependências de runtime.

## Riscos

- A cobertura pode variar com novos módulos; o limiar explícito torna a regressão visível.
- A falha deliberada no GitHub não é reproduzível sem publicar commit vermelho; será
  reportada como “a preencher” se não houver evidência segura.
