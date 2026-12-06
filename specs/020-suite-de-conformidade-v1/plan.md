# Plano: Suíte de conformidade v1 (#20)

Branch: chore/020-suite-de-conformidade-v1 · Data: 2026-12-06 · [Spec](spec.md)
Objetivo: validar programas completos em processos independentes e comparar a saída observável.
Conceito: um processo por caso exercita CLI e quatro fases; a saída esperada especifica a semântica.

## Contexto técnico e decisões

| Ponto | Escolha e motivo |
| --- | --- |
| Execução | sys.executable -m clite run ARQUIVO; mesmo Python dos testes |
| Isolamento | subprocess.run sem shell, cwd na raiz, PYTHONPATH para o src deste checkout |
| Prazo | timeout=5; subprocess encerra e recolhe o filho antes de relatar a falha |
| Saídas | Capturar bytes, decodificar UTF-8, normalizar somente CRLF para LF |
| Descoberta | Ordenar .clite, exigir .out, rejeitar conjunto vazio e mínimo menor que 10 na suíte real |
| Dependências | pytest existente e biblioteca padrão; sem alteração em src/ |

## Constituição

| Princípio | Evidência planejada |
| --- | --- |
| I/II | Casos explicam a regra; gramática preservada; print D-04 e casts D-23 |
| III/VI | Apenas #20; sem OO, correção do interpretador ou gate #24 |
| IV/T2 | Testes falham por não detectar defeitos antes da implementação |
| V/T1 | Funções pequenas, constantes nomeadas, fixtures e subprocess sem shell |
| T0/VII | Novos arquivos; validação completa e PR com comandos reais |

Violações: nenhuma.

## Arquivos e contrato

| Caminho | Responsabilidade |
| --- | --- |
| tests/conftest.py | Descoberta, verificação, fixtures e parametrização |
| tests/conformance/test_programs.py | Um teste por programa, marcador conformance |
| tests/conformance/*.clite e *.out | Pelo menos 10 pares de especificações executáveis |
| tests/unit/test_conformance_harness.py | Defeitos temporários, prazo real e continuidade |
| examples/nucleo/README.md | Orientar execução e inclusão de um novo par |

Contrato: [contracts/harness.md](contracts/harness.md).

## Validação e riscos

- pytest -m conformance -q: casos; pytest tests/unit/test_conformance_harness.py: harness.
- Gate: ruff, formatação Python, mypy, pytest completo e números mágicos.
- Checkout errado: PYTHONPATH absoluto. Comparação permissiva: preservar espaços e CR isolado.
- Processo preso: laço infinito real, seguido por programa válido.

## Fora de escopo e referências

Sem gramática nova, biblioteca adicional ou OO; não duplicar a matriz em examples/.
[research.md](research.md), [data-model.md](data-model.md), [quickstart.md](quickstart.md).
docs/01 §§3–8; docs/03 §7; docs/06 §§4–5; Compiladores, Apêndice A §A.9.
