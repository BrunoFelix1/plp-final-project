# Checklist: Checagem de tipos de comandos e programa (ticket 014)

**Spec**: [spec.md](../spec.md) · **Plan**: [plan.md](../plan.md) · **Tasks**: [tasks.md](../tasks.md)

## Requisitos

- [X] FR-001: declarações registradas; duplicidade gera E3002.
- [X] FR-002: `float←int|float`, `int←int|char`, `bool←bool`, `char←char`; resto E3003.
- [X] FR-003: teste de `if`/`while` precisa ser `bool`; senão E3005.
- [X] FR-004: bloco, `if` (ambos os ramos) e `while` checados recursivamente.
- [X] FR-005: `TypeChecker` reutilizado; erros drenados e anotações preservadas.
- [X] FR-006: sem execução, sem mutação de AST e sem mudança de gramática.

## Qualidade

- [X] Testes cobrem cada “Pronto quando” do ticket #14.
- [X] Casos de erro verificam código e posição quando aplicável.
- [X] `make check` verde.
- [X] `make magic` verde.
- [X] `docs/06 §3` corrigido para A.4.2(c).
- [ ] PR aberto em cima da #13 (PR #52) e card em **In Review** — pendente.
