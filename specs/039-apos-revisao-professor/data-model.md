# Data model: contratos da revisão

| Entidade | Dados | Regras |
| --- | --- | --- |
| `ClassDeclaration` | nome, superclasse?, membros, construtor? | nome único; herança acíclica |
| `ConstructorDeclaration` | nome, parâmetros, declarações, comandos, posição | nome = classe; no máximo um; sem retorno |
| `NewExpression` | nome da classe, argumentos, posição | classe existente; aridade e tipos compatíveis |
| `ConstructorInfo` | assinatura, corpo, classe proprietária | não é método; não participa de override |
| `ObjectValue` | classe dinâmica, campos próprios/herdados | referência; campos iniciam `undef` |
| `ObservableCase` | entrada, oráculo, posição/código esperado | observa token, AST, estado, saída ou diagnóstico |

## Relações e validações

- `ClassDeclaration` possui zero ou um `ConstructorDeclaration`.
- Ausência de construtor fornece o construtor implícito sem parâmetros.
- Uma classe usada como superclasse precisa possuir construtor implícito ou sem
  parâmetros para a chamada implícita de `super()`.
- `NewExpression` executa a cadeia de inicialização de cima para baixo e depois
  o construtor da classe criada.
- Erros de declaração usam a posição do identificador; erros de argumento usam
  `new` ou o primeiro argumento.
