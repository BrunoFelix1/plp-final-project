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

Salve o programa abaixo em `meu_teste.clite` e observe o estado final com
`clite run --dump-state` (ticket 017).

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
uv run clite run meu_teste.clite --dump-state
```

Saída esperada: `c: char = A`, `f: float = 2.0` e `i: int = 3`, uma por linha.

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
