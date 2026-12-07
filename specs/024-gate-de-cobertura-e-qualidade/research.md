# Pesquisa do gate

| Decisão | Racional | Alternativa descartada |
| --- | --- | --- |
| Configurar `fail_under` em `pyproject.toml` | O pytest-cov lê a configuração junto do projeto e falha com código não zero | Lógica shell própria, que duplicaria o limiar |
| Manter `make check` e adicionar etapa de cobertura | Preserva o contrato atual e torna a cobertura visível no CI | Alterar `Makefile`, fora do escopo do ticket |
| Usar branch coverage existente | Já está habilitada e representa decisões de lexer/parser/interpretador | Medir apenas linhas, menos rigoroso |
