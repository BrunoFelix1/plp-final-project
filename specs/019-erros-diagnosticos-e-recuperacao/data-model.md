# Data model (ticket 019)

| Entidade | Campos | Regra |
| --- | --- | --- |
| `CliteError(Exception)` | `code: str`, `line: int`, `column: int`, `message: str` | `str(e)` = `erro E<NNNN> (linha L, coluna C): texto` |
| `LexicalError` | código padrão `E1001` | faixa `E1xxx` |
| `ParserError` | código padrão `E2001` | faixa `E2xxx` |
| `SemanticError` | código obrigatório | faixa `E3xxx` |
| `RuntimeCliteError` | código obrigatório | faixa `E4xxx` |
| `Parser` | `max_errors: int = 1`, `errors: list[ParserError]` | `errors` nunca excede `max_errors`; sem duplicata de posição |

Hierarquia: `CliteError` → quatro subclasses (sem herança entre elas). Assinatura
uniforme `(line, column, message[, code])`; `ParserError` passa a receber posição, não `Token`.
