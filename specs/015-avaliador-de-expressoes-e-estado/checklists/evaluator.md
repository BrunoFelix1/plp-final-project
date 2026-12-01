# Checklist: Avaliador de expressões e estado (015)

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: pendente

<!--
  Checklist de QUALIDADE DOS REQUISITOS ("testes unitários do inglês").
  [X] = critério verificado nos artefatos; NÃO significa implementação pronta.
  Público: revisor do PR · Profundidade: padrão.
-->

## Completude

- [X] CHK001 Todo operador binário da gramática (`+ - * / % < <= > >= == != && ||`) tem resultado definido? [Completeness, Contract §Nó]
- [X] CHK002 Os unários `-` e `!` têm resultado definido e cenário de aceite? [Completeness, Spec §US1.2, §US2.4]
- [X] CHK003 Cada conversão aceita pelo checker (`int(float|char)`, `float(int)`, `char(int)`) tem resultado definido? [Completeness, Spec §US1.4]
- [X] CHK004 O estado inicial (`undef` do tipo declarado) e as operações ler/gravar estão especificados? [Completeness, Spec §FR-002–FR-003]
- [X] CHK005 O comportamento para `ArrayRef` e `ArrayDecl` (fora de escopo) está explícito? [Completeness, Data-model §State, Contract]

## Clareza

- [X] CHK006 "Trunca em direção a zero" tem exemplo negativo quantificado (`-7 / 2 = -3`)? [Clarity, Spec §US1.2]
- [X] CHK007 O sinal do resto está definido com exemplo (`-7 % 2 = -1`, D-08)? [Clarity, Spec §US1.2, Research R2]
- [X] CHK008 A posição de cada erro está definida (E4001 no `VarRef`; E4002 no operador)? [Clarity, Spec §US3]
- [X] CHK009 A ordem de `bool` (`false < true`) e de `char` (pelo código) está definida? [Clarity, Research R6]

## Consistência

- [X] CHK010 E4001/E4002 batem com `docs/01` §8 e `docs/06` §4? [Consistency]
- [X] CHK011 "Para no primeiro erro" coincide com D-12? [Consistency, Contract §Garantias]
- [X] CHK012 O desvio do IEEE 754 (`float / 0.0` → E4002) está registrado como decisão (D-20), não só como premissa? [Consistency, Plan §Summary, Research R3]
- [X] CHK013 O estado único plano coincide com D-06? [Consistency, Data-model §State]

## Cobertura de cenários e bordas

- [X] CHK014 Os 4 itens de "Pronto quando" do ticket #15 têm cenário correspondente? [Coverage, Spec §SC-001]
- [X] CHK015 Está definido que um `undef` não avaliado por curto-circuito **não** gera E4001? [Edge Case, Spec §US2.4]
- [X] CHK016 Resto por zero e divisão `float` por zero têm cenário, além de `1 / 0`? [Edge Case, Spec §US3.2]
- [X] CHK017 `char(n)` fora de ASCII tem destino declarado (ticket 021)? [Edge Case, Spec §Edge Cases]

## Dependências e premissas

- [X] CHK018 A premissa "expressão já checada pelo #13" está explícita e o #13 está na `main`? [Assumption, Spec §Assumptions]
- [X] CHK019 A API do estado (`initial/get/set/snapshot`) foi validada com o responsável pelo 016? [Dependency, Plan §Riscos] — o 016 também será feito pelo usuário (`LuizAz3vedo`, coatribuído na issue #16)
- [X] CHK020 O formato da mensagem de erro segue o das outras fases (`LexicalError`, `SemanticError`)? [Consistency, Research R4]

## Notas

- 20/20 verificados. Ajustes simples aplicados na spec antes de marcar:
  cenários de `!`, `==`/`!=` (US1.3) e `undef` sob curto-circuito (US2.4).
- CHK019: confirmado pelo usuário, que também fará o 016 e consumirá o `State`.
