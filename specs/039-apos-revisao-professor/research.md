# Research: Após revisão do professor

## Decisões

| Tema | Decisão | Racional |
| --- | --- | --- |
| Construtor | um por classe, nome igual à classe, parâmetros opcionais, `new C(args)` | atende a orientação sem overload/override |
| Herança | `super()` implícito sem argumentos; superclasse precisa aceitar zero argumentos | evita inferência e mantém `super(...)` fora da linguagem |
| Governança | criar D-22 para superseder D-10 e emendar o princípio VI | D-10 e a constituição hoje proíbem construtores |
| Testes | oráculo específico por fase e comparação de resultado | cobertura ou ausência de exceção não detectam implementação vazia |
| Escopo | documentar contrato agora; implementar OO em #27–#32 | parser, AST, símbolos e evaluator atuais ainda são v1 |

## Evidências

- `src/clite/lexer/` já possui maior casamento, lookahead e `KEYWORDS`.
- `src/clite/parser/`, `ast/`, `semantic/` e `interpreter/` não possuem classes,
  objetos, chamadas ou construtores.
- A suíte v1 observa tokens, AST, estado e erros, mas ainda não possui
  `tests/errors/` nem `tests/conformance/`.
- `make check` passa na base atual: Ruff, mypy e 399 testes.

## Alternativas descartadas

- Encaminhar automaticamente os argumentos de `new` para a superclasse: acopla
  assinaturas e torna a herança surpreendente.
- Inferir argumentos ou zerar campos: esconde erros e conflita com `undef`.
- Implementar toda a OO neste ticket: viola as fatias pequenas e duplica #27–#32.

## Referências

Tucker e Noonan, cap. 2 e Apêndice A; *Compiladores*, cap. 2; `docs/01`,
`docs/02`, `docs/05`, `docs/06` e `.specify/memory/constitution.md`.
