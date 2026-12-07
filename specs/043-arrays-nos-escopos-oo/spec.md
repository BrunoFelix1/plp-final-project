# Especificação: arrays-nos-escopos-oo
Branch: `fix/043-arrays-nos-escopos-oo` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/85 · 07/12/2026

## Objetivo e conceito
Arrays locais de métodos/construtores e campos são resolvidos no contexto correto.
Ambientes de execução e arrays: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: Arrays locais de métodos/construtores e campos são resolvidos no contexto correto.
- FR-002: Leitura/escrita preserva tipos, undef e limites E4003.
- FR-003: Arrays de objetos continuam proibidos.

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
