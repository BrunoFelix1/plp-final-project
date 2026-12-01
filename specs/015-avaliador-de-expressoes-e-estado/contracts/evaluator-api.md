# Contrato: avaliador de expressões

## `clite.interpreter.evaluator`

```python
class RuntimeCliteError(Exception):
    code: str
    line: int
    column: int
    message: str
    # str(error) == "erro E4001 (linha L, coluna C): mensagem"


class Evaluator:
    def evaluate(self, expression: Expression, state: State) -> DefinedValue: ...
```

| Nó | Resultado |
| --- | --- |
| literal | o valor tipado correspondente |
| `VarRef` | `state.get(name)`; se `Undef` → `E4001` na posição do `VarRef` |
| `Binary` `+ - *` | mesmo tipo dos operandos (garantido pelo checker) |
| `Binary` `/` `%` | int: truncado (R1/R2); float: `/` comum; divisor zero → `E4002` no operador |
| `Binary` relacional | `BoolValue` |
| `Binary` `&&` `\|\|` | `BoolValue`, com curto-circuito |
| `Unary` `-` / `!` | negação numérica / lógica |
| `Convert` | `int(float)` trunca; `int(char)` = código; `float(int)`; `char(int)` = caractere |
| `ArrayRef` | `RuntimeCliteError` `E9000` "arrays: ticket 018" |
| combinação que o checker rejeita (ex.: `1 + true`, checker pulado) | `RuntimeCliteError` `E9000` "expressão não checada", nunca exceção do Python |

## Garantias

- Não altera o `state` nem a AST.
- Para no primeiro erro (D-12): nenhuma subexpressão é avaliada depois dele.
- Supõe expressão checada (#13); não repete a checagem de tipos.

## Exemplo

```python
expr = Parser("x + 1").parse()
state = State.initial([VarDecl("x", "int")])
Evaluator().evaluate(expr, state)  # RuntimeCliteError E4001 (linha 1, coluna 1)
state.set("x", IntValue(2))
Evaluator().evaluate(expr, state)  # IntValue(3)
```
