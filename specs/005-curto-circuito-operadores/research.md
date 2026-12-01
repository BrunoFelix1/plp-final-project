# Research: Curto-circuito e operadores não associativos

Decisões do plano. Todas partem do código já na `main` (PRs #10, #11 e #58),
de `docs/01` §5/§8 e do comentário de verificação na issue #22.

## D1. Código de produção

- **Decisão**: nenhuma mudança prevista em `evaluator.py` ou `parser.py`.
- **Por quê**: `_logical` já implementa `&&`/`||` com curto-circuito e
  `parse_relational` já rejeita encadeamento com `E2001`.
- **Alternativas**: reimplementar — duplicaria comportamento e arriscaria
  regressão sem ganho.

## D2. Onde ficam os testes

- **Decisão**: ampliar `tests/unit/parser/test_expression.py` e
  `tests/unit/interpreter/test_expression_eval.py`.
- **Por quê**: já cobrem, respectivamente, encadeamento e curto-circuito; criar
  os arquivos do ticket duplicaria casos.
- **Alternativas**: criar `test_non_assoc.py` e `test_short_circuit.py` — mais
  arquivos, mesma cobertura; descartado.

## D3. Caso `a <= b >= c`

- **Decisão**: adicionar ao `parametrize` existente de comparadores encadeados.
- **Por quê**: é a combinação que o ticket cita e a única sem caso; o parser já
  levanta `E2001` no segundo operador relacional.
- **Alternativas**: criar teste dedicado — sem ganho.

## D4. Caso `false || (1 / 0 == 0)`

- **Decisão**: adicionar ao `parametrize` de divisão por zero, com a coluna 13
  numa constante nomeada (`FALSE_OR_DIVISION_OPERATOR_COLUMN`).
- **Por quê**: prova o lado simétrico — quando o esquerdo não decide, o direito
  é avaliado e o erro acontece.
- **Alternativas**: confiar só no caso `true &&` — deixaria a metade `||` sem
  prova.

## D5. Efeito colateral do ticket

- **Decisão**: substituir `x = 1; false && (x = 2 == 2);` pela prova
  `false && x > 0` com `x` indefinido (já coberta).
- **Por quê**: `=` é comando, não expressão; o exemplo não é CLite válido. A
  ausência de `E4001` prova que o direito não foi lido.
- **Alternativas**: manter o exemplo — teste impossível de escrever.

## D6. Documentação

- **Decisão**: não alterar `docs/01`.
- **Por quê**: §5 já explica a decisão herdada de Ada e §8 já define
  `a && b = if a then b else false`.
- **Alternativas**: repetir o racional em `docs/05` — sem decisão nova (D-NN).
