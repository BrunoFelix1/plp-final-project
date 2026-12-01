# Research: arrays em execução (ticket 018)

## R1 — Representação do array

- **Decision**: `ArrayValue` `frozen` com `element_type: CliteType` e
  `elements: tuple[Value, ...]`; a escrita cria outro `ArrayValue` com o elemento
  trocado. O `State` continua um mapa plano `nome → Value`.
- **Rationale**: mantém a imutabilidade dos valores (D-02), evita alias entre
  `snapshot()` e estado e deixa `--dump-state` (017) uniforme.
- **Alternatives**: lista mutável no `State` (alias e snapshot inconsistente);
  dicionário separado `arrays` (quebra o mapa único e o dump).

## R2 — Checagem de faixa

- **Decision**: o `Evaluator` valida `0 ≤ índice < array.size` imediatamente antes
  de ler ou gravar; violação é `E4003` na posição do `ArrayRef`.
- **Rationale**: `docs/01` §8 e D-11 tratam faixa como erro de execução; a posição
  do acesso é a mais útil para o usuário.
- **Alternatives**: `E4003` na posição do índice (confunde com índice `undef`);
  validar no `State` (mistura dado com semântica).

## R3 — Tipo do índice

- **Decision**: o executor só aceita `IntValue`; `float`/`char`/`bool` já foram
  barrados com `E3008` pelo checker. Se a checagem for pulada, `E9000`.
- **Rationale**: separação de fases (D-17); o executor não repete tipos.
- **Alternatives**: converter índice (contraria `docs/01` §7); duplicar `E3008`.

## R4 — Escrita e alargamento

- **Decision**: avaliar índice, validar faixa, avaliar a fonte e aplicar `_widen`
  ao tipo do elemento antes de substituir o `ArrayValue`.
- **Rationale**: D-19 vale para qualquer alvo; ordem esquerda→direita (`docs/01` §10).
- **Alternatives**: gravar sem alargar (`int[10]` guardaria `CharValue`); avaliar a
  fonte antes do índice (muda a ordem documentada).

## R5 — `undef` e tamanho zero

- **Decision**: ler posição `undef` é `E4001`; gravar é permitido. `int v[0];`
  aloca zero posições e qualquer acesso é `E4003` (D-21).
- **Rationale**: mesma regra de variável simples; tamanho fica literal positivo na
  declaração, mas o parser aceita `0` e a semântica precisa ser definida.
- **Alternatives**: rejeitar tamanho zero no checker (novo `E3xxx`, fora do ticket).

## R6 — Parser

- **Decision**: nenhuma mudança de código; adicionar testes de regressão para
  `int v[n];` e `int v[];` (`E2001`).
- **Rationale**: `parse_declaration` já exige `INT_LITERAL` entre colchetes.
- **Alternatives**: mover a validação para o checker (contraria “erro sintático”).

## R7 — Testes legados

- **Decision**: trocar as expectativas `E9000` de `test_expression_eval.py` e
  `test_statement_eval.py` pelo comportamento real; manter `E9000` só como
  “expressão não checada” e no CLI.
- **Rationale**: os testes de 015/016 documentavam um adiamento que termina aqui.
- **Alternatives**: manter `E9000` (contradiz o “Pronto quando” do ticket 018).
