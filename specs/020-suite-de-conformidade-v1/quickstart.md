# Verificar a suíte — #20
Objetivo: executar a especificação observável da v1 e conferir o harness.
Conceito: saída divergente ou programa que não termina deve produzir falha identificável.

Comandos:
- uv sync
- uv run pytest -m conformance -q
- uv run pytest tests/unit/test_conformance_harness.py -q
- make check
- make magic

Esperado: pelo menos 10 casos de conformidade e os testes do harness verdes,
incluindo defeitos temporários e encerramento de laço após 5 segundos.
Adicionar um par .clite/.out de mesmo nome em tests/conformance/; escrever o
.out conforme a regra da linguagem, incluindo o newline final quando produzido.

Fora de escopo: programas OO e mudanças da linguagem.
Risco: copiar saída errada como expectativa; revisar o resultado com docs/01.
Referências: [contrato](contracts/harness.md), docs/06 §5 e AGENTS.md §3.
