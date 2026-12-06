# Data Model: Propriedades do lexer com Hypothesis

Objetivo: entidades do domínio de teste. Nenhum modelo de runtime muda.

| Entidade | Definição | Regras |
| --- | --- | --- |
| Perfil Hypothesis | Configuração global do Hypothesis no conftest | `max_examples = PROPERTY_EXAMPLES`; `deadline = None` |
| `PROPERTY_EXAMPLES` | Constante `int` no conftest | nome ≥ 3 chars; valor justificado em research.md R2 |
| Estratégia de lexemes | `SearchStrategy[str]` | só lexemes que o lexer aceita sozinhos: ident, reservada, int, float, char, operador |
| Estratégia de separadores | `SearchStrategy[str]` | subconjunto de `WHITESPACE` (`" "`, `"\t"`, `"\n"`), 1+ ocorrências |
| Propriedade espaço | `@given` lista de lexemes × separadores | tags iguais entre todas as variantes da mesma lista (US1) |
| Propriedade robustez | `@given` texto ASCII 32–126 | `tokenize` OK ou `LexicalError` com código iniciando em `E1` (US2) |
| Propriedade munch | `@given` composto × contexto seguro | token do lexeme composto inteiro presente; nunca par de 1 caractere (US3) |

Estado/transições: n/a — testes sem estado.

Referências: spec.md (US1–US3), `src/clite/lexer/` (tabelas), research.md.
