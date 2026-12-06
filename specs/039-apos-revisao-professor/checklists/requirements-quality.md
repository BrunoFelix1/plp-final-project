# Checklist: Qualidade dos requisitos — após revisão do professor

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md)
**Tasks**: [tasks.md](../tasks.md)
**Created**: 2026-12-01 · **Audience**: revisão humana do PR

<!--
  Estes itens são testes unitários da escrita dos requisitos, não da implementação.
  O revisor é o dono das marcações: [x] significa requisito considerado claro,
  completo e consistente; itens novos devem permanecer [ ] até revisão humana.
-->

## Completude dos requisitos

- [X] CHK001 — Cada FR-001–FR-005 está ligado a um cenário de aceitação e a uma tarefa futura ou atual? [Completeness, Spec §Requirements]
- [X] CHK002 — A especificação distingue claramente o que este ticket documenta do que será implementado nos tickets OO #27–#32? [Scope, Spec §Assumptions]
- [X] CHK003 — O requisito de emendar a constituição e registrar D-24 está explicitamente incluído antes de qualquer mudança OO? [Dependency, Plan §Constitution Check]
- [X] CHK004 — A documentação exigida inclui gramática, AST, tipos, semântica, erros e exemplos sem deixar alguma camada implícita? [Completeness, Spec §FR-001–FR-002]

## Clareza do contrato de construtores

- [X] CHK005 — “Parâmetros opcionais” está definido de modo inequívoco como zero ou mais parâmetros, sem sugerir parâmetros opcionais individuais? [Ambiguity, Spec §FR-002]
- [ ] CHK006 — O significado de “superclasse inicializada implicitamente” está escrito na spec, incluindo a chamada sem argumentos adotada no plano? [Clarity, Conflict, Spec §FR-002; Plan §Phase 0]
- [ ] CHK007 — O caso “construtor ausente” declara se ele é válido por fornecer um construtor implícito sem parâmetros ou se é erro? [Edge Case, Spec §Edge Cases]
- [X] CHK008 — A regra para uma subclasse cuja superclasse só possui construtor com parâmetros está especificada sem depender de inferência? [Coverage, Data model §Relações]
- [X] CHK009 — A proibição de overload, override e `super(...)` está consistente entre spec, contrato de gramática, pesquisa e plano? [Consistency, Spec §FR-002; Contracts §12–15]
- [X] CHK010 — O requisito define se um corpo de construtor pode conter `return;` ou qualquer `return` e qual diagnóstico corresponde? [Gap, Spec §Edge Cases; Contracts §17–26]
- [X] CHK011 — Os códigos E3111–E3116 representam situações distintas, sem E3113 acumular falhas semanticamente diferentes ou E3116 permanecer condicional? [Clarity, Contracts §17–26]
- [X] CHK012 — As posições esperadas dos diagnósticos de declaração, `new` e argumento estão definidas de forma consistente? [Measurability, Data model §20–21]

## Consistência da gramática e do escopo

- [X] CHK013 — A relação entre a gramática delta da v2 e as produções da v1 está explícita para `Tipo`, `Declarações`, `Comandos` e `Expressão`? [Consistency, Spec §FR-001; Contracts §3–10]
- [ ] CHK014 — A especificação define como o parser distingue declaração de construtor, chamada de método e `new`, sem depender apenas de uma implementação futura? [Clarity, Contracts §3–15]
- [ ] CHK015 — O contrato esclarece se a ausência de construtor altera a AST ou é representada somente na tabela de símbolos? [Gap, Data model §5–8]
- [X] CHK016 — O escopo deixa explícito que `docs/01` só recebe sintaxe implementada, enquanto `docs/02` pode descrever o desenho OO? [Consistency, Plan §Constitution Check]
- [X] CHK017 — A exclusão de funções de topo, `null`, overload e `super(...)` aparece de forma consistente na spec, no plano e nos contratos? [Consistency, Spec §Assumptions]

## Qualidade dos critérios de aceitação e dos oráculos

- [X] CHK018 — Cada cenário positivo define qual efeito observável prova a exigência: token, AST, anotação, estado, saída ou diagnóstico? [Measurability, Spec §User Story 2]
- [ ] CHK019 — Cada cenário negativo identifica a categoria do erro e exige código, linha, coluna e mensagem relevante sem deixar “relevante” indefinido? [Clarity, Spec §Acceptance Scenarios]
- [X] CHK020 — A regra que proíbe testes baseados apenas em sucesso ou ausência de exceção está formulada como critério obrigatório e objetivo? [Measurability, Spec §FR-004; Contract observability]
- [X] CHK021 — A especificação distingue cobertura de código de evidência comportamental e impede que cobertura seja o único critério de qualidade? [Consistency, Plan §Post-Design]
- [X] CHK022 — O requisito de conformidade define se stdout, stderr, exit code e timeout são necessários para todos os programas ou somente para casos aplicáveis? [Clarity, Quickstart]

## Cobertura de cenários e dependências

- [X] CHK023 — Os cenários primário, alternativo e de erro cobrem construtor implícito, construtor com parâmetros, duplicidade, nome inválido, aridade e tipo incompatível? [Coverage, Spec §Edge Cases]
- [X] CHK024 — O comportamento de inicialização de campos `undef` e a ordem da cadeia de superclasses estão documentados como cenários independentes? [Coverage, Data model §12–19]
- [X] CHK025 — A ausência atual de `tests/errors/` e `tests/conformance/` está registrada como dependência ou lacuna, sem ser apresentada como funcionalidade já disponível? [Dependency, Research §13–20]
- [X] CHK026 — A dependência dos tickets #27–#32 está ligada a critérios que impedem exigir execução OO antes de parser, AST, tipos e evaluator existirem? [Dependency, Plan §Summary]
- [X] CHK027 — A atualização do roadmap e da governança para o ticket 039 está explicitamente requerida, evitando que a feature fique fora da ordem oficial? [Completeness, Research §22–27]

## Ambiguidades e conflitos

- [ ] CHK028 — O conflito entre D-10, o princípio VI e o contrato de construtores está apresentado como decisão pendente de governança, não como decisão já aplicada? [Conflict, Plan §Constitution Check]
- [ ] CHK029 — A spec, o plano e os contratos usam a mesma definição para “construtor implícito”, “construtor ausente” e “inicialização implícita”? [Consistency, Spec §Assumptions; Data model §14–19]
- [ ] CHK030 — O documento identifica se a integração CLI de `parse`, `check` e `run` é dependência, parte desta feature ou explicitamente fora de escopo? [Ambiguity, Research §13–20]
- [ ] CHK031 — As decisões que ainda exigem aprovação humana estão marcadas como tais e não aparecem como itens já concluídos? [Ownership, Spec §Status; Plan §Constitution Check]

## Notas do revisor

- Verificação realizada a pedido explícito do usuário em 2026-12-01.
- 22 itens foram marcados como atendidos após conferência documental e execução de
  `make check` (`420 passed`).
- Permanecem abertos: CHK006, CHK007, CHK014, CHK015, CHK019, CHK028,
  CHK029, CHK030 e CHK031. Eles exigem esclarecimento documental ou decisão
  humana; não foram marcados por inferência.
- A checklist `requirements.md` é o checklist interno da especificação; este
  arquivo é o artefato separado de qualidade dos requisitos.
