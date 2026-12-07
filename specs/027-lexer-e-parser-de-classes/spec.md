# Spec — lexer e parser de classes

## Objetivo
Aceitar a gramática OO do `docs/02` no lexer/parser, produzindo AST imutável,
sem decisões semânticas nem execução.

## Verificação
- classes, `extends`, campos, métodos, construtores e parâmetros;
- `new C(args)`, `this`, acesso, chamadas, `return` e `print`;
- erros sintáticos E2001 com linha/coluna;
- regressão da suíte v1 e CLI/printer do ticket 033.
