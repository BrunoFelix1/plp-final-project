# Checklist: Curto-circuito e não associativos — qualidade dos requisitos

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: a gerar

<!--
  REGRA DO PROJETO: meta de 70 linhas; marque [X] apenas com evidência (AGENTS §5.5).
  Esta checklist testa os REQUISITOS (texto), não a implementação.
-->

## Requisitos e completude

- [X] CHK001 - Cada FR tem cenário de aceitação ou premissa que a verifica?
      [Completeness, Spec §FR-001–FR-009]
- [X] CHK002 - O conjunto de casos novos está enumerado sem ambiguidade?
      [Completeness, Spec §FR-007; plan §Casos novos]
- [X] CHK003 - A substituição do critério de efeito colateral está registrada?
      [Completeness, Spec §Edge Cases; issue #22]

## Clareza

- [X] CHK004 - "Direito não avaliado" está definido de forma observável
      (ausência de `E4001`/`E4002`)? [Clarity, Spec §FR-004]
- [X] CHK005 - A posição esperada do `E4002` no caso novo está especificada?
      [Clarity, plan §Casos novos; data-model §Matriz]
- [X] CHK006 - Onde os testes entram está claro, sem duplicar cobertura?
      [Clarity, Spec §Assumptions]

## Consistência

- [X] CHK007 - FR-001 a FR-003 batem com `docs/01` §8?
      [Consistency, docs/01 §8]
- [X] CHK008 - FR-005 bate com o comportamento atual do parser (`E2001`)?
      [Consistency, src/clite/parser/parser.py]
- [X] CHK009 - FR-008 (docs não mudam) não conflita com a exigência de explicar
      Ada? [Consistency, docs/01 §5]

## Cenários e bordas

- [X] CHK010 - Os dois lados do curto-circuito estão cobertos: não avaliar e
      avaliar o direito? [Coverage, Spec §US1.3–US1.4]
- [X] CHK011 - O caso `a <= b >= c` cobre a terceira combinação do ticket?
      [Coverage, Spec §US2.2]
- [X] CHK012 - Operandos não `bool` estão explicitamente fora do escopo?
      [Coverage, Spec §Edge Cases]
- [X] CHK013 - `undef` no direito **avaliado** tem comportamento definido?
      [Coverage, Spec §FR-003; docs/01 §8]

## Dependências e premissas

- [X] CHK014 - A dependência #15 está validada (PR #58 mergeado)?
      [Assumption, Spec §Assumptions; PR #58]
- [X] CHK015 - A premissa "nenhuma mudança de código" é falsificável?
      [Assumption, Spec §FR-009]

## Qualidade

- [X] CHK016 - SC-004 nomeia os comandos exigidos em todo PR?
      [Measurability, Spec §SC-004]
- [X] CHK017 - Fora de escopo (otimização) está declarado e respeitado?
      [Completeness, Spec §Assumptions]

## Notas

- 17 dos 17 itens verificados contra spec, plan, `docs/01`, o código da `main`
  e o comentário da issue #22.
- Nenhum item aberto: não há decisão humana pendente nesta fatia.
