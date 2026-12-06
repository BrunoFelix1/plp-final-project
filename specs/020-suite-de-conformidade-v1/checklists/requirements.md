# Checklist de qualidade: Suíte de conformidade v1

**Criado:** 2026-12-05 · **Spec:** [spec.md](../spec.md)
**Objetivo:** conferir se os requisitos do ticket #20 estão claros e verificáveis antes do plano.
**Conceito:** conferir a especificação agora evita implementar testes que aceitem resultados incorretos.

## Qualidade do conteúdo
- [X] CHK001 Sem desenho de implementação: nenhuma API ou algoritmo prescrito.
- [X] CHK002 Valor para quem desenvolve explicitado em US1/US2.
- [X] CHK003 Conceito explicado em linguagem de aprendizado, antes das histórias.
- [X] CHK004 Cenários, requisitos e critérios de sucesso preenchidos.

## Completude dos requisitos
- [X] CHK005 Sem dúvidas pendentes ou marcadores de preenchimento.
- [X] CHK006 Requisitos verificáveis: FR-001–FR-008 definem entrada, comparação e falhas.
- [X] CHK007 Sucesso mensurável: mínimo de 10 casos, 5 segundos e quatro defeitos detectados.
- [X] CHK008 Resultados independem da técnica escolhida para implementar o harness.
- [X] CHK009 Cenários cobrem sucesso, divergência, timeout e continuidade posterior.
- [X] CHK010 Bordas incluem ausência de `.out`, suíte vazia, várias linhas, CRLF/LF e erros.
- [X] CHK011 Escopo exclui OO, mudança da linguagem e gate da #24.
- [X] CHK012 Dependências e estado atual registrados em Assumptions; #17/#18 concluídas.

## Prontidão
- [X] CHK013 Cada FR é verificável por US1, US2, Edge Cases ou SC-001–SC-003.
- [X] CHK014 Fluxo principal e falhas do harness têm resultados observáveis definidos.
- [X] CHK015 Os quatro critérios do ticket #20 aparecem em FR-001/FR-004/FR-005 e SC-001.
- [X] CHK016 A spec deixa decisões de implementação para o plano.

## Verificação
16/16 itens conferidos contra o ticket #20, a spec e a base `bdfd6e7`; nenhum item aberto.
São verificações do texto dos requisitos, não evidência de implementação ou de testes executados.
Critério de aceite desta etapa: itens completos e requisitos rastreáveis ao ticket.

## Fora de escopo
Implementar o harness, escolher sua arquitetura ou declarar a feature pronta.

## Risco e referência
Confundir spec validada com código validado: exigir TDD e os comandos da spec na implementação.
Referências: `docs/01` §§3–8, `docs/06` §§4–5 e `AGENTS.md` §5.5.
