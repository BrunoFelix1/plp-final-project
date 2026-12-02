# Contrato: arrays em execução

## `clite.values`

```python
@dataclass(frozen=True)
class ArrayValue:
    element_type: CliteType
    elements: tuple[Value, ...]

    @property
    def size(self) -> int: ...
```

`type_of(ArrayValue) -> CliteType` devolve `element_type`.

## `clite.values.State`

```python
@classmethod
def initial(cls, declarations: Iterable[Declaration]) -> State: ...

def get(self, name: str) -> Value: ...          # pode ser ArrayValue
def set(self, name: str, value: Value) -> None: ...
def snapshot(self) -> dict[str, Value]: ...
```

`initial` aloca `ArrayDecl` com `size` posições `Undef(type)`.

## `clite.interpreter.evaluator.Evaluator`

| Situação | Resultado |
| --- | --- |
| `evaluate(ArrayRef)` válido | valor da posição, tipo do elemento |
| `evaluate(ArrayRef)` com posição `Undef` | `E4001` na posição do `ArrayRef` |
| `ArrayRef` com índice fora de `[0, size)` | `E4003` na posição do `ArrayRef` |
| `execute(Assign(ArrayRef, …))` válido | grava com `_widen` no tipo do elemento |
| `Assign(ArrayRef)` com erro na fonte | `E4002`/`E4001`; array não muda |
| `ArrayValue` ausente com checker pulado | `E9000` "expressão não checada" |

## Garantias

- Faixa é validada antes de ler ou gravar; o índice é avaliado antes da fonte.
- O executor não repete a checagem de tipos (`E3008` é do checker).
- `run(program)` devolve o estado final com arrays no `snapshot()`.
- Nenhuma mudança no parser: `int v[n];` e `int v[];` continuam `E2001`.

## Exemplo de estado

```text
int v[2]; v[0] = 1;
snapshot["v"] == ArrayValue("int", (IntValue(1), Undef("int")))
```
