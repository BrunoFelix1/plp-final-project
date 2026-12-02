# Checklist: Erros diagnósticos e recuperação (ticket 019)

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: [tasks.md](../tasks.md)

`[X]` = verificado contra spec/plan/docs/código atuais (AGENTS.md §5.5). Itens abertos dependem de implementação ou de revisão humana.

## Completude e clareza dos requisitos

- [X] CHK001 O formato único `erro E<NNNN> (linha L, coluna C): texto` está escrito sem ambiguidade? [Clarity, Spec Conceito/FR-001]
- [X] CHK002 Cada fase tem faixa de código e comportamento ao 1º erro definidos? [Completeness, Spec tabela de fases]
- [X] CHK003 FR-006 nomeia os comandos que recebem `--max-errors`? [Clarity, Spec FR-006 — ajustado: `parse`, `check`, `run`]
- [X] CHK004 O que acontece com `--max-errors` inválido (0, negativo) está definido? [Edge Case, Spec Edge Cases]
- [X] CHK005 Está definido o comportamento quando um erro léxico ocorre durante a recuperação? [Edge Case, Spec Edge Cases]
- [X] CHK006 "Sem laço" é mensurável (progresso ≥1 token) e não só "não trava"? [Measurability, Spec FR-005, plan Phase 0]
- [X] CHK007 O cenário de entrada com erro até o EOF é concreto e reproduzível? [Coverage, Spec US3.3 — ajustado: `else else else`]

## Consistência

- [X] CHK008 FR-002 (manter códigos) é consistente com D-12 e docs/03 §5 (padrão 1 = parar no 1º)? [Consistency, Spec FR-004]
- [X] CHK009 Os nomes de classe citados na spec existem hoje no código (`LexicalError`, `ParserError`, `SemanticError`, `RuntimeCliteError`)? [Consistency, `grep class`]
- [X] CHK010 A suposição "parse/check/run seguem E9000" é compatível com `tests/unit/test_cli.py::test_comando_nao_implementado`? [Assumption, plan Contratos]
- [X] CHK011 Os arquivos do plan coincidem com "Arquivos que toca" do ticket #19 (mais as 3 classes movidas)? [Consistency, plan Project Structure]

## Critérios de aceite

- [X] CHK012 Cada item de "Pronto quando" do ticket #19 mapeia para FR e cenário? [Traceability, Spec FR-001..006]
- [X] CHK013 Os 4 itens da verificação técnica (formato, código por fase, recuperação, exit code) têm cenário na spec? [Coverage, Spec US1–US3]
- [X] CHK014 Existe tarefa para o teste que falha primeiro (RED) de cada FR? [Gap — depende de `tasks.md`]

## Documentação a atualizar no mesmo PR

- [X] CHK015 D-22 (recuperação em modo pânico, padrão 1) registrado em `docs/05`? [Gap — feito na implementação]
- [X] CHK016 `docs/03` §5 troca "no futuro" por `--max-errors N` implementado? [Gap — feito na implementação]
- [X] CHK017 `docs/06` §2 ganha linhas de recuperação (`else else else`, `;` ausente com `--max-errors 2`)? [Gap — feito na implementação]
- [X] CHK018 `docs/01` fica intocado porque a gramática não muda? [Consistency, plan Constitution II]

## Revisão humana

- [ ] CHK019 O modo pânico (sincronizar em `;`, `}`, início de comando) é a estratégia que a disciplina quer ver? [Assumption, research.md — revisar]
- [ ] CHK020 Aceita-se `parse_program()` levantar o 1º erro e expor os demais em `parser.errors`? [Assumption, research.md — revisar]

## Resumo

Verificados: 18 de 20. Abertos: 2 (CHK019–CHK020 pedem sua decisão; o padrão adotado está em `research.md` e na D-22).
