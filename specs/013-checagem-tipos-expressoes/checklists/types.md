# Checklist: Checagem de tipos de expressões (013)

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: pendente

<!--
  Checklist de QUALIDADE DOS REQUISITOS ("testes unitários do inglês").
  [x] = o revisor aprovou o critério; NÃO significa implementação pronta.
  Marque apenas com evidência (seção citada, decisão D-NN, ticket).
-->

## Completude

- [X] CHK001 As regras dos binários cobrem todos os operadores da gramática (`+ - * / % < <= > >= == != && ||`)? [Completeness, Spec §FR-004–FR-006]
- [X] CHK002 Os dois unários da linguagem (`!` e `-`) têm exigência e resultado definidos? [Completeness, Spec §FR-007]
- [X] CHK003 Cada conversão tem a lista de operandos aceitos enumerada? [Completeness, Spec §FR-009]
- [X] CHK004 Está definido o que acontece ao usar array sem índice e índice em variável simples? [Completeness, Spec §FR-002]
- [X] CHK005 O requisito de anotação diz o que o consumidor precisa obter (tipo por nó), não só "anotada"? [Completeness, Spec §FR-010]

## Clareza

- [X] CHK006 "Mesmo tipo dos dois lados" está claro para relacionais com `bool` e `char`? [Clarity, Spec §FR-005]
- [X] CHK007 A posição do diagnóstico (token do operador vs. operando) está definida? [Clarity, Spec §FR-011]
- [X] CHK008 O comportamento de `float(2.0)` e `int(1)` está decidido, e não só o de `int(true)`? [Ambiguity, Gap]

## Consistência

- [X] CHK009 Os códigos `E3004`/`E3006`/`E3007`/`E3008` batem com a tabela de `docs/06` §3? [Consistency, Spec §FR-008–FR-009]
- [X] CHK010 A acumulação de erros (FR-012) coincide com D-12 e `docs/03` §5? [Consistency, Spec §FR-012]
- [ ] CHK011 O reuso de `E3006` para cast inválido está registrado como decisão, não só como premissa? [Consistency, Assumption]

## Critérios de aceite

- [X] CHK012 Cada "Pronto quando" do ticket #13 tem FR ou SC correspondente? [Traceability, Spec §SC-004]
- [X] CHK013 Cada SC é verificável por comando ou saída observável? [Measurability, Spec §SC-001–SC-003]
- [X] CHK014 O tipo esperado está explícito em cada exemplo das histórias? [Measurability, Spec §US1–§US3]

## Cobertura de cenários

- [X] CHK015 Existe cenário para expressão aninhada com filho inválido (sem cascata)? [Coverage, Spec Edge Cases]
- [X] CHK016 Erros de nome (`E3001`) estão separados dos erros de tipo? [Coverage, Spec §FR-002]
- [X] CHK017 `%` com `char`/`bool` está coberto pela exigência de `int`? [Coverage, Spec §FR-004]

## Casos de borda

- [X] CHK018 Divisão/resto por zero estão explicitamente fora do erro de tipo? [Edge Case, Spec Edge Cases]
- [X] CHK019 Índice fora de faixa está separado do tipo do índice (`E3008` vs. `E4003`)? [Edge Case, Spec §FR-003]

## Dependências e premissas

- [X] CHK020 A dependência do `SymbolTable` da #12 (busca que levanta `E3001`) está documentada? [Dependency, Spec Assumptions]
- [X] CHK021 `E3009` está registrado em `docs/05` e `docs/06` no mesmo PR? [Dependency, Gap]
- [X] CHK022 A mudança de redação em `docs/03` §4.3 (mapa em vez de AST mutada) está no escopo? [Assumption, Gap]

## Notas

- Verificado em 2026-11-30 contra spec, plan, docs e testes (AGENTS §5.5):
  21 de 22 itens com evidência (FR/SC citados, `docs/05` D-16/D-17,
  `docs/06` §3 e `tests/unit/semantic/test_expression_types.py`).
- Aberto: CHK011 — o reuso de `E3006` para cast inválido está em FR-009, nas
  premissas da spec e em `docs/06`, mas não como decisão `D-NN` em `docs/05`;
  falta decidir se merece registro próprio.
- Itens com [Gap]/[Ambiguity] apontavam requisito ausente; resolvidos nesta
  fatia: `float(2.0)`/`int(1)`, `E3009` e a redação de `docs/03` §4.3.
