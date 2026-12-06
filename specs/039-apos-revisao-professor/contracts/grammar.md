# Contrato de gramática OO: construtores

```ebnf
Membro                 → DeclaraçãoCampo | DeclaraçãoMetodo | DeclaraçãoConstrutor
DeclaraçãoConstrutor   → Id ( Parâmetros ) { Declarações Comandos }
Parâmetros             → [ Parâmetro { , Parâmetro } ]
Parâmetro              → Tipo Id
Argumentos             → [ Expressão { , Expressão } ]
Primário               → …v1… | new Id ( Argumentos )
```

`DeclaraçãoConstrutor` só é válida quando `Id` coincide com a classe envolvente.
Não há tipo de retorno, overload, override ou `super(...)` explícito. Uma classe
sem declaração possui construtor implícito sem parâmetros. `new C(args)` verifica
`C`, a aridade e a atribuibilidade dos argumentos.

## Diagnósticos reservados

| Código | Situação |
| --- | --- |
| E3111 | nome diferente da classe |
| E3112 | construtor duplicado |
| E3113 | aridade ou tipo de argumento incompatível |
| E3114 | tipo/retorno ilegal |
| E3115 | construtor chamado fora de `new` |
| E3116 | superclasse sem construtor implícito ou sem parâmetros |

Os códigos só entram na gramática implementada quando os tickets OO adicionarem
parser, AST, checker e evaluator correspondentes.
