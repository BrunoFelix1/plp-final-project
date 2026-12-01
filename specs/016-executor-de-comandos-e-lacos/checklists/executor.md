# Checklist: Executor de comandos e laços (016)

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: [tasks.md](../tasks.md)

<!--
  Checklist de QUALIDADE DOS REQUISITOS ("testes unitários do inglês").
  [X] = critério verificado nos artefatos; NÃO significa implementação pronta.
  Público: revisor do PR · Profundidade: padrão.
-->

## Completude

- [X] CHK001 Cada comando da AST (`Skip`, `Block`, `Assign`, `If`, `While`) tem efeito definido no estado? [Completeness, Contract §Comando]
- [X] CHK002 O ponto de partida (`State.initial`) e o resultado de `run` (estado final) estão especificados? [Completeness, Spec §FR-001, Contract]
- [X] CHK003 `if` sem `else` com condição falsa tem comportamento definido? [Completeness, Spec §US2.2]
- [X] CHK004 Os pares de alargamento aceitos pelo checker (`float ← int`, `int ← char`) têm conversão definida? [Completeness, Data-model §Alargamento]
- [X] CHK005 Atribuição a array (fora de escopo) tem destino explícito? [Completeness, Research R5, Contract]

## Clareza

- [X] CHK006 "Executa até a condição ficar falsa" tem exemplo quantificado (soma 1..10 = 55, `i` = 11)? [Clarity, Spec §US2.3]
- [X] CHK007 A ordem "avalia a fonte, depois grava" está explícita, com o efeito em caso de erro? [Clarity, Spec §US3.3, Contract §Garantias]
- [X] CHK008 A equivalência entre o `while` iterativo e a regra recursiva do livro está justificada? [Clarity, Research R1]
- [X] CHK009 Está claro de onde vem o tipo declarado usado no alargamento? [Clarity, Research R3, Data-model §Invariante]

## Consistência

- [X] CHK010 O alargamento coincide com `ASSIGNABLE_TYPES` do checker e com a D-19? [Consistency, Data-model]
- [X] CHK011 "Para no primeiro erro" coincide com D-12 e com o avaliador do 015? [Consistency, Spec §FR-007]
- [X] CHK012 O nome `Evaluator.run(program) -> State` coincide com `docs/03` §2? [Consistency, Plan §Structure]
- [X] CHK013 O estado único e alterado no lugar coincide com D-06 e com a API do 015 (`set`)? [Consistency, Research R4]
- [X] CHK014 O desvio "`values.py` fora de Arquivos que toca" está registrado e justificado? [Consistency, Plan §Constitution Check]

## Cobertura de cenários e bordas

- [X] CHK015 Os 4 itens de "Pronto quando" do ticket #16 têm cenário, inclusive "não repete a checagem"? [Coverage, Spec §US1.1, §US2.1–3, §US1.4, §US1.5]
- [X] CHK016 Os 5 itens da verificação técnica (atribuição, if/else, while, bloco, skip) têm cenário? [Coverage, Spec §SC-002]
- [X] CHK017 Laço com condição falsa na entrada e laço longo (pilha) estão cobertos? [Edge Case, Spec §US2.4, §Edge Cases, Plan §Riscos]
- [X] CHK018 `while (true) ;` tem destino declarado (timeout do harness, `docs/06` §5)? [Edge Case, Spec §Edge Cases]

## Dependências e premissas

- [X] CHK019 A premissa "programa já checado pelo #14" está explícita e o #14/#15 estão na `main`? [Assumption, Spec §Assumptions]
- [X] CHK020 A API de saída (`run` → `State`, `snapshot`, `type_of`) foi combinada com o responsável pelo 017 (`--dump-state`)? [Dependency, Plan §Constitution Check] — confirmado pelo usuário

## Notas

- 20/20 verificados. Ajustes simples aplicados antes de marcar: cenários US1.5 (sem
  rechecagem) e US3.3 (fonte com erro não altera o alvo) e duas garantias no contrato.
- CHK020: confirmado pelo usuário (API combinada com o responsável pelo 017).
