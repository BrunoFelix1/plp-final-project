# Implementation Plan: Propriedades do lexer com Hypothesis

**Branch**: `chore/023-propriedades-do-lexer-com-hypothesis` · **Date**: 2026-12-05 · **Spec**: [spec.md](spec.md)

## Summary

Adicionar três testes de propriedade (Hypothesis) às invariantes do lexer —
espaçamento, robustez e maximal munch — sem alterar `src/`. Infra: perfil
Hypothesis no conftest e `.hypothesis/` no `.gitignore`.

## Technical Context

| Item | Valor |
| --- | --- |
| Python | 3.12+ |
| Dependências de runtime | nenhuma |
| Testes | pytest + hypothesis>=6.120 (já no grupo dev) |
| Qualidade | ruff; mypy --strict em `src/` (tests com override) |
| Módulos afetados | nenhum em `src/`; `tests/unit/lexer/`, `.gitignore` |
| Documento da gramática | inalterado (docs/01 §4.2 citado, não editado) |

## Constitution Check

| Princípio | Como este plano cumpre |
| --- | --- |
| I. Aprendizado | Conceito: property-based testing, encolhimento de contraexemplo e invariantes do reconhecimento de tokens (Compiladores §3.4/§3.6) |
| II. Fidelidade à gramática | Nenhuma mudança de gramática; lexer apenas consumido pela API pública |
| III. Fatia pequena | 1 ticket; 2 arquivos novos + 1 linha em `.gitignore`; paralelo com #19/#20/#21 |
| IV. Teste primeiro | O entregável É o teste; contraexemplo que falhar expõe bug → ticket `fix:` |
| V. Python padrão | hypothesis já declarada em dev; zero dependência de runtime |
| VI. Escopo | Parser fora (explícito no ticket); nenhum arquivo de `src/` |

Violações: nenhuma.

## Project Structure

```text
tests/unit/lexer/conftest.py        # perfil Hypothesis + constantes + estratégias
tests/unit/lexer/test_properties.py # 3 propriedades @given
.gitignore                          # + .hypothesis/
```

**Structure Decision**: a issue reserva exatamente `conftest.py` e
`test_properties.py`; estratégias ficam no conftest para reuso futuro por
testes de outras fases (parser fica fora de escopo hoje).

## Phase 0: Research

| Pergunta | Resposta | Fonte |
| --- | --- | --- |
| Como fixar `max_examples` e desligar deadline sem números mágicos? | Perfil Hypothesis registrado no conftest com constantes nomeadas; `deadline=None` para CI lento | docs Hypothesis (profiles); §5.6 |
| Como gerar lexemes válidos sem duplicar tabelas? | `st.sampled_from` sobre `OPERATORS`/`KEYWORDS` + geradores de literais | `operators.py`, `keywords.py` |
| Como gerar ASCII imprimível? | `st.text(st.characters(min_codepoint=32, max_codepoint=126))` | docs Hypothesis |
| `filterwarnings=["error"]` conflita? | Não em uso normal via plugin pytest | `pyproject.toml:48` |
| Como comparar tags? | Reusar `tokenize()` de `clite.lexer.lexer` (devolve sem EOF) | `lexer.py:143` |
| Importar do conftest funciona? | Sim, com import-mode prepend (único conftest do repo); verificar na implementação | pytest docs |

Detalhes e alternativas em [research.md](research.md).

## Phase 1: Design

| Artefato | Conteúdo |
| --- | --- |
| Contratos | nenhum — sem interface nova; ticket interno de teste (`contracts/` dispensado) |
| Erros | nenhum código novo; propriedades validam `E1001`/`E1002` existentes |
| Testes | 3 propriedades (spec US1–US3), nomeadas no padrão T2 |

## Complexity Tracking

| Violação | Por que é necessária | Alternativa descartada |
| --- | --- | --- |
| [nenhuma] | — | — |
