# QA final — ticket #36

Evidências reproduzíveis da entrega baseada em `origin/chore/035-release-v1-0-0-e-demo`.

## Gates

| Comando | Resultado |
|---|---|
| `make check` | **PASS** — ruff, mypy e 508 testes |
| `make magic` | **PASS** — nenhum número mágico |
| `uv run pytest -m conformance -q` | **PASS** — 13 casos |
| `git diff --check` | **PASS** |

## Exemplos

| Entrada | Comando | Resultado observado |
|---|---|---|
| `examples/nucleo/ola.clite` | `clite check` + `clite run` | PASS; `15` |
| `examples/oo/heranca_campos.clite` | `clite check` + `clite run` | PASS; `15`, `15` |
| `examples/oo/override.clite` | `clite check` + `clite run` | PASS; `1`, `1`, `4` |
| `examples/oo/polimorfismo.clite` | `clite check` + `clite run` | PASS; `1`, `2`, `0` |
| `examples/lexico/{basico,literais,operadores}.clite` | `clite tokens` | PASS |
| `examples/lexico/erro_*.clite` | `clite tokens` | PASS como erros; E1001/E1002 |

Comando do lote executável:

```bash
for arquivo in examples/nucleo/*.clite examples/oo/*.clite; do
  uv run clite check "$arquivo" || exit 1
  uv run clite run "$arquivo" >/dev/null || exit 1
done
```

## Tutorial, demo e casos difíceis

`docs/tutorial.md` foi reproduzido com programas temporários: aritmética →
`14`, array/controle → `S`, leitura de variável indefinida → `E4001`.
`docs/demo.md` foi reproduzido até a seção 4: versão `clite 1.0.0`, parse,
check, tokens e os três programas OO passaram.

Os casos de `docs/06` estão cobertos por `tests/unit/lexer/`,
`tests/unit/parser/`, `tests/unit/semantic/`, `tests/unit/interpreter/` e pelos
13 pares em `tests/conformance/`; códigos e posições são afirmados nos testes.
Casos intencionalmente futuros (L-01–L-04) continuam fora da v1.

## Auditoria `docs/01` × parser

| Grupo documentado | Parser/teste | Estado |
|---|---|---|
| programa, declarações, arrays, comandos | `parse_program`, `test_program.py` | PASS |
| precedência, curto-circuito e casts | `parse_*`, `test_expression.py` | PASS |
| classes, herança, membros, `new`, `this` | `parse_class`, `test_oo_parser.py` | PASS |
| métodos, `return`, chamadas e postfix | `parse_method`, `parse_postfix`, testes OO | PASS |
| léxico e literais | lexer + `test_scanner.py`/propriedades | PASS |

A duplicação da produção `Tipo` foi removida e a seção 9 foi esclarecida para
separar o núcleo v1 das construções OO já implementadas.

## Revisão humana pendente

- [ ] Conferir visualmente a apresentação/demo e suas saídas.
- [ ] Confirmar no board a transição de #36 para **In Review**, mantendo
      `rudineybarbosa` como responsável.
- [ ] Revisar a matriz caso↔teste e a auditoria gramatical antes de aprovar o PR.
