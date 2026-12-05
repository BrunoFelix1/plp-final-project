# Checklist: Conversões explícitas int/float/char — qualidade dos requisitos

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: [tasks.md](../tasks.md)

<!--
  REGRA DO PROJETO: meta de 70 linhas; marque [x] apenas com evidência (AGENTS §5.5).
  Esta checklist testa os REQUISITOS (texto), não a implementação.
-->

## Requisitos e completude

- [X] CHK001 - Cada item do "Pronto quando" da #21 tem FR que o cobre?
      [Completeness, Spec §FR-001–FR-004]
- [X] CHK002 - As bordas da faixa (`0`, `127`, `128`, `-1`, `300`) aparecem em
      requisitos ou cenários de aceitação? [Completeness, Spec §US1]
- [X] CHK003 - A migração para `test_casts.py` exige que os casos felizes
      continuem cobertos, não apenas movidos? [Completeness, Spec §FR-003]
- [X] CHK016 - Cada FR tem cenário de aceitação ou premissa que o verifica?
      [Completeness, Spec §FR-001–FR-005]

## Clareza

- [X] CHK004 - "Fora da faixa" define inclusão/exclusão das bordas
      (`[0, 127]` fechado)? [Clarity, Spec §FR-001–FR-002]
- [X] CHK005 - A posição do `E4004` está especificada (linha/coluna do nó da
      conversão)? [Clarity, Spec §FR-001]
- [X] CHK006 - O comportamento de `char(10)` (controle) fica definido pela
      faixa, sem termo vago? [Clarity, Spec §Edge Cases]

## Consistência

- [X] CHK007 - FR-004 ("sem mudança de código do checker") é consistente com
      FR-001 (código novo no avaliador)? [Consistency, Spec §FR-001/FR-004]
- [X] CHK008 - A faixa `[0, 127]` permite controles por conversão, mantendo
      literais imprimíveis e sem escapes? [Consistency, D-23; docs/01 §4.3]
- [X] CHK009 - A separação tipo=semântica/faixa=execução do data-model bate
      com D-12 e com `E4002`/`E4003`? [Consistency, data-model §Erros]

## Cenários e bordas

- [X] CHK010 - Cenários de exceção (`E4004`) e de regressão (feliz +
      semântica) estão ambos nos USs? [Coverage, Spec §US1–US3]
- [X] CHK011 - O comportamento fora de escopo (`bool()`, conversão implícita)
      tem destino definido (`E3007`/rejeição)? [Coverage, Spec §Edge Cases]
- [X] CHK012 - Condições que o checker aceita mas a execução rejeita (`char`
      com valor fora da faixa) têm cenário próprio? [Coverage, Exception Flow]

## Dependências e premissas

- [X] CHK013 - A premissa "#13/#15 entregam o caminho feliz" está registrada
      de forma falsificável (o que a desmentiria)? [Assumption, Spec §Assumptions]
- [X] CHK014 - A decisão da faixa (D-23) tem registro obrigatório em
      `docs/01`, `docs/05` e `docs/06` no mesmo PR? [Traceability, Spec §FR-005]

## Qualidade

- [X] CHK015 - SC-004 nomeia os comandos exigidos em todo PR (pytest, ruff,
      mypy, magic numbers)? [Measurability, Spec §SC-004]

## Notas

- 16 itens gerados por `/speckit.checklist` (2026-12-01); ficam para o revisor
  marcar com evidência (`/speckit.implement` lê o estado, não altera marcadores).
- Traçabilidade: 16/16 itens com referência (≥80% exigido).
- Verificação item a item concluída em 2026-12-01 contra a implementação
  (TDD em `tests/unit/interpreter/test_casts.py`, docs D-23 e gate T011).
- Revisão de 2026-12-05: CHK008 conferido com o lexer; `char(10)` produz nova
  linha, mas literais com escapes geram `E1001`. D-22 da recuperação preservada.
