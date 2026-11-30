# Feature Specification: Parser de expressões

**Feature Branch**: `feat/010-parser-de-expressoes` · **Status**: Implementado
**Input**: ticket `feat: 010 - parser-de-expressoes` (issue #10) · depende de #9
**Nota**: spec escrita depois da implementação, para registrar o conceito e a verificação.

## Conceito (projeto acadêmico)

**Precedência e associatividade como código** (Tucker e Noonan §2.1.4 e §3.3.2;
Compiladores §4.3–4.4). No parser descendente recursivo cada nível da gramática
de `docs/01` §3 vira um método, e quem chama mais fundo prende mais forte:
`parse_or → parse_and → parse_equality → parse_relational → parse_additive →
parse_multiplicative → parse_unary → parse_primary`. Laços `while` dão
associatividade à esquerda; um `if` único (sem laço) torna `==` e `<` **não
associativos**, então `a < b < c` é rejeitado em vez de avaliado em cadeia.
**Por que importa**: sem isso `2 + 3 * 4` vira `(2 + 3) * 4` e a AST nasce errada.
**Como verificar**: os testes inspecionam a forma da árvore (operador e filhos),
não só aceitam ou recusam o texto.

## Cenários e critérios de aceite

| # | Entrada | Resultado esperado | Teste |
| --- | --- | --- | --- |
| 1 | `2 + 3 * 4` | raiz `+` com filho direito `Binary('*')` | `test_multiplicacao_antes_da_soma` |
| 2 | `(2 + 3) * 4` | raiz `*` com filho esquerdo `Binary` (parênteses não viram nó) | `test_parenteses_alteram_precedencia` |
| 3 | `10 - 3 - 2` | raiz `-` com filho esquerdo `Binary('-')` (esquerda) | `test_subtracao_associativa_esquerda` |
| 4 | `a < b < c`, `a == b == c` | `ParserError` `E2001` | `test_comparacoes_encadeadas_geram_erro` |
| 5 | `-x`, `!ok` | `Unary` com o operador certo | `test_operadores_unarios` |
| 6 | `int(3.5)` | `Convert` com `target_type == 'int'` | `test_conversao_tipo` |
| 7 | `v[i]` | `ArrayRef` com nome `v` e índice `VarRef('i')` | `test_referencia_array` |

## Requisitos

- **FR-001**: Cobrir `Expressão` de `docs/01` §3, do `||` até `Primário` (literais, `Identificador [ [ Expressão ] ]`, `( Expressão )`, `Tipo ( Expressão )`).
- **FR-002**: Montar a AST só com os nós do ticket 009; todo nó carrega linha e coluna do token do operador ou do início.
- **FR-003**: Erro sintático MUST ser `ParserError` com código `E2001`, linha e coluna.
- **FR-004**: O parser MUST NOT validar tipos nem executar; `bool(x)` é aceito aqui e recusado pela semântica (D-07).

## Verificação

```bash
uv run pytest tests/unit/parser/test_expression.py -q
make check   # no Windows: ruff check, ruff format --check, mypy src, pytest
```

## Fora de escopo

1. Comandos, declarações e programa (ticket 011).
2. Checagem de tipos e execução.
3. Códigos de erro distintos por causa (hoje todo erro sintático usa `E2001`).

## Referências

`docs/01` §3 e §5 · `docs/03` §2 · `docs/05` D-02, D-07 · issue #10
