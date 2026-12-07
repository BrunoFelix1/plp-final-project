# Plano: fidelidade-dos-comandos-e-construtores
## Contexto técnico
Python 3.12+, AST imutável, sem dependências de runtime; visitantes separados.
Ticket: #97. Conceito: fidelidade da gramática e contratos de construtores.
## Decisões
- Reusar tabelas, valores e diagnósticos existentes; alteração mínima por comportamento.
- Sequência: regressão RED → correção mínima → gates e revisão de contratos.
- Pontos de alteração: src/clite/parser/parser.py, src/clite/symbols.py, src/clite/semantic/checker.py, tests/unit/parser/test_oo_command_contracts.py, docs/01-linguagem-clite.md, docs/06-casos-dificeis.md.
## Constituição
- TDD, tipagem estrita e documentação simultânea à semântica.
- Exceções autorizadas: condução SDD sem pausas e formatação preexistente isolada.
## Verificação e limites
`uv run pytest`, `uv run ruff check .`, `uv run mypy src`, `make magic`.
Fora: funcionalidades novas. Risco: mistura das fases; preservar visitantes e testes.
Referências: spec.md, docs/01, docs/02, docs/06.
