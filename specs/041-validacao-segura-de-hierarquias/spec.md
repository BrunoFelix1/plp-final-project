# Especificação: validacao-segura-de-hierarquias
Branch: `fix/041-validacao-segura-de-hierarquias` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/83 · 07/12/2026

## Objetivo e conceito
Ciclos com métodos e ancestrais ausentes terminam com E3102.
Validação de grafos de herança: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: Ciclos com métodos e ancestrais ausentes terminam com E3102.
- FR-002: Não percorrer a hierarquia após falha estrutural.
- FR-003: Confirmar código e posição pela CLI com timeout portátil.

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
