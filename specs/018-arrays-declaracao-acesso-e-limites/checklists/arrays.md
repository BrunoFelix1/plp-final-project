# Checklist: Requisitos de arrays (ticket 018)

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: a criar
**Escopo**: qualidade dos requisitos (não da implementação) · **Profundidade**: padrão · **Leitor**: revisor do PR

## Requisitos

- [ ] CHK001 Os quatro itens de “Pronto quando” do ticket #18 estão mapeados em FRs verificáveis? [Completeness, Spec §FR-001–FR-007]
- [ ] CHK002 Cada FR tem ao menos um cenário de aceite correspondente? [Traceability, Spec §User Scenarios]
- [ ] CHK003 A separação entre erro de tipo (`E3008`) e erro de execução (`E4003`) está explícita? [Clarity, Spec §Conceito]
- [ ] CHK004 Os critérios de sucesso são verificáveis por comandos observáveis? [Measurability, Spec §SC-001–SC-003]
- [ ] CHK005 O fora de escopo exclui multidimensionais, arrays de objetos, `length` e inicialização por lista? [Completeness, Spec §Fora de escopo]
- [ ] CHK006 As dependências dos tickets #13, #14 e #16 estão documentadas? [Assumption, Spec §Assumptions]

## Linguagem e gramática

- [ ] CHK007 A forma da declaração e a exigência de tamanho literal positivo estão escritas sem ambiguidade? [Clarity, Spec §Conceito]
- [ ] CHK008 A rejeição de `int v[n];` e `int v[];` está atribuída à fase sintática? [Completeness, Spec §FR-006]
- [ ] CHK009 Está registrado que nenhuma produção da gramática muda neste ticket? [Consistency, Plan §Summary]
- [ ] CHK010 Declarações mistas (`int a, b[3];`) estão cobertas por cenário? [Coverage, Spec §US1.3]
- [ ] CHK011 A conformidade com `docs/01` §6/§8 e D-11 está documentada? [Consistency, Spec §Assumptions]
- [ ] CHK012 O comportamento de `int v[0];` está definido? [Edge Case, Spec §Edge Cases]
- [ ] CHK013 O comportamento de tamanho negativo (`int v[-1];`) está definido ou explicitamente delegado à gramática? [Gap, Edge Case]
- [ ] CHK014 Arrays dos quatro tipos primitivos estão cobertos por requisito? [Coverage, Spec §US1.4]
- [ ] CHK015 O acesso é restrito ao nome do array e a um único índice, conforme a gramática? [Consistency, Spec §FR-002–FR-003]

## Tipos e erros

- [ ] CHK016 `E3008` está limitado a índice não inteiro, aceitando expressões `int`? [Clarity, Spec §US2]
- [ ] CHK017 `E4003` cobre leitura e escrita fora da faixa? [Completeness, Spec §US3]
- [ ] CHK018 Índice igual ao tamanho e índice negativo estão ambos cobertos? [Coverage, Spec §US3.1–US3.2]
- [ ] CHK019 A ordem de avaliação (índice antes da fonte) está explícita? [Clarity, Spec §Edge Cases]
- [ ] CHK020 Ler posição `undef` (`E4001`) e gravar nela são distinguidos? [Completeness, Spec §Edge Cases]
- [ ] CHK021 O alargamento na escrita de array (`int → float`, `char → int`) está especificado? [Completeness, Spec §FR-003]
- [ ] CHK022 A posição (linha/coluna) dos erros `E4001` e `E4003` está definida? [Clarity, Spec §FR-007]
- [ ] CHK023 Um erro na fonte deixa o array inalterado e para no primeiro erro? [Consistency, Spec §US3.4]
- [ ] CHK024 A fronteira entre `E9000` (“não checada”) e `E4003` está definida? [Conflict, Plan §R7]

## Qualidade

- [ ] CHK025 O comando de teste do ticket aparece como critério de verificação? [Measurability, Spec §SC-001]
- [ ] CHK026 O impacto documental (D-21 em `docs/05`) está registrado? [Traceability, Plan §Technical Context]
- [ ] CHK027 A atualização dos testes legados que esperavam `E9000` está prevista? [Coverage, Plan §Riscos]
- [ ] CHK028 `make check` e `make magic` estão entre os critérios de sucesso? [Measurability, Spec §SC-003]

## Notas

- Itens `[ ]` pertencem ao revisor: marque apenas após conferir o requisito correspondente.
- CHK013 e CHK022 apontam lacunas reais da spec e devem ser resolvidas antes de `/speckit.implement`.
