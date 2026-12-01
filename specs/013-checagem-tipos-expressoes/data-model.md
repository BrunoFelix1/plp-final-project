# Data model: checagem de tipos de expressões (013)

## Entidades

| Entidade | Campos | Regras |
| --- | --- | --- |
| `CliteType` | `"int" \| "float" \| "char" \| "bool"` | vocabulário fechado da #9; sem tipo novo |
| `TypeChecker` | `symbols: SymbolTable`, `_annotations`, `_errors` | estado por expressão; reutilizável entre chamadas |
| `Anotação` | `Expression → CliteType` | uma entrada por nó tipado com sucesso (FR-010) |
| `Diagnóstico` | `code`, `line`, `column`, `message` | `SemanticError` da #12; texto em português (FR-011) |

## Transições de estado

```text
check_expression(e):
  e válida   → devolve CliteType, grava anotação
  e inválida → devolve None, grava 1 diagnóstico, não anota
```

Regra de cascata: nó com filho `None` não gera novo diagnóstico (o filho já
explicou o problema). Erros independentes (irmãos) são todos acumulados (D-12).

## Tabela de regras (fonte: docs/01 §7; Tucker e Noonan A.5–A.6)

| Nó | Pré-condição | Tipo do nó | Violação |
| --- | --- | --- | --- |
| `IntLiteral` / `FloatLiteral` / `BoolLiteral` / `CharLiteral` | — | `int` / `float` / `bool` / `char` | — |
| `VarRef` | nome resolve para `VarDecl` | tipo da declaração | `E3001` (não declarada, #12) ou `E3009` (é array) |
| `ArrayRef` | nome resolve para `ArrayDecl` e índice é `int` | tipo do array | `E3009` (é escalar) ou `E3008` (índice) |
| `Binary` `+ - * /` | ambos numéricos e do mesmo tipo | esse tipo | `E3004` |
| `Binary` `%` | ambos `int` | `int` | `E3004` |
| `Binary` relacionais | mesmo tipo (inclusive `bool`/`char`) | `bool` | `E3004` |
| `Binary` `&&` `\|\|` | ambos `bool` | `bool` | `E3004` |
| `Unary` `!` | `bool` | `bool` | `E3006` |
| `Unary` `-` | `int` ou `float` | o operando | `E3006` |
| `Convert` `int` | operando `float`/`char` | `int` | `E3006` |
| `Convert` `float`/`char` | operando `int` | o alvo | `E3006` |
| `Convert` `bool` | — | — | `E3007` |

## Validação (checklist do modelo)

- [ ] Toda folha tipada; `VarRef`/`ArrayRef` consultam a tabela (FR-002).
- [ ] Todo operador da tabela tem caso de sucesso e de erro (SC-001).
- [ ] `None` só aparece para subexpressão com diagnóstico já registrado.
- [ ] Nenhuma anotação para nó inválido; `annotations` é cópia defensiva.
