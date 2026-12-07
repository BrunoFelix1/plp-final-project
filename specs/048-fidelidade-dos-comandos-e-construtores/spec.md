# Especificação: fidelidade-dos-comandos-e-construtores
Branch: `fix/048-fidelidade-dos-comandos-e-construtores` · Ticket: https://github.com/BrunoFelix1/plp-final-project/issues/97 · 07/12/2026

## Objetivo e conceito
Chamadas como this.metodo() e obj.campo.metodo() funcionam como comandos.
Fidelidade da gramática e contratos de construtores: a semântica precisa corresponder ao que o programa observa.

## Cenário P1
Como estudante, executo um programa CLite e comparo seu resultado com a definição.
- FR-001: Chamadas como this.metodo() e obj.campo.metodo() funcionam como comandos.
- FR-002: Rejeitar unários consecutivos sem parênteses, conforme a gramática normativa.
- FR-003: Rejeitar construtor com tipo de retorno (E3114) e chamada fora de new (E3115).

## Aceite
- SC-001: todos os cenários do ticket têm evidência reproduzível.
- SC-002: casos inválidos terminam com código e posição; casos válidos preservam o resultado.
- SC-003: suíte completa, lint, tipos e números mágicos passam.

## Limites, riscos e referências
- Fora: expansão da linguagem e dependências de runtime.
- Riscos: regressão v1 e contratos divergentes; mitigar com conformidade e docs.
- Referências: docs/01, docs/02, docs/06 e leitura indicada no ticket.
- Autorização do mantenedor: SDD completo, commits/merge/publicação e formatação limitada.
