# Especificação: impressao-de-objetos
Branch: `fix/045-impressao-de-objetos` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/87 · 07/12/2026

## Objetivo e conceito
Imprimir Classe{ campo=valor, … } em ordem base→derivada.
Representação observável de objetos e identidade: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: Imprimir Classe{ campo=valor, … } em ordem base→derivada.
- FR-002: Imprimir undef e arrays; preservar saída dos primitivos.
- FR-003: Referências circulares usam Classe{...}, sem traceback ou endereços.

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
