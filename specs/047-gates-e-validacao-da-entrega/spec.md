# Especificação: gates-e-validacao-da-entrega
Branch: `chore/047-gates-e-validacao-da-entrega` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/89 · 07/12/2026

## Objetivo e conceito
CI executa todos os PRs em Linux/Windows e Python 3.12/3.13.
Qualidade, portabilidade e reprodutibilidade: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: CI executa todos os PRs em Linux/Windows e Python 3.12/3.13.
- FR-002: Lint, formatação, tipos, números mágicos e cobertura >=85% passam.
- FR-003: Instalar wheel em ambiente limpo e executar CLI, tutorial e demos.

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
