# Implementation Plan: Checagem de tipos de comandos e programa (ticket 014)

**Branch**: `feat/014-checagem-de-tipos-de-comandos-e-programa` · **Spec**: [spec.md](./spec.md)

## Summary

Adicionar `ProgramChecker` em `src/clite/semantic/checker.py`: registra as
declarações, percorre os comandos e usa o `TypeChecker` da #13 para expressões,
acumulando `E3002`, `E3003` e `E3005` sem executar nada.

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ |
| Dependências novas | nenhuma |
| Base | `feat/013-checagem-de-tipos-de-expressoes` (PR #52) |
| Testes | pytest; `tests/unit/semantic/test_statement_types.py` |
| Docs afetados | `docs/06-casos-dificeis.md` (§3) |
| Arquivos | `src/clite/semantic/checker.py`, teste acima |

## Constitution Check

| Princípio | Cumprimento |
| --- | --- |
| I. Aprendizado | conceito A.3–A.4 explicado na spec e no docstring |
| II. Gramática | nenhuma produção nova; só regra de tipo |
| III. Fatia pequena | um ticket, dois arquivos de código/teste |
| IV. Teste primeiro | RED antes do `ProgramChecker` |
| V. Python padrão | sem dependência nova |
| VI. Escopo | execução e OO ficam fora |

Violações: nenhuma.

## Design

- `ERROR_CODE_ASSIGNMENT_TYPE = "E3003"` e `ERROR_CODE_CONDITION_TYPE = "E3005"`.
- `ASSIGNABLE_TYPES` (tipo destino → origens aceitas):
  `float ← {float,int}`, `int ← {int,char}`, `bool ← {bool}`, `char ← {char}`.
- `ProgramChecker`:
  - `check_program(program)` registra declarações e percorre comandos;
  - `errors` devolve cópia; `annotations` delega ao `TypeChecker`;
  - `_expression_type` drena os novos diagnósticos do checker de expressões.
- `_check_command` com `match` exaustivo: `Skip`, `Block`, `Assign`, `If`, `While`.
- `Assign`: tipo do alvo e da origem; se ambos existirem e não forem
  atribuíveis, `E3003` na posição do comando.
- `If`/`While`: teste precisa ser `bool`; senão `E3005` na posição do teste.

## Tests

| Teste | Cenário |
| --- | --- |
| `test_atribuicao_float_aceita_int` | A.4.2(c) válido |
| `test_atribuicao_int_rejeita_float` | `E3003` |
| `test_atribuicao_int_aceita_char` | A.4.2(d) válido |
| `test_atribuicao_char_rejeita_int` | `E3003` |
| `test_if_rejeita_condicao_int` | `E3005` |
| `test_while_rejeita_condicao_float` | `E3005` |
| `test_bloco_agrega_erros` | `E3005` + `E3003` |
| `test_programa_valido` | sem erros |
| `test_duplicidade_declaracao` | `E3002` |
| `test_atribuicao_nao_declarada` | `E3001` |

## Documentation

Corrigir `docs/06` §3: `float` recebe `int` é **válido**; trocar o exemplo de
`E3003` para `float x; x = true;`.

## Complexity Tracking

| Violação | Por que | Alternativa |
| --- | --- | --- |
| nenhuma | — | — |
