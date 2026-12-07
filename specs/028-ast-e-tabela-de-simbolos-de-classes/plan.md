# Plano — feat: 028

1. Acrescentar descritores de tipo de classe e documentar os nós OO já entregues.
2. Implementar `MethodInfo`/`ClassInfo` imutáveis e `ClassTable` com duas passagens.
3. Validar nomes, ancestralidade, ciclo, campos visíveis e assinaturas sem visitar expressões.
4. Escrever testes unitários de tabela antes da implementação e executar a suíte completa.

## Decisões
- A AST permanece a fonte estrutural; a tabela guarda índices derivados e cópias defensivas.
- O ancestral pode ser declarado depois; nomes inexistentes são tratados como E3102, pois a relação não pode ser resolvida.
- Campos são mapas por nome e a ordem de declaração é preservada nas listas públicas.

## Verificação
`uv run pytest tests/unit/semantic/test_class_table.py -q`, conformance, `make check`, `make magic` e `git diff --check`.
