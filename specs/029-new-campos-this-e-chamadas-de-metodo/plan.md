# Plano
1. Adicionar `ObjectValue` mutável por identidade e inicialização de campos.
2. Estender `Evaluator` com tabela de classes, frames, `this`, retorno interno e membros.
3. Testar criação, herança, leitura/escrita, aliasing, chamadas e E4102/E4103.
4. Atualizar docs/01 e executar os gates.

**Decisões:** resolver método na classe concreta e procurar ancestrais, sem override/dynamic dispatch; avaliar receptor e argumentos antes do frame.
