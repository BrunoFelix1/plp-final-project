# Spec: QA final e checklist de entrega

**Objetivo:** reunir evidências reproduzíveis da entrega v1 e registrar divergências documentais sem criar funcionalidades.

## Critérios verificáveis

| ID | Critério | Evidência |
|---|---|---|
| C1 | suíte de qualidade e conformidade verdes | comandos no relatório |
| C2 | cada `.clite` de `examples/` tem comando e resultado | matriz em `qa-evidencias.md` |
| C3 | casos de `docs/06` estão cobertos ou têm lacuna explícita | tabela de auditoria |
| C4 | `docs/01` e parser são auditados | matriz de produções |
| C5 | checklist de entrega e docs têm estado real | alterações cirúrgicas |

## Fora de escopo

- Novas construções da linguagem, mudanças de semântica ou refatorações.
- Alteração de código de produção sem regressão diretamente demonstrada.

## Riscos

- Exemplos podem ser demonstrações de erro e exigem comando distinto.
- Itens do board e apresentação final dependem de validação humana.

## Referências

Ticket `chore: 036`; `docs/01` §10; `docs/02` §6; `docs/06`; `docs/04` §5.
