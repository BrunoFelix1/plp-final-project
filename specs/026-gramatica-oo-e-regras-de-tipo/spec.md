# Especificação: gramática OO e regras de tipo

**Ticket:** docs: 026 · **Base:** `docs/025-relatorio-de-lacunas-e-decisoes`

## Objetivo

Revisar e fechar o desenho documental da CLite-OO antes de qualquer código,
mantendo `docs/02` como alvo da v2 e `docs/01` como descrição do que está
implementado. O ticket não altera lexer, parser, AST, checker ou interpretador.

## Requisitos verificáveis

- EBNF define classes, campos, métodos, parâmetros, argumentos, `new`, `this`,
  acesso, chamadas, `return` e `print` sem produção não definida.
- Regras OO-1–OO-11 registram unicidade, herança, override, subtipagem, retorno,
  acesso estático e colisões de nomes.
- Ambiguidades `Id(`, `new`, alvo de atribuição e `void` são explicitadas.
- Escopo negativo (abstract, construtor, overload, `null`, arrays de objetos e
  funções de topo) permanece compatível com D-09, D-10, D-11 e D-15.
- `docs/01` §12 continua governando a promoção incremental da v2; `docs/05`
  não recebe decisão nova.

## Verificação

Revisão cruzada de `docs/01`–`docs/06`, `uv run pytest -m conformance -q`,
`make check`, `make magic` e `git diff --check`.
