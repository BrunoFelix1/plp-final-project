# Data Model: arrays em execução

## `ArrayValue` (`src/clite/values.py`)

| Campo | Tipo | Regra |
| --- | --- | --- |
| `element_type` | `CliteType` | tipo declarado dos elementos (`int`, `float`, `char`, `bool`) |
| `elements` | `tuple[Value, ...]` | posições `0..size-1`; começa com `Undef(element_type)` |

- `frozen=True`: gravar produz outro `ArrayValue`; snapshots não compartilham mutação.
- `size` é `len(elements)`; não há `length` na linguagem (D-11).
- `Value = DefinedValue | Undef | ArrayValue`; `type_of(ArrayValue)` devolve
  `element_type` para manter o contrato do 016.

## `State`

| Operação | Antes (015/016) | Depois (018) |
| --- | --- | --- |
| `State.initial(declarations)` | só `VarDecl` | `VarDecl` → `Undef(t)`; `ArrayDecl` → `ArrayValue(t, (Undef(t), ...))` |
| `get(nome)` | valor simples | pode devolver `ArrayValue` |
| `set(nome, valor)` | valor simples | também aceita `ArrayValue` |
| `snapshot()` | cópia do mapa | igual; valores continuam imutáveis |

## Invariantes

1. Todo `ArrayValue` tem `len(elements) == size` e todos os elementos são do
   `element_type` (ou `Undef(element_type)` antes da primeira escrita).
2. Nenhum acesso usa índice fora de `[0, size)`; a violação vira `E4003` antes de
   qualquer leitura ou escrita.
3. Depois de `v[i] = e`, `type_of(v.elements[i]) == v.element_type` (alargamento
   `int → float` e `char → int` da D-19).

## Tabela de escrita

| Elemento | Fonte | Gravado |
| --- | --- | --- |
| `float` | `IntValue(n)` | `FloatValue(float(n))` |
| `int` | `CharValue(c)` | `IntValue(ord(c))` |
| qualquer | mesmo tipo | o próprio valor |

Pares fora da tabela já foram rejeitados pelo checker com `E3003`.
