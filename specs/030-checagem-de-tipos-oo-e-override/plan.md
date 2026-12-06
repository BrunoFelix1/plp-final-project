# Plano — ticket 030

1. Estender `ClassTable` com resolução de campo/método e subtipagem.
2. Adicionar ao checker tipos OO, chamadas, acesso, `this`, atribuições e retorno.
3. Percorrer corpos de métodos com contexto e validar override/retorno.
4. Escrever testes TDD para casos felizes e cada código novo.
5. Atualizar `docs/01` §7, rodar suíte completa e auditorias.

## Decisões
- Tipo de classe será `str`, preservando aliases primitivos.
- `E3110` cobre incompatibilidade/retorno ausente estático; `E4103` cobre método
  não-void sem qualquer `return` no corpo, conforme contrato do ticket.
- Métodos sem receptor em `main` geram E3107; em método equivalem a `this`.
