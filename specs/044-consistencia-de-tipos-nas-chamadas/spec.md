# Especificação: consistencia-de-tipos-nas-chamadas
Branch: `fix/044-consistencia-de-tipos-nas-chamadas` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/86 · 07/12/2026

## Objetivo e conceito
Converter int para float e char para int nos argumentos e retornos atribuíveis.
Segurança de tipos, coerção e substituibilidade: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: Converter int para float e char para int nos argumentos e retornos atribuíveis.
- FR-002: Rejeitar override primitivo incompatível (E3105), classe ausente (E3117) e valor void (E3118).
- FR-003: Validar retornos e operadores; return vazio em main encerra normalmente.

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
