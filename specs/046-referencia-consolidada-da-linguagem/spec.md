# Especificação: referencia-consolidada-da-linguagem
Branch: `docs/046-referencia-consolidada-da-linguagem` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/88 · 07/12/2026

## Objetivo e conceito
Gramática, manual, tutorial e README descrevem o comportamento validado.
Especificação executável e rastreabilidade: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: Gramática, manual, tutorial e README descrevem o comportamento validado.
- FR-002: Exemplos e EBNF incluem construtores, postfix e restrições atuais.
- FR-003: Cada cenário novo possui teste e demonstração reproduzível.

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
