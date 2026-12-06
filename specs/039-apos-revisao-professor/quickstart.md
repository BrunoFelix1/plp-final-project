# Quickstart de validação

## Pré-requisitos

```bash
uv sync
```

## Matriz de rastreabilidade

| Requisito | Documento | Evidência planejada |
| --- | --- | --- |
| FR-001/FR-002 | `docs/02`, `docs/05` | contrato de gramática e revisão OO |
| FR-003 | `docs/01` §4 | casos e propriedades do lexer |
| FR-004/FR-005 | `docs/06` e `contracts/observability.md` | testes com oráculo observável |
| SC-001 | `docs/01`, `docs/02`, `docs/05`, `docs/06` | auditoria documental |
| SC-002 | `tests/unit/`, `tests/errors/`, `tests/conformance/` | tokens, AST, estado e diagnósticos |
| SC-003 | `Makefile` e CI | `make check` |

Os casos de construtor só podem ser executados quando os tickets OO #27–#32
implementarem parser, AST, tipos e evaluator; até lá, `docs/02` é o contrato-alvo.

## Validação da base e do lexer

```bash
uv run pytest tests/unit/lexer -q
uv run pytest tests/unit/parser -q
uv run pytest tests/unit/semantic -q
uv run pytest tests/unit/interpreter -q
```

Os testes devem comparar tokens/posições, AST, anotações, estado, valores e
diagnósticos. Uma execução sem exceção não é resultado suficiente.

## Validação de erros e conformidade

```bash
uv run pytest tests/errors -q
uv run pytest tests/conformance -m conformance -q
```

O harness de conformidade deve comparar stdout, stderr e exit code e aplicar
timeout. Casos OO de construtor entram quando #27–#32 implementarem o contrato
de [`grammar.md`](contracts/grammar.md).

## Gate final

```bash
make check
```

Resultado esperado: lint, tipos e todos os testes verdes; cada caso da matriz
de [`observability.md`](contracts/observability.md) tem um oráculo verificável.
