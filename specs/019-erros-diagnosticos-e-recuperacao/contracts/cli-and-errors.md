# Contratos (ticket 019)

## API

```python
class CliteError(Exception):
    code: str
    line: int
    column: int
    message: str


class Parser:
    def __init__(self, source: str, max_errors: int = 1) -> None: ...

    errors: list[ParserError]

    def parse_program(self) -> Program: ...  # levanta errors[0] se houve erro
```

## CLI

| Comando | Saída | Exit |
| --- | --- | --- |
| `clite tokens f.clite` com erro léxico | 1 linha `erro E1xxx (...)` em stderr | `1` |
| `clite parse\|check\|run f.clite [--max-errors N]` com erro sintático | até `N` linhas `erro E2xxx (...)` em stderr; stdout vazio | `1` |
| mesmos comandos, programa sintaticamente válido | `E9000 não implementado` (até #33/#17) | `2` |
| `--max-errors 0` ou não inteiro | mensagem de uso do `argparse` | `2` |
| qualquer `CliteError` que escape de uma fase | formato único em stderr, sem `Traceback` | `1` |
