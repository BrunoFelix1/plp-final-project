# Spec — feat: 030

## Objetivo
Completar a fase semântica OO sem avaliar nem alterar a AST, usando `ClassTable`.

## Critérios verificáveis
| ID | Critério |
|---|---|
| C1 | Subtipagem, `new`, `this`, membros e chamadas produzem tipos estáticos. |
| C2 | Construtores, override, colisões, aridade, argumentos e retornos acumulam E3105–E3116/E4103. |
| C3 | Atribuição, parâmetros e retorno aceitam apenas igualdade/subtipagem OO. |
| C4 | Testes unitários e documentação §7 refletem exatamente o comportamento. |

## Fora de escopo
Despacho dinâmico, execução de objetos e erros E4101/E4102; `super(...)` explícito e overload.

## Riscos
Compatibilidade da API v1; nós `Return` em métodos; tipos de classe como strings.

## Referências
`docs/02-extensao-oo.md` §5; `docs/01-linguagem-clite.md` §7; Apêndice A.5.3.
