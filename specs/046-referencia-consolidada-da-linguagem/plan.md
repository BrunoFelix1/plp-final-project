# Plano: referencia-consolidada-da-linguagem
## Contexto técnico
Python 3.12+, AST imutável, sem dependências de runtime; visitantes separados.
Ticket: #88. Conceito: especificação executável e rastreabilidade.
## Decisões
- Reusar tabelas, valores e diagnósticos existentes; alteração mínima por comportamento.
- Sequência: regressão RED → correção mínima → gates e revisão de contratos.
- Pontos de alteração: README.md, docs/01-linguagem-clite.md, docs/02-extensao-oo.md, docs/manual.md, docs/tutorial.md, docs/demo.md, docs/06-casos-dificeis.md.
## Constituição
- TDD, tipagem estrita e documentação simultânea à semântica.
- Exceções autorizadas: condução SDD sem pausas e formatação preexistente isolada.
## Verificação e limites
`uv run pytest`, `uv run ruff check .`, `uv run mypy src`, `make magic`.
Fora: funcionalidades novas. Risco: mistura das fases; preservar visitantes e testes.
Referências: spec.md, docs/01, docs/02, docs/06.
