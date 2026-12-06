# Plano: relatório de lacunas e decisões

**Objetivo:** fazer uma revisão documental curta e auditável, preservando as decisões existentes.

| Fase | Ação | Evidência |
| --- | --- | --- |
| 1. Inventário | conferir D-01–D-23, `docs/01`–`docs/06` e tickets abertos | matriz no ADR |
| 2. Estado | distinguir aceita, implementada, futura e confirmação humana | coluna de status |
| 3. Lacunas | registrar casos sem decisão ou sem implementação v1 | seção em `docs/06` |
| 4. Navegação | tornar as relações entre documentos explícitas | `docs/README.md` |
| 5. Convergência | revisar links, IDs e rodar a verificação do projeto | `make check` |

## Regras de decisão

- Não criar D-NN: a revisão organiza decisões já aceitas.
- Não transformar desenho OO em requisito da v1.
- Quando houver ticket, apontar para ele; quando depender de julgamento,
  registrar “confirmação humana pendente”.

## Fora de escopo

- Alterações no parser, checker, interpretador ou testes de implementação.
- Mudança de semântica, gramática ou responsável de ticket.

## Riscos e verificação

- Risco: status ambíguo; mitigação: usar vocabulário fixo e legenda.
- Risco: link para ticket inexistente; mitigação: conferir `gh issue view`.
- Verificar com `git diff --check`, revisão dos três documentos e `make check`.

## Referências

`docs/01` §7–§8, `docs/02` §1–§6, `docs/05`, `docs/06` e ticket #25.
