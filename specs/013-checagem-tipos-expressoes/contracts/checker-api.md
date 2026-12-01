# Contrato: `clite.semantic.checker`

Módulo interno consumido pelo checker de comandos (#14), pela CLI `check` e
pelos testes. Depende só de `clite.ast` e `clite.symbols`.

```python
from clite.ast import nodes
from clite.symbols import SymbolTable

CliteType = nodes.CliteType  # "int" | "float" | "char" | "bool"

class TypeChecker:
    def __init__(self, symbols: SymbolTable) -> None: ...

    def check_expression(self, expression: nodes.Expression) -> CliteType | None: ...

    @property
    def annotations(self) -> dict[nodes.Expression, CliteType]: ...

    @property
    def errors(self) -> list[SemanticError]: ...
```

## Garantias

| # | Garantia |
| --- | --- |
| C1 | `check_expression` nunca levanta `SemanticError`; erros vão para `errors` (D-12). |
| C2 | Devolve `None` **somente** quando o nó ou um descendente já gerou diagnóstico. |
| C3 | Todo nó com retorno não nulo aparece em `annotations` com o mesmo tipo. |
| C4 | `annotations` e `errors` são cópias; mutá-las não altera o checker. |
| C5 | Chamadas repetidas acumulam: o consumidor lê `errors` ao final da unidade. |
| C6 | A posição do diagnóstico é a do nó infrator (`Binary`/`Unary` apontam o operador). |

## Fora do contrato

- `check(program)` e checagem de comandos (#14).
- Recuperação sintática, execução e estado de variáveis.
- Ordem de avaliação: o checker só percorre a árvore.

## Exemplo de uso

```python
checker = TypeChecker(symbols)
tipo = checker.check_expression(expressao)   # "int" | None
for erro in checker.errors:
    print(erro)  # erro E3004 (linha 3, coluna 6): ...
```
