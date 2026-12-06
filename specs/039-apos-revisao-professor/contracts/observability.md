# Contrato de testes observáveis

| Fase | Oráculo obrigatório | Anti-padrão proibido |
| --- | --- | --- |
| Lexer | sequência `(tag, lexema, linha, coluna)` | apenas `len(tokens)` |
| Parser/AST | tipo do nó, campos, associação e posição | apenas “não lançou erro” |
| Semântica | tipos/anotações, símbolos e `(código, linha, coluna)` | apenas `errors == []` |
| Interpreter | valor, estado, array, saída e erro completo | apenas exit code 0 |
| Conformidade | stdout, stderr e exit code, com timeout | programa que só termina |

Testes negativos devem verificar código, linha, coluna e fragmento relevante da
mensagem. Testes positivos devem verificar o efeito produzido pelo código. A
cobertura é métrica auxiliar, não substitui asserts comportamentais.
