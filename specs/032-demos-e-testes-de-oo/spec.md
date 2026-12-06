# Spec: demos e testes de OO

## Objetivo

Provar por execução que a extensão CLite-OO implementa override, despacho
dinâmico e acesso a campos herdados, sem ampliar a gramática implementada.

## Critérios verificáveis

- `examples/oo/override.clite` mostra override e upcast do mesmo objeto.
- `examples/oo/polimorfismo.clite` mostra chamadas com implementações dinâmicas
  diferentes em variáveis de tipo estático comum.
- `examples/oo/heranca_campos.clite` lê e escreve campo declarado no ancestral.
- Cada programa tem `.out` correspondente e é descoberto pelo harness existente.
- A suíte v1 permanece coberta e todos os programas rodam pela CLI.

## Fora de escopo

Novos nós, tokens, construções de linguagem ou alterações no interpretador.
