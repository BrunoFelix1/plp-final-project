# Convergência: Avaliador de expressões e estado

**Resultado**: convergido · 2026-12-01 · ticket `feat: 015` (#15) · 2ª rodada

## Verificação

| Item | Evidência | Resultado |
| --- | --- | --- |
| FR-001 | `IntValue`, `FloatValue`, `BoolValue`, `CharValue`, `Undef` (`values.py`) | atendido |
| FR-002 / FR-003 | `State.initial`, `get`, `set`, `snapshot`; testes do estado | atendido |
| FR-004 / US1 | literais, `VarRef`, `+ - * / %`, relacionais, `-`, conversões; tabelas de casos | atendido |
| FR-005 | `-7 / 2 = -3`, `7 / -2 = -3`, `-7 % 2 = -1`, `7 % -2 = 1` | atendido |
| FR-006 / US2 | `false && (1 / 0 == 0)`, `true \|\| …`, `false && x > 0` com `x` undef | atendido |
| FR-007 / US3 / SC-002 | E4001 na posição do `x`; E4002 no operador (`int`, `%`, `float`, dentro de `&&`) | atendido |
| SC-001 | 4 itens de "Pronto quando" do #15 cobertos | atendido |
| SC-003 | `ruff check`, `mypy src`, `pytest` (345), `make magic` | verde |
| Plano | arquivos previstos; D-20 em `docs/05`; linha em `docs/06` §4 | atendido |
| Constituição T0 | só inserções (`docs/05` +16, `docs/06` +1, `values.py` +76); `git diff --check` limpo | atendida |
| Constituição T1 | maior método: 17 linhas (`evaluate`); tabelas operador → função | atendida |
| Constituição T2 | RED antes de cada GREEN; cobertura 97% (faltam só `assert_never`) | atendida |

## 1ª rodada

Gerou a T016 (`E9000` de expressão não checada sem contrato nem teste). Resolvida:
linha no contrato e `test_unchecked_expression_raises_e9000_when_checker_skipped`.

## Observações (fora do escopo)

- D-19 já existia (014, #53); a decisão deste ticket virou **D-20**.
- `ruff format --check .` falha em `.specify/memory/constitution.md` e em
  `specs/005-.../quickstart.md`, anteriores a este ticket; `src` e `tests` estão formatados.
- `Any` em `RELATIONAL_OPERATORS`: justificar no PR (relacionais comparam int, float,
  bool ou str; o checker garante tipos iguais).

## Comandos finais

```text
uv run ruff check .
uv run mypy src
uv run pytest -q
uv run python -m tools.magic_numbers src tests tools scripts
git diff --check
```

Todos terminaram com código 0. Nenhuma task de convergência adicionada nesta rodada.
