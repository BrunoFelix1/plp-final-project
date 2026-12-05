# Checklist: Propriedades do lexer — qualidade dos requisitos

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: [tasks.md](../tasks.md)

<!--
  Checklist de qualidade dos REQUISITOS (não da implementação).
  [x] significa que o revisor considerou o critério de qualidade satisfeito.
  Marque apenas com evidência; /speckit.implement lê o estado, não edita marcas.
-->

## Completeza dos requisitos

- [X] CHK001 - Os três itens do "Pronto quando" do ticket #23 estão todos representados por requisitos funcionais correspondentes? [Completeness, Spec §FR-001, ticket #23]
- [X] CHK002 - Está especificado o comportamento esperado quando um contraexemplo revelar bug real do lexer (ticket `fix:` vs. ajuste da propriedade)? [Completeness, Spec §Riscos]
- [X] CHK003 - O requisito de infraestrutura (`.hypothesis/` no `.gitignore`) está documentado como requisito verificável, não só como nota? [Completeness, Spec §FR-004]
- [X] CHK004 - A família de lexemes da US1 está definida de forma exaustiva (identificador, reservada, int, float, char, operador)? [Completeness, Spec §US1]

## Clareza e mensurabilidade

- [X] CHK005 - "Qualquer mistura de espaçamento" está quantificada (quais caracteres, repetições, mínimo/máximo)? [Clarity, Spec §US1]
- [X] CHK006 - "ASCII imprimível" está definido por faixa objetiva de códigos (32–126)? [Clarity, Spec §US2]
- [X] CHK007 - "Prefixo/sufixos seguros" da US3 têm critério objetivo que impeça fundação ou erro colateral? [Clarity, Spec §US3]
- [X] CHK008 - "Posição válida" do erro da US2 é verificável objetivamente (linha/coluna bem definidas)? [Clarity, Spec §US2]
- [X] CHK009 - O critério "menos de 5 s" é mensurável por comando documentado (`--durations=0`)? [Measurability, Spec §SC-001, quickstart.md]

## Consistência

- [X] CHK010 - O limite de 5 s (SC-001) é consistente com o `max_examples` fixado no FR-003 e com `PROPERTY_EXAMPLES` do plano/research? [Consistency, Spec §SC-001/§FR-003, plan.md, research.md R2]
- [X] CHK011 - Os comandos independentes das US1–US3 (`-k espaco|robustez|munch`) são consistentes com os nomes das propriedades definidas no plano? [Consistency, Spec §US1–US3, plan.md §Phase 1]
- [X] CHK012 - Os FRs cobrem as três propriedades sem lacuna entre spec e plano (nenhuma propriedade sem FR, nenhum FR sem propriedade)? [Consistency, Spec §FR-001/§US1–US3]

## Cobertura de cenários e bordas

- [X] CHK013 - Os fluxos de exceção do lexer (ponto isolado, aspas aberta, `&`/`|` isolados → `E1001`/`E1002`) estão cobertos pelos requisitos da propriedade de robustez? [Coverage, Spec §US2, docs/06]
- [X] CHK014 - Os casos de borda (float adjacente a separador, char com espaço `' '`, `&&&`/`|||`) estão endereçados nos requisitos ou intencionalmente excluídos? [Edge Case, Spec §Edge Cases]
- [X] CHK015 - Está definido o que a propriedade de espaço exige quando a lista tem zero ou um lexeme? [Coverage, Gap, Spec §US1]

## Não-funcionais

- [X] CHK016 - O requisito de estabilidade (`deadline=None`) cobre explicitamente execução em CI lento? [Non-Functional, Spec §FR-003, §Riscos]
- [X] CHK017 - O requisito de determinismo/reprodutibilidade de contraexemplo (seed do Hypothesis) está especificado ou aceito como não determinístico? [Non-Functional, Gap]

## Dependências e premissas

- [X] CHK018 - A dependência do ticket #8 (fechado) e a premissa `hypothesis>=6.120` estão validadas como satisfeitas no estado atual? [Dependencies, Spec §Assumptions]
- [X] CHK019 - A premissa de que `filterwarnings = ["error"]` não conflita com o Hypothesis está marcada para validação na implementação? [Assumption, Spec §Assumptions]
- [X] CHK020 - A decisão de importar constantes/estratégias do conftest (research R6) tem plano B documentado caso o import mode falhe? [Dependency, research.md]

## Notas

- Itens [Gap] indicam requisito ausente na spec — resolver antes de `/speckit.tasks` ou registrar decisão.
- Total: 20 itens gerados por `/speckit.checklist` (2026-12-05); revisão do revisor aplicada (20/20 [X]).

## Verificação da implementação (T007, evidência)

- CHK015: `st.lists(LEXEMES, max_size=12)` usa `min_size=0` — lista vazia e unitária cobertas (T003).
- CHK017: aceito não determinismo; contraexemplo reproduzível com `--hypothesis-seed=N` (T007).
- CHK020: `from conftest import ...` funcionou (testes verdes); plano B do research R6 não foi necessário.
- Evidência geral: `uv run pytest tests/unit/lexer/test_properties.py -q --durations=0` → 3 passed, 0,12 s somados (limite 5 s); `uv run pytest` → 439 passed; `ruff check .`, `mypy src` e `tools.magic_numbers` sem achados.
