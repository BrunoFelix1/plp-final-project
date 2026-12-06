# Implementation Plan: Conversões explícitas int/float/char

**Branch**: `feat/021-conversoes-explicitas-int-float-char` · **Date**: 2026-12-01 · **Spec**: [spec.md](spec.md)

<!--
  REGRA DO PROJETO: meta de 70 linhas; se passar de 100, seja mais conciso. Sem repetir a spec.
  Tabelas primeiro e uma breve explicação do conceito.
  Toda decisão nova vira D-NN em docs/05-decisoes.md.
-->

## Summary

Fechar a faixa de `char(n)` com `E4004` na execução (ASCII `[0, 127]`, futura
D-23) e consolidar os testes de avaliação de conversões em
`tests/unit/interpreter/test_casts.py` (arquivo citado na verificação da #21).
Sem mudança em lexer, parser ou checker.

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ |
| Dependências de runtime | nenhuma |
| Testes | pytest |
| Qualidade | ruff, mypy --strict em `src/` |
| Módulos afetados | `src/clite/interpreter/evaluator.py`; testes de execução |
| Documento da gramática | `docs/01` (§7.6 e §8: faixa + `E4004`); sem gramática nova |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | Conceito exercitado: conversão explícita × coerção implícita; a faixa de `char` como decisão de linguagem |
| II. Fidelidade à gramática | Sem gramática nova; `docs/01` §7.6/§8, `docs/05` (D-23) e `docs/06` §4 no mesmo PR (FR-005) |
| III. Fatia pequena | Ticket #21 único: 1 arquivo em `src`, 1 teste novo + 1 migração, 3 docs |
| IV. Teste primeiro | RED: `char(300)`/`char(-1)` → `E4004` falha antes; GREEN: guarda de faixa no `_convert` (T2) |
| V. Python padrão | Sem dependência nova; `match/case` e constantes nomeadas já no padrão do arquivo |
| VI. Escopo | Fora: conversão implícita, `bool()`, faixa imprimível 32–126 |

Violações: nenhuma.

## Project Structure

```text
src/clite/interpreter/evaluator.py              # faixa + E4004 no _convert
tests/unit/interpreter/test_casts.py            # novo (comando da issue #21)
tests/unit/interpreter/test_expression_eval.py  # remove bloco migrado
docs/01-linguagem-clite.md · docs/05-decisoes.md (D-23) · docs/06-casos-dificeis.md
```

**Structure Decision**: a validade de **tipo** é semântica (E3006/D-18); a
validade de **faixa do valor** é de execução — como `E4002` e `E4003` — e por
isso vive no avaliador. O arquivo de testes segue o comando da issue e a
separação de fases (005 evitou duplicar; 018 criou arquivo por fase).

## Phase 0: Research

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| Faixa válida de `char(n)`? | ASCII completo `[0, 127]` | decisão registrada → D-23 |
| Por que não imprimível 32–126? | Proibiria produzir controles como `char(10)`; literais continuam sem escapes | D-23; `docs/01` §4.3 |
| Onde o erro é reportado? | `RuntimeCliteError` na posição do nó `Convert` | política D-12 (como E4002/E4003) |
| O que já existe? | Feliz + `E3006`/`E3007` testados na `main` `a499156` | spec §Assumptions |

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| Contratos | `_convert`: caso `("char", IntValue)` com guarda `[CHAR_ASCII_MIN, CHAR_ASCII_MAX]`; sem interface externa nova (sem `contracts/`) |
| Erros | **Novo**: `E4004` (execução). Existentes sem mudança: `E3006`, `E3007` |
| Testes | `char(300)`/`char(-1)`/`char(128)` → `E4004`; `char(0)`/`char(127)` válidos; felizes migrados + `char(65)` |

Detalhes: [research.md](research.md) · [data-model.md](data-model.md) · [quickstart.md](quickstart.md)

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| nenhuma | — | — |
