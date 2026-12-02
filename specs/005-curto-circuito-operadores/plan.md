# Implementation Plan: Curto-circuito e operadores não associativos

**Branch**: `feat/022-curto-circuito-e-operadores-nao-associativos` · **Date**: 2026-12-01
**Spec**: [spec.md](./spec.md) · **Ticket**: #22

<!-- REGRA DO PROJETO: meta de 70 linhas; sem repetir a spec. -->

## Summary

Nenhum código de produção é esperado: o #15 já implementou `_logical` no
avaliador e o #10 já rejeita encadeados. O plano adiciona dois casos de teste que
faltam e usa a suíte existente como prova. Se um caso falhar, a correção mínima
entra neste ticket.

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ |
| Dependências de runtime | nenhuma |
| Testes | pytest |
| Qualidade | `ruff`, `mypy --strict`, `tools.magic_numbers` |
| Arquivos afetados | `tests/unit/parser/test_expression.py`, `tests/unit/interpreter/test_expression_eval.py` |
| Produção | nenhuma mudança prevista |
| Documento da gramática | `docs/01` §5 e §8 (sem mudança) |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | A tabela-verdade do curto-circuito fica explícita nos testes |
| II. Fidelidade à gramática | Nenhuma regra nova; `docs/01` §5/§8 já descrevem |
| III. Fatia pequena | Dois casos em dois arquivos de teste |
| IV. Teste primeiro | O entregável é o teste; falha antes de qualquer correção |
| V. Python padrão | Nenhuma dependência nova |
| VI. Escopo | Não reescreve avaliador nem parser |

Violações: nenhuma.

## Project Structure

```text
tests/unit/parser/test_expression.py           # +1 caso no parametrize existente
tests/unit/interpreter/test_expression_eval.py # +1 caso e 1 constante de coluna
```

**Structure Decision**: ampliar os arquivos que já cobrem o assunto. Criar
`test_non_assoc.py` e `test_short_circuit.py` duplicaria testes e contrariaria a
spec; os nomes do ticket ficam registrados no comentário da issue.

## Phase 0: Research

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| `a <= b >= c` já falha? | Sim: `parse_relational` levanta `E2001` após o primeiro relacional | `parser.py` |
| Onde entra o caso? | No `parametrize` de `test_comparacoes_encadeadas_geram_erro` | `test_expression.py` |
| `false \|\| (1 / 0 == 0)` já falha? | Sim: `_logical` avalia o direito quando o esquerdo não decide | PR #58 |
| Coluna do `/` nesse caso? | 13 (constante nomeada, regra de números mágicos) | contagem 1-based |
| Efeito colateral existe em expressão? | Não: `=` é comando; a prova é a ausência de `E4001`/`E4002` | `docs/01` §6/§9; comentário #22 |
| Precisa mudar `docs/01`? | Não | §5 e §8 já cobrem |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| Contratos | não se aplica: nenhuma interface nova |
| Dados | tabela-verdade em [`data-model.md`](./data-model.md) |
| Testes | dois casos novos, detalhados abaixo |
| Quickstart | [`quickstart.md`](./quickstart.md) |

### Casos novos

| Caso | Arquivo | Esperado |
| --- | --- | --- |
| `a <= b >= c` | parser | `ParserError` com `code == "E2001"` |
| `false \|\| (1 / 0 == 0)` | avaliador | `RuntimeCliteError` `E4002` na coluna 13 |

### Ordem do TDD

1. Adicionar `a <= b >= c` ao parametrize e rodar: deve passar sem código novo.
2. Adicionar `false || (1 / 0 == 0)` com a constante de coluna e rodar: deve
   passar sem código novo.
3. Se algum falhar, corrigir o mínimo no módulo correspondente e repetir.

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| Nenhuma | — | — |
