# Quickstart: Conversões explícitas int/float/char

**Spec**: [spec.md](spec.md) · **Data**: 2026-12-01

## Pré-requisitos

- `uv sync` (ambiente com dependências de desenvolvimento)
- Branch: `feat/021-conversoes-explicitas-int-float-char`

## Comandos de verificação

| O que | Comando | Esperado |
| --- | --- | --- |
| Fatia (comando da issue #21) | `uv run pytest tests/unit/interpreter/test_casts.py -q` | verde; cobre os 4 itens do "Pronto quando" |
| Semântica sem regressão | `uv run pytest tests/unit/semantic/test_expression_types.py -q` | verde (`E3006`/`E3007`) |
| Suíte completa | `uv run pytest` | verde |
| Qualidade | `uv run ruff check .` · `uv run mypy src` · `uv run pytest tests/quality/test_magic_numbers.py` | verde |

## Programa de conferência manual

Arquivo `.clite` temporário. `print` (D-04) ainda não é executável e `clite run`
(ticket 004) ainda é `E9000`: observe o **estado final** via snapshot.

```text
int main() {
    int i;
    float f;
    char c;
    i = int(3.9);
    f = float(2);
    c = char(65);
}
```

Rodar e ver o estado final:

```bash
uv run python -c "from pathlib import Path; from clite.parser.parser import Parser; from clite.semantic.checker import check_program; from clite.interpreter.evaluator import Evaluator; p = Parser(Path('meu_teste.clite').read_text(encoding='utf-8')).parse_program(); check_program(p); print(Evaluator().run(p).snapshot())"
```

Esperado no snapshot: `i` = `IntValue(3)`, `f` = `FloatValue(2.0)`, `c` = `CharValue('A')`.

## Casos de erro (via testes)

| Cenário | Esperado |
| --- | --- |
| `char(300)` e `char(-1)` | `E4004` na linha/coluna da conversão |
| `char(0)` e `char(127)` | válidos (bordas da faixa) |
| `char(128)` | `E4004` (primeiro fora da faixa) |
| `int(true)` / `bool(1)` | `E3006` / `E3007` na fase semântica |

## Referências

- Matriz e constantes: [data-model.md](data-model.md)
- Decisões: [research.md](research.md) (R1–R3)
