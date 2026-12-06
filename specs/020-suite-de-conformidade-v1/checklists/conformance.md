# Checklist de requisitos — #20

Objetivo: verificar completude e clareza antes de implementar.
Conceito: esta revisão confere o texto dos requisitos, não declara o código pronto.
[Spec](../spec.md) · [Plano](../plan.md) · docs/06 §§4–5.

- [X] CHK001 Comparação exige stdout esperado, stderr vazio e exit 0? FR-001/FR-003.
- [X] CHK002 Isolamento e checkout correto estão definidos? FR-002 e plano, isolamento.
- [X] CHK003 Prazo inclui encerramento e execução posterior? FR-004 e US2.
- [X] CHK004 Mínimo de casos e construções estão explícitos? FR-005/SC-001.
- [X] CHK005 Oráculo ausente, suíte vazia e saídas com espaços têm destino definido? Edge Cases/FR-008.
- [X] CHK006 Defeitos temporários testam o harness sem quebrar a suíte normal? FR-006/Assumptions.
- [X] CHK007 Seleção por marcador e execução no gate comum estão previstas? FR-007/SC-003.
- [X] CHK008 Escopo exclui OO, correções do interpretador e cobertura #24? Fora de escopo.

Aceite: oito critérios conferidos contra spec e plano; dúvidas reais permanecem abertas.
Fora de escopo: aprovar implementação ou inventar evidência de execução.
Risco: confundir requisito claro com teste verde; TDD e gate vêm depois.

Verificação: 8/8 critérios atendidos pelos requisitos citados; nenhum item aberto.
