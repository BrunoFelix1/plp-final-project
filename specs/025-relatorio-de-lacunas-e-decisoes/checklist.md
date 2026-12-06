# Checklist: relatório de lacunas e decisões

**Objetivo:** validar que o relatório é completo, rastreável e não altera a semântica.

- [x] D-01 a D-23 estão listadas uma vez na matriz.
- [x] A legenda diferencia `Aceita`, `Implementada`, `Futura` e `Pendente`.
- [x] Cada lacuna informa impacto, estado e próxima ação.
- [x] Tickets referenciados são existentes e pertinentes.
- [x] A v1 continua separada do desenho OO de `docs/02`.
- [x] `docs/README.md` liga os documentos na ordem de leitura.
- [x] Não há mudança de escolha em nenhum ADR sem justificativa.
- [x] `git diff --check` passa.
- [x] `make check` passa.

**Fora de escopo:** validar comportamento de runtime; isso pertence aos testes
e aos tickets de implementação.

**Referências:** ticket #25, `docs/01`, `docs/02`, `docs/05` e `docs/06`.
