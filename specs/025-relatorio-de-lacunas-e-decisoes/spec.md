# Especificação: relatório de lacunas e decisões

**Objetivo:** revisar D-01–D-23 contra a v1 implementada e tornar explícitas as lacunas que dependem da v2 ou de confirmação humana.

## Conceito e valor didático

Uma decisão de linguagem só é útil quando seu estado, evidência e próxima ação
são rastreáveis. O relatório ensina a diferenciar regra já implementada,
desenho futuro e questão ainda aberta, sem transformar uma lacuna em mudança
silenciosa de semântica.

## Critérios de aceite

- [ ] Cada D-01–D-23 aparece em uma matriz com status e referência.
- [ ] Lacunas da v1 e da v2 têm estado, responsável pela próxima ação e ticket
      existente quando houver.
- [ ] `docs/README.md` aponta claramente para decisões e casos difíceis.
- [ ] Nenhuma escolha semântica é alterada sem justificativa.
- [ ] `make check` permanece verde.

## Escopo

- Inclui `docs/05-decisoes.md`, `docs/06-casos-dificeis.md` e `docs/README.md`.
- Não inclui código, gramática implementada ou alteração de assignees do ticket.
- Não aprova o desenho OO antes da revisão dos tickets da v2.

## Riscos e mitigação

| Risco | Mitigação |
| --- | --- |
| Confundir decisão aceita com implementação OO | separar “aceita” de “implementada” e referenciar `docs/02` |
| Criar lacuna sem dono | vincular a ticket existente ou marcar confirmação humana |
| Divergência entre tabela e texto | revisar IDs e links antes de `make check` |

## Referências

- Ticket `docs: 025` (#25); `docs/01`, `docs/02`, `docs/05`, `docs/06`.
- Tucker e Noonan, Apêndice A.3–A.4; *Compiladores*, §1.6.
