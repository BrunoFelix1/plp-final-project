# QA final — ticket #36

Evidências da consolidação 040–047, reproduzidas em 07/12/2026. A publicação
continua condicionada ao commit final validado na main e à revisão exigida pelo GitHub.

## Gates

| Comando | Resultado |
|---|---|
| `make check` (equivalentes Windows) | **PASS** — ruff, formatação, mypy e 600 testes |
| `make magic` | **PASS** — nenhum número mágico |
| `uv run pytest -m conformance -q` | **PASS** — 21 casos, todos com timeout por subprocesso |
| `uv run pytest --cov --cov-report=json:coverage.json` | **PASS** — 93,75% geral; mínimo exigido 85% |
| `uv run python -m tools.check_critical_coverage coverage.json` | **PASS** — linhas e ramos dos caminhos críticos integralmente cobertos |
| `uv build` e `uv run python tools/smoke_release.py` | **PASS** — wheel sem dependências; sete programas fora do checkout |
| Matriz CI Linux/Windows, Python 3.12/3.13 | Configurada; consultar os checks do PR 047 e do commit final |
| `git diff --check` | **PASS** |

## Exemplos

| Entrada | Comando | Resultado observado |
|---|---|---|
| `examples/nucleo/ola.clite` | `clite check` + `clite run` | PASS; `15` |
| `examples/oo/heranca_campos.clite` | `clite check` + `clite run` | PASS; `15`, `15` |
| `examples/oo/override.clite` | `clite check` + `clite run` | PASS; `1`, `1`, `4` |
| `examples/oo/polimorfismo.clite` | `clite check` + `clite run` | PASS; `1`, `2`, `0` |
| `examples/oo/construtores.clite` | `clite check` + `clite run` | PASS; `4` |
| `tests/conformance/recursao.clite` | `clite run` do pacote instalado | PASS; `120` |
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
21 casos em `tests/conformance/`; códigos e posições são afirmados nas regressões
em `tests/errors/` e nos testes OO. L-01–L-04 foram implementadas na consolidação.

O gate crítico verifica reconhecimento léxico, precedência, regras primitivas de
tipo, curto-circuito, índices, coerções, despacho e representação de objetos.
Sua lista executável está em `tools/check_critical_coverage.py`; funções ausentes,
linhas ou ramos descobertos fazem o gate falhar.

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
