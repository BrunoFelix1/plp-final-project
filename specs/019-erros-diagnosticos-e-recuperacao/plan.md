# Implementation Plan: Erros diagnósticos e recuperação

**Branch**: `feat/019-erros-diagnosticos-e-recuperacao` · **Date**: 2026-12-02 · **Spec**: [spec.md](spec.md)

## Summary

Unir as quatro classes de erro sob `CliteError` (em `errors.py`), centralizar a
impressão na CLI e dar ao parser recuperação por **modo pânico** limitada por
`max_errors` (padrão 1 = comportamento atual, D-12).

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+, sem dependência de runtime |
| Testes | pytest; `tests/unit/test_errors.py` (novo) |
| Qualidade | ruff, mypy `--strict`, `make magic` |
| Módulos afetados | `errors.py`, `lexer/lexer.py`, `symbols.py`, `interpreter/evaluator.py`, `parser/parser.py`, `cli.py` |
| Docs | `docs/03` §5–§6, `docs/05` (D-22), `docs/06` §2; `docs/01` sem mudança (gramática intacta) |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | erro como dado; panic mode explicado em comentário e na spec |
| II. Fidelidade | gramática não muda; D-22 registra a recuperação |
| III. Fatia pequena | só erros + recuperação; `parse/check/run` seguem em #33/#17 |
| IV. Teste primeiro | `test_errors.py` falha antes (RED) de cada fatia |
| V. Python padrão | `argparse`, sem libs |
| VI. Escopo | sem i18n, sem recuperação léxica |
| T0 | só linhas necessárias; classes movem, nomes públicos preservados |

Violações: nenhuma.

## Project Structure

```text
src/clite/errors.py             # CliteError + LexicalError/ParserError/SemanticError/RuntimeCliteError
src/clite/lexer/lexer.py        # importa LexicalError de errors (re-export mantém imports antigos)
src/clite/symbols.py            # idem SemanticError
src/clite/interpreter/evaluator.py  # idem RuntimeCliteError
src/clite/parser/parser.py      # ParserError vem de errors; max_errors + sincronização
src/clite/cli.py                # report_error, --max-errors, trata CliteError
tests/unit/test_errors.py       # formato, faixa por fase, recuperação, exit code
```

**Structure Decision**: `errors.py` já está previsto em `docs/03` §3 e importado por
todas as fases sem criar ciclo (`errors` não importa nenhuma fase).

## Phase 0: Research (ver [research.md](research.md))

| Pergunta | Decisão |
| --- | --- |
| Como o parser relata vários erros? | acumula em `parser.errors`; `parse_program` levanta o 1º ao fim |
| Onde sincronizar? | `;` (consumido), `}`/EOF, e início de comando |
| Como garantir progresso? | se nenhum token foi consumido desde o início da unidade, avança 1 |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| Contratos | [contracts/cli-and-errors.md](contracts/cli-and-errors.md) |
| Modelo | [data-model.md](data-model.md) |
| Erros | nenhum código novo; faixas E1–E4 preservadas |
| Testes | feliz por fase, `max_errors` 1/2/N, progresso (`else else else`), `--max-errors 0`, sem `Traceback` |

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| nenhuma | — | — |
