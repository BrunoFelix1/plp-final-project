# Data Model: valores e estado (`src/clite/values.py`)

Todos os valores são `@dataclass(frozen=True)`, como os nós da AST (009).

| Entidade | Campos | Observação |
| --- | --- | --- |
| `IntValue` | `value: int` | sem limite de tamanho (Python) |
| `FloatValue` | `value: float` | IEEE 754, exceto divisão por zero (D-20) |
| `BoolValue` | `value: bool` | `false < true` |
| `CharValue` | `value: str` | exatamente 1 caractere |
| `Undef` | `type: CliteType` | "sem valor" de um tipo; ler gera `E4001` |

Uniões:

- `DefinedValue = IntValue | FloatValue | BoolValue | CharValue` (o que `evaluate` devolve).
- `Value = DefinedValue | Undef` (o que o estado guarda).

## State

| Operação | Comportamento |
| --- | --- |
| `State.initial(declarations)` | cada `VarDecl` começa como `Undef(decl.type)` (`docs/01` §8); `ArrayDecl` é ignorado até o 018 |
| `get(name) -> Value` | devolve o valor atual; o nome existe (o checker garante) |
| `set(name, value)` | troca o valor; é o contrato usado pelo 016 |
| `snapshot() -> dict[str, Value]` | cópia para inspeção (testes, `--dump-state` no 017) |

Escopo único (D-06): o estado é um único mapa plano, nome → valor.
`State` é mutável por dentro (o 016 vai atribuir), mas só via `set`.
