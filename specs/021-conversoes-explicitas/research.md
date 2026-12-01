# Research: Conversões explícitas int/float/char

**Spec**: [spec.md](spec.md) · **Data**: 2026-12-01 · **Status**: sem dúvidas abertas

## R1. Faixa válida de `char(n)`

- **Decisão**: ASCII completo, `0 ≤ n ≤ 127`.
- **Rationale**: cobre exatamente os caracteres que literais `char` já aceitam
  (imprimíveis + `\t` `\r` `\n`), tem bordas simples de testar (0 e 127) e é um
  único intervalo fácil de documentar e explicar.
- **Alternativas consideradas**:
  - *Imprimível 32–126*: rejeitada — proibiria `char(10)` = `\n`, que os
    escapes dos literais permitem (inconsistência interna).
  - *Faixa Unicode*: rejeitada — sem base no livro; `docs/01` §2 define `char`
    como ASCII.
- **Registro**: vira **D-22** em `docs/05`; `docs/01` §7.6/§8 e `docs/06` §3 no
  mesmo PR (FR-005).

## R2. Onde validar a faixa

- **Decisão**: na **execução** (avaliador), não na fase semântica.
- **Rationale**: a validade de **tipo** do operando já é semântica (`E3006`,
  D-18); a faixa depende do **valor** em tempo de execução, como `E4002`
  (divisão por zero) e `E4003` (limites de array). Política de erros: D-12.
- **Alternativas consideradas**: dobrar `int` variável vs literal no checker
  (rejeitada: duplicaria fases e quebraria o contrato do avaliador).

## R3. Consolidação dos testes

- **Decisão**: migrar os testes de **avaliação** de conversão de
  `test_expression_eval.py` (`CONVERSION_CASES` +
  `test_conversion_when_accepted_by_checker`) para o novo
  `tests/unit/interpreter/test_casts.py`, adicionando `char(65)`→`'A'` e os
  casos `E4004`.
- **Rationale**: o comando de verificação da issue #21 aponta para
  `test_casts.py`; precedentes: 018 criou `test_arrays.py` por fase, 005 evitou
  duplicação de cobertura.
- **Alternativas consideradas**: estender `test_expression_eval.py` (rejeitada:
  o comando da issue continuaria apontando para arquivo inexistente).

## R4. Estado atual verificado (`main` `a499156`)

- Parsing pronto: `CONVERSION_TYPES` → nó `Convert` (`parser.py`).
- Checagem pronta: `CONVERSIONS` + `E3006`/`E3007` (`checker.py`, D-07/D-18).
- Avaliação feliz pronta: `evaluator.py:242-253` (`int`, `float`, `char`).
- **Gap**: `chr(number)` sem faixa; comentário `# fora de ASCII: ticket 021` em
  `evaluator.py:252`; `E4004` inexistente em src/tests.
- Consequência: nenhuma mudança em lexer, parser ou checker.
