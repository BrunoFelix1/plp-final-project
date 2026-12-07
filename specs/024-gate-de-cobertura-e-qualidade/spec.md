# Especificação: gate de cobertura e qualidade

**Ticket:** `chore: 024 - gate-de-cobertura-e-qualidade`
**Objetivo:** tornar cobertura, lint, tipos e testes verificações obrigatórias antes do merge.

## Cenários

### US1 — Desenvolvedor verifica a qualidade localmente (P1)

1. Ao executar o comando de cobertura, a suíte passa quando a cobertura total é pelo menos 85%.
2. Ao executar o mesmo comando com cobertura abaixo de 85%, o processo falha com limiar explícito.
3. O README apresenta os comandos locais equivalentes ao CI.

### US2 — Pull request é protegido pelo CI (P1)

1. Todo PR direcionado a `main` executa lint, tipos, testes e cobertura.
2. Uma falha em qualquer etapa torna o job vermelho e bloqueia a conclusão do gate.

## Requisitos funcionais

- **FR-001:** Configurar limiar mínimo de cobertura total em 85%, incluindo branches.
- **FR-002:** Executar no CI `ruff`, `mypy`, `pytest` e `pytest --cov` em PR para `main`.
- **FR-003:** Documentar no README a sequência de verificação local equivalente.
- **FR-004:** Manter a branch verde; a falha deliberada do CI deve ser apenas verificada
  fora do histórico final e registrada como “a preencher” se não houver evidência.

## Critérios de sucesso

- **SC-001:** `uv run pytest --cov --cov-report=term-missing` passa com cobertura ≥85%.
- **SC-002:** O workflow contém gatilho de PR para `main` e todas as quatro verificações.
- **SC-003:** README permite reproduzir as verificações sem consultar documentação externa.

## Fora de escopo e riscos

- Fora: cobertura de 100%, Sonar e outras análises estáticas.
- Risco: um futuro módulo pouco exercitado pode reduzir a cobertura; o limiar deve falhar
  de modo explícito, não ser ignorado.

## Referências

- Tucker e Noonan, cap. 2, §2.4: fases e verificação de linguagens.
- AGENTS.md §§3 e 10; `docs/01-linguagem-clite.md`.
