# Research: Avaliador de expressões e estado

## R1 — Divisão inteira truncada em direção a zero

- **Decision**: `q = abs(a) // abs(b)`, negado se `(a < 0) != (b < 0)`.
- **Rationale**: o `//` do Python arredonda para baixo (`-7 // 2 == -4`), mas CLite
  quer `-3` (`docs/06` §4). `int(a / b)` passa por `float` e perde precisão em inteiros grandes.
- **Alternatives**: `math.trunc(a / b)` (mesmo problema do float); `//` puro (resultado errado).

## R2 — Resto com o sinal do dividendo (D-08)

- **Decision**: `a - b * q`, com o `q` de R1 (`-7 % 2 == -1`; `7 % -2 == 1`).
- **Rationale**: é a definição de C/Java e mantém `a == b*q + r`.
- **Alternatives**: `%` do Python (`-7 % 2 == 1`, sinal do divisor) e `math.fmod` (float).

## R3 — Divisão por zero em `float` → **D-20**

- **Decision**: `/` ou `%` com divisor zero (`0` ou `0.0`) gera `E4002`.
- **Rationale**: decisão do usuário. Regra única e testável; o Python já recusa
  `1.0 / 0.0`, e não é preciso imprimir `inf`/`nan`.
- **Alternatives**: IEEE 754 à risca (`inf`/`nan`), descartado.

## R4 — Erro de execução

- **Decision**: `RuntimeCliteError(line, column, message, code)` em `evaluator.py`,
  com a mensagem `erro E4001 (linha L, coluna C): ...`.
- **Rationale**: mesmo padrão da `LexicalError` (`lexer/lexer.py`) e da `SemanticError`
  (`symbols.py`); D-12 (execução para no primeiro erro). O nome vem do `docs/03` §4.4.
- **Alternatives**: criar em `errors.py` agora (é o ticket 019).

## R5 — Curto-circuito (Tucker §7.2.3)

- **Decision**: avaliar o esquerdo; em `&&` com `false` ou `||` com `true`, devolver
  sem avaliar o direito.
- **Rationale**: `a && b ≡ if a then b else false` (`docs/01` §8).

## R6 — Comparação de `bool` e `char`

- **Decision**: comparar os valores Python (`False < True`; strings de 1 caractere ASCII).
- **Rationale**: a ordem do `str` de 1 caractere é a ordem do código, e `false < true`
  vem de `docs/01` §8.
