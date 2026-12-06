# Converge: release v1.0.0 e demonstração

**Ticket:** `chore: 035`  
**Resultado:** pronto para revisão e PR; nenhuma ação de publicação foi feita.

## Cobertura do plano

| Item | Resultado |
|---|---|
| Integração #24 e #34 sobre #32 | commits `07b3e6d` e `c19fae2`, sem conflitos pendentes |
| Versão | `pyproject.toml`, `uv.lock`, pacote e CLI em `1.0.0` |
| Documentação | changelog, demo, README, manual/tutorial e `docs/01` alinhados |
| Exemplos | núcleo/OO válidos executam; léxico válido tokeniza; erros falham como esperado |
| Release | tag/release apenas no procedimento pós-merge de `docs/demo.md` |

## Evidências

- `make check`: **508 passed**, Ruff e mypy sem erros.
- `make magic`: **Nenhum número mágico encontrado**.
- `git diff --check`: **passou**.
- `uv run clite --version`: **clite 1.0.0**.
- `uv run pytest -m conformance -q`: **13 passed**.
- Demo: `examples/nucleo/ola.clite` e os três `examples/oo/*.clite` passaram
  em `check` e `run`; três exemplos léxicos válidos passaram em `tokens` e os
  dois `erro_*.clite` produziram erro não-zero intencional.

## Pendências pós-aprovação

- Criar `v1.0.0` e a GitHub Release somente após o merge, usando os comandos
  reproduzíveis no §5 de `docs/demo.md`.
- Mover o ticket #35 para **In Review** depois da abertura do PR; o assignee
  `BiancaAmaralUpe` permanece preservado.
