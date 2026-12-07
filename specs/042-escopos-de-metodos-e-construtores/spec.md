# Especificação: escopos-de-metodos-e-construtores
Branch: `fix/042-escopos-de-metodos-e-construtores` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/84 · 07/12/2026

## Objetivo e conceito
Métodos/construtores não enxergam variáveis de main.
Escopo léxico e resolução de nomes: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: Métodos/construtores não enxergam variáveis de main.
- FR-002: Parâmetros/locais duplicados e colisões com campos são rejeitados.
- FR-003: Campos próprios/herdados funcionam com e sem this.

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
